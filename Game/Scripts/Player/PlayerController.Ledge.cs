using Godot;
using static PlayerMovement.MovementState;

public partial class PlayerController
{
    [ExportGroup("Ledge Movement")]
    [Export(PropertyHint.Range, "0,1,0.01")] public float LedgeReach = 0.60f;
    [Export(PropertyHint.Range, "0.1,2,0.01")] public float LedgeMaximumHeight = 1.60f;
    [Export(PropertyHint.Range, "0.05,1,0.01")] public float LedgeMinimumHeight = 0.3f;
    [Export(PropertyHint.Range, "0.05,1,0.01")] public float LedgeCatchDuration = 0.2f;
    [Export(PropertyHint.Range, "0.05,1,0.01")] public float LedgeClimbDuration = 0.4f;
    [Export(PropertyHint.Range, "0,1,0.01")] public float LedgeRegrabCooldown = 0.2f;
    [Export(PropertyHint.Range, "0.02,0.5,0.01")] public float LedgeLandingClearance = 0.1f;
    [ExportGroup("Step Assistance")]
    [Export(PropertyHint.Range, "0,0.3,0.01")] public float MaximumStepHeight = 0.3f;

    private const float LedgeEdgeInset = 0.08f;
    private const float LedgeWallGap = 0.025f;
    // Contact point in the Ledge_Hang clip at the frog's scene scale.
    private const float HangHandHeight = 1.37f;
    private const float HangVisualAdvance = 0.08f;
    private const float HangGripHalfWidth = 0.26f;
    private const float LedgeFaceProbeSpacing = 0.14f;
    private const float RegrabSeparation = 0.24f;
    private const float ContactTolerance = 0.045f;
    private const float ImminentWallContactTime = 0.09f;

    private readonly record struct Ledge(WallContact Wall, Vector3 Edge,
        Vector3 Hang, Vector3 AboveLanding, float LandingY);

    private CollisionShape3D _ledgeBodyShape;
    private CapsuleShape3D _ledgeCapsule;
    private PhysicsRayQueryParameters3D _ledgeRay;
    private KinematicCollision3D _stepCollision;
    private KinematicCollision3D _approachCollision;
    private Vector3 _visualRestPosition;
    private Ledge? _ledge;
    private Ledge? _releasedLedge;
    private Vector3 _releasedLedgePosition;
    private Vector3 _lastLedgePosition;
    private Vector3 _ledgeMotionStart;
    private float _ledgeElapsed;
    private ulong _ledgeBody;
    private Transform3D _ledgeBodyPlace;
    private Vector3 _ledgeRide; // Speed of the thing he hangs from.
    private float _ledgeRegrabRemaining;
    private float _ledgePoseWeight;
    private float _climbInitialPoseWeight;
    private bool _ledgeClimbPressed;
    private bool _ledgeDropPressed;

    private bool IsHoldingLedge => GameplayState is LedgeCatch or LedgeHang;
    private bool IsClimbingLedge => GameplayState == LedgeClimb;
    private float CapsuleRadius => _ledgeCapsule.Radius * _ledgeBodyShape.GlobalBasis.X.Length();
    private float FeetOffset => _ledgeBodyShape.GlobalPosition.Y - GlobalPosition.Y
        - _ledgeCapsule.Height * 0.5f * _ledgeBodyShape.GlobalBasis.Y.Length();

    private void ReadyLedgeMovement()
    {
        _ledgeBodyShape = GetNode<CollisionShape3D>("CollisionShape3D");
        _ledgeCapsule = (CapsuleShape3D)_ledgeBodyShape.Shape;
        _ledgeRay = new PhysicsRayQueryParameters3D { Exclude = [GetRid()] };
        _stepCollision = new KinematicCollision3D();
        _approachCollision = new KinematicCollision3D();
        _visualRestPosition = _mesh.Position;
    }

    private Godot.Collections.Dictionary LedgeRay(Vector3 from, Vector3 to)
    {
        _ledgeRay.From = from;
        _ledgeRay.To = to;
        _ledgeRay.CollisionMask = CollisionMask;
        return GetWorld3D().DirectSpaceState.IntersectRay(_ledgeRay);
    }

    private bool Walkable(Vector3 normal) => normal.Dot(Vector3.Up) >= Mathf.Cos(FloorMaxAngle);

    private bool TryCatchLedge(float delta, Vector3 motion, bool pulledByTongue = false)
    {
        if (IsOnFloor() || _ledgeRegrabRemaining > 0f || _wallJumpBufferRemaining > 0f)
            return false;

        Vector3 approach = new Vector3(motion.X, 0f, motion.Z).Normalized();
        if (approach == Vector3.Zero)
            return false;

        Vector3 feet = GlobalPosition + Vector3.Up * FeetOffset;
        float lowestCatchHeight = LedgeMinimumHeight;
        if (!pulledByTongue && motion.Y > 0f)
        {
            // Give an ordinary jump room to clear the lip under its own momentum.
            float gravity = Gravity * (GameplayState == LongJump ? LongJumpGravityScale : 1f);
            lowestCatchHeight = Mathf.Max(lowestCatchHeight,
                motion.Y * motion.Y / (2f * Mathf.Max(gravity, 0.001f)) + LedgeLandingClearance);
            if (lowestCatchHeight > LedgeMaximumHeight)
                return false;
        }

        // Contact supplies a stable face at corners. Before contact, probe along travel.
        if (_wallContact is WallContact contact && approach.Dot(contact.Direction) < -0.1f
            && TryFindLedge(feet, -contact.Direction, lowestCatchHeight, out Ledge ledge))
            return BeginLedgeCatch(ledge, delta);

        return TryFindLedge(feet, approach, lowestCatchHeight, out Ledge forwardLedge)
            && (pulledByTongue || !WillReachWallInTime(forwardLedge, feet, motion))
            && BeginLedgeCatch(forwardLedge, delta);
    }

    private bool WillReachWallInTime(Ledge ledge, Vector3 feet, Vector3 motion)
    {
        // Let a fast approach reach its ordinary wall-jump contact if there's still time to catch.
        float inwardSpeed = -motion.Dot(ledge.Wall.Direction);
        float gap = Mathf.Max(0f, (feet - ledge.Edge).Dot(ledge.Wall.Direction) - CapsuleRadius);
        float time = gap / inwardSpeed;
        if (time <= 0f || time > ImminentWallContactTime)
            return false;

        float fall = Gravity * MovementSettings.FallGravityMultiplier;
        float drop = -motion.Y * time + 0.5f * fall * time * time;
        return ledge.Edge.Y - feet.Y + drop < LedgeMaximumHeight - ContactTolerance
            && TestMove(GlobalTransform, motion * (time + ContactTolerance / inwardSpeed),
                _approachCollision, safeMargin: SafeMargin)
            && _approachCollision.GetColliderRid() == ledge.Wall.Collider;
    }

    private bool TryFindLedge(Vector3 feet, Vector3 approach, float lowestCatchHeight, out Ledge ledge)
    {
        // Bridge decks can sit entirely above a low wall ray, even within hand reach.
        float lowestProbe = Mathf.Max(0.05f, lowestCatchHeight - ContactTolerance);
        float reach = CapsuleRadius + LedgeReach;
        if (TryFindLedgeAtHeight(feet, approach, lowestCatchHeight, lowestProbe, reach, out ledge))
            return true;
        for (float height = LedgeMaximumHeight; height > lowestProbe; height -= LedgeFaceProbeSpacing)
        {
            if (TryFindLedgeAtHeight(feet, approach, lowestCatchHeight, height, reach, out ledge))
                return true;
        }
        return false;
    }

    private bool TryFindLedgeAtHeight(Vector3 feet, Vector3 approach, float lowestCatchHeight,
        float probeHeight, float reach, out Ledge ledge)
    {
        ledge = default;
        Vector3 probe = feet + Vector3.Up * probeHeight;
        var face = LedgeRay(probe, probe + approach * reach);
        if (face.Count == 0)
            return false;

        Vector3 normal = face["normal"].AsVector3();
        if (Mathf.Abs(normal.Y) > MaximumWallNormalY)
            return false;

        Vector3 outward = new Vector3(normal.X, 0f, normal.Z).Normalized();
        WallContact wall = new(face["rid"].AsRid(), outward, face["position"].AsVector3());
        if (outward.Dot(approach) > -0.2f || !CanJumpFrom(wall))
            return false;

        Vector3 facePoint = face["position"].AsVector3();
        facePoint.Y = feet.Y;
        Vector3 nearTop = facePoint - outward * LedgeEdgeInset;
        float radius = CapsuleRadius;
        float top = feet.Y + LedgeMaximumHeight + ContactTolerance;
        if (!TryLedgeTop(wall, nearTop, top, feet.Y, out Vector3 edgeSurface))
            return false;

        float height = edgeSurface.Y - feet.Y;
        if (height < lowestCatchHeight || height > LedgeMaximumHeight)
            return false;

        Vector3 edge = facePoint with { Y = edgeSurface.Y };
        if (!TryCenterLedgeGrip(wall, ref edge)
            || !TryLedgeTop(wall, edge - outward * (radius + LedgeEdgeInset),
                top, feet.Y, out Vector3 landingSurface))
            return false;
        if (_releasedLedge is Ledge released && wall.Matches(released.Wall)
            && edge.DistanceSquaredTo(released.Edge) < RegrabSeparation * RegrabSeparation)
            return false;

        Vector3 hang = edge + outward * (radius + LedgeWallGap) - Vector3.Up * (HangHandHeight + FeetOffset);
        float crossHeight = Mathf.Max(edge.Y, landingSurface.Y) + LedgeLandingClearance - FeetOffset;
        Vector3 aboveLanding = landingSurface with { Y = crossHeight };
        Vector3 aboveHang = hang with { Y = crossHeight };
        ledge = new Ledge(wall, edge, hang, aboveLanding, landingSurface.Y - FeetOffset);
        return LedgeStillExists(ledge)
            && PathIsClear(GlobalPosition, hang)
            && PathIsClear(hang, aboveHang)
            && PathIsClear(aboveHang, aboveLanding);
    }

    private bool TryLedgeTop(WallContact wall, Vector3 probe, float top, float bottom, out Vector3 surface)
    {
        surface = default;
        var hit = LedgeRay(probe with { Y = top }, probe with { Y = bottom });
        if (hit.Count == 0 || hit["rid"].AsRid() != wall.Collider || !Walkable(hit["normal"].AsVector3()))
            return false;

        surface = hit["position"].AsVector3();
        return true;
    }

    private bool TryCenterLedgeGrip(WallContact wall, ref Vector3 edge)
    {
        Vector3 handSpacing = Vector3.Up.Cross(wall.Direction) * HangGripHalfWidth;
        bool firstHand = HasGripSurface(wall, edge + handSpacing);
        bool secondHand = HasGripSurface(wall, edge - handSpacing);
        if (firstHand && secondHand)
            return true;
        if (firstHand == secondHand)
            return false;

        // Shift toward the supported hand when approaching the end of a ledge.
        Vector3 inward = firstHand ? handSpacing : -handSpacing;
        if (!HasGripSurface(wall, edge + inward * 2f))
            return false;
        edge += inward;
        return true;
    }

    private bool HasGripSurface(WallContact wall, Vector3 edge)
    {
        Vector3 wallOffset = wall.Direction * LedgeEdgeInset;
        Vector3 justBelowEdge = edge - Vector3.Up * ContactTolerance;
        var face = LedgeRay(justBelowEdge + wallOffset, justBelowEdge - wallOffset);
        if (face.Count == 0 || face["rid"].AsRid() != wall.Collider
            || face["normal"].AsVector3().Dot(wall.Direction) < 0.9f
            || face["position"].AsVector3().DistanceTo(justBelowEdge) > ContactTolerance)
            return false;

        return TryLedgeTop(wall, edge - wallOffset,
            edge.Y + ContactTolerance, edge.Y - ContactTolerance, out _);
    }

    private bool LedgeStillExists(Ledge ledge)
    {
        return HasGripSurface(ledge.Wall, ledge.Edge)
            && TryLedgeTop(ledge.Wall, ledge.AboveLanding, ledge.LandingY + FeetOffset + ContactTolerance,
                ledge.LandingY + FeetOffset - ContactTolerance, out _);
    }

    private bool PathIsClear(Vector3 from, Vector3 to) => !TestMove(
        GlobalTransform with { Origin = from }, to - from, safeMargin: SafeMargin);

    private bool BeginLedgeCatch(Ledge ledge, float delta)
    {
        _ledge = ledge;
        _ledgeBody = PhysicsServer3D.BodyGetObjectInstanceId(ledge.Wall.Collider);
        _ledgeBodyPlace = LedgeBodyPlace(ledge);
        _ledgeRide = _carried = Vector3.Zero;
        _ledgeMotionStart = GlobalPosition;
        _ledgeElapsed = _ledgePoseWeight = 0f;
        LeaveKickedWall();
        _movement.SetLedgeState(LedgeCatch);
        _animationTree.Set("parameters/LedgeHangStart/seek_request", 0.0);
        ClearWallSlide();
        _wallContact = null;
        _wallJumpControlRemaining = 0f;
        Velocity = Vector3.Zero;
        ConsumeJump();
        _tongue.ReleaseAttachment();
        UpdateLedgePose(ledge, delta);
        return true;
    }

    private static Transform3D LedgeBodyPlace(Ledge ledge) => PhysicsServer3D.BodyGetState(
        ledge.Wall.Collider, PhysicsServer3D.BodyState.Transform).AsTransform3D();

    /// <summary>Moves him, and everything remembered about the ledge, with whatever he is hanging from.</summary>
    private void RideLedge(float delta)
    {
        if (_ledge is not Ledge ledge || !IsInstanceIdValid(_ledgeBody))
            return;
        Transform3D place = LedgeBodyPlace(ledge);
        Vector3 shift = place * (_ledgeBodyPlace.AffineInverse() * ledge.Edge) - ledge.Edge;
        _ledgeBodyPlace = place;
        _ledgeRide = shift / delta;
        if (shift.LengthSquared() < 1e-10f)
            return;
        _ledge = ledge with
        {
            Edge = ledge.Edge + shift, Hang = ledge.Hang + shift,
            AboveLanding = ledge.AboveLanding + shift, LandingY = ledge.LandingY + shift.Y,
            Wall = new WallContact(ledge.Wall.Collider, ledge.Wall.Direction, ledge.Wall.Point + shift)
        };
        _ledgeMotionStart += shift;
        GlobalPosition += shift;
    }

    // Return false to hand the same physics tick back to ordinary air movement.
    private bool AdvanceLedge(float delta)
    {
        Ledge ledge = _ledge.Value;
        bool climbPressed = _ledgeClimbPressed;
        bool dropPressed = _ledgeDropPressed;
        _ledgeClimbPressed = _ledgeDropPressed = false;
        if (dropPressed || !LedgeStillExists(ledge)
            || (GameplayState == LedgeHang && TestMove(GlobalTransform, Vector3.Zero,
                safeMargin: SafeMargin, recoveryAsCollision: true)))
        {
            LeaveLedge();
            return false;
        }

        if (climbPressed && IsHoldingLedge)
        {
            _ledgeMotionStart = GlobalPosition;
            _climbInitialPoseWeight = _ledgePoseWeight;
            _ledgeElapsed = 0f;
            _movement.SetLedgeState(LedgeClimb);
        }

        _ledgeElapsed += delta;
        if (GameplayState == LedgeCatch)
        {
            float progress = Mathf.Clamp(_ledgeElapsed / LedgeCatchDuration, 0f, 1f);
            _ledgePoseWeight = EaseLedgeMotion(progress);
            if (!MoveLedgeTo(_ledgeMotionStart.Lerp(ledge.Hang, _ledgePoseWeight)))
            {
                LeaveLedge();
                return false;
            }
            if (progress >= 1f)
                _movement.SetLedgeState(LedgeHang);
        }
        else if (IsClimbingLedge)
        {
            return AdvanceLedgeClimb(ledge, delta);
        }

        UpdateLedgePose(ledge, delta);
        return true;
    }

    private bool AdvanceLedgeClimb(Ledge ledge, float delta)
    {
        // Lift outside the face, cross above the lip, then let MoveAndSlide establish a floor.
        float progress = Mathf.Clamp(_ledgeElapsed / LedgeClimbDuration, 0f, 1f);
        Vector3 aboveStart = _ledgeMotionStart with { Y = ledge.AboveLanding.Y };
        float rise = EaseLedgeMotion(Mathf.Min(progress / 0.58f, 1f));
        float across = EaseLedgeMotion(Mathf.Clamp((progress - 0.58f) / 0.34f, 0f, 1f));
        Vector3 target = _ledgeMotionStart.Lerp(aboveStart, rise);
        if (_ledgeElapsed - delta < LedgeClimbDuration * 0.92f
            && ((across > 0f && GlobalPosition.Y < aboveStart.Y - SafeMargin && !MoveLedgeTo(aboveStart))
                || !MoveLedgeTo(target.Lerp(ledge.AboveLanding, across))))
        {
            LeaveLedge();
            return false;
        }

        float descent = Mathf.Clamp((progress - 0.92f) / 0.08f, 0f, 1f);
        if (descent > 0f)
        {
            float y = Mathf.Lerp(ledge.AboveLanding.Y, ledge.LandingY - ContactTolerance, descent);
            Velocity = Vector3.Up * ((y - GlobalPosition.Y) / delta);
            MoveAndCheckWall();
            Velocity = Vector3.Zero;
            if (IsOnFloor())
            {
                _ledge = null;
                _movement.ResetAirborneMovement();
                UpdateAnimation(delta, false, false);
                DrawTongue();
                return true;
            }
            if (progress >= 1f)
            {
                LeaveLedge();
                return false;
            }
        }

        _ledgePoseWeight = _climbInitialPoseWeight
            * (1f - EaseLedgeMotion(Mathf.Clamp(progress / 0.58f, 0f, 1f)));
        UpdateLedgePose(ledge, delta);
        return true;
    }

    private static float EaseLedgeMotion(float progress) => progress * progress * (3f - 2f * progress);

    private bool MoveLedgeTo(Vector3 position)
    {
        Vector3 motion = position - GlobalPosition;
        return motion.LengthSquared() < 0.00000001f
            || MoveAndCollide(motion, safeMargin: SafeMargin) == null;
    }

    private void LeaveLedge(bool applyDropCooldown = true)
    {
        _releasedLedge = _ledge;
        _releasedLedgePosition = GlobalPosition;
        _ledgeRegrabRemaining = applyDropCooldown ? LedgeRegrabCooldown : 0f;
        _ledge = null;
        _ledgeClimbPressed = _ledgeDropPressed = false;
        _movement.ResetAirborneMovement();
        _wallContact = null;
        Velocity = Vector3.Down * 0.5f;
        CarryPlatformSpeed(_ledgeRide);
    }

    private void UpdateLedgeRegrab(float delta)
    {
        _ledgeRegrabRemaining = Mathf.Max(0f, _ledgeRegrabRemaining - delta);
        if (_releasedLedge is not Ledge released)
            return;

        Vector3 offset = GlobalPosition - _releasedLedgePosition;
        Vector3 alongWall = Vector3.Up.Cross(released.Wall.Direction);
        if (offset.Dot(released.Wall.Direction) > RegrabSeparation
            || Mathf.Abs(offset.Dot(alongWall)) > RegrabSeparation)
            _releasedLedge = null;
    }

    private void UpdateLedgePose(Ledge ledge, float delta)
    {
        _lastLedgePosition = GlobalPosition;
        _fall.Reset();
        ShowFall();
        ResetTurnaroundVisual();
        FaceDirection(-ledge.Wall.Direction, GameplayState == LedgeHang ? 1f : Mathf.Min(TurnSpeed * delta, 1f));
        if (_animationState != PlayerAnimationState.Falling)
        {
            _animationTree.Set("parameters/Movement/Falling/Reach/blend_position", 0f);
            _animationTree.Set("parameters/MovementClock/scale", 1f);
            _animationPlayback.Travel("Falling");
            _animationState = PlayerAnimationState.Falling;
        }
        _mesh.GlobalPosition -= ledge.Wall.Direction * (HangVisualAdvance * _ledgePoseWeight);
        // A moving ledge is drawn one tick ahead of its solid shape, so his hands lead with it.
        _mesh.GlobalPosition += _ledgeRide * delta;
        _cameraArm.SetLedgeFocus(ledge.Wall.Direction, _ledgePoseWeight);
        _animationTree.Set("parameters/LedgePose/blend_amount", _ledgePoseWeight);
        _wallSlidePoseWeight = Mathf.MoveToward(_wallSlidePoseWeight, 0f, delta * 20f);
        _animationTree.Set("parameters/WallSlidePose/blend_amount", _wallSlidePoseWeight);
        AdvancePose(delta, Mathf.Max(_ledgePoseWeight, _wallSlidePoseWeight));
        DrawTongue();
    }

    private bool TrySmallStep(float delta)
    {
        Vector3 horizontal = new Vector3(Velocity.X, 0f, Velocity.Z) * delta;
        if (MaximumStepHeight <= 0f || horizontal.LengthSquared() < 0.0001f)
            return false;

        Transform3D start = GlobalTransform;
        if (!TestMove(start, horizontal, _stepCollision, safeMargin: SafeMargin, maxCollisions: 4)
            || !HasBlockingStepContact(horizontal))
            return false;

        float margin = SafeMargin * 2f;
        Vector3 rise = Vector3.Up * (MaximumStepHeight + margin);
        Vector3 raised = start.Origin + rise;
        Vector3 down = -rise - Vector3.Up * margin;
        if (!PathIsClear(start.Origin, raised))
            return false;

        if (!HasStepLanding(raised, horizontal, down, margin))
        {
            // When the rounded capsule contacts a riser, its center can still be
            // too far back for the downward sweep to register the tread as floor.
            horizontal += horizontal.Normalized() * (CapsuleRadius * 0.35f);
            if (!HasStepLanding(raised, horizontal, down, margin))
                return false;
        }

        Vector3 velocity = Velocity;
        MoveAndCollide(rise, safeMargin: SafeMargin);
        MoveAndCollide(horizontal, safeMargin: SafeMargin);
        Velocity = down / delta;
        MoveAndCheckWall();
        Velocity = velocity with { Y = 0f };
        return true;
    }

    private bool HasBlockingStepContact(Vector3 horizontal)
    {
        // A single sweep can touch the current tread and the next riser.
        for (int index = 0; index < _stepCollision.GetCollisionCount(); index++)
        {
            Vector3 normal = _stepCollision.GetNormal(index);
            if (!Walkable(normal) && normal.Dot(horizontal) < 0f)
                return true;
        }
        return false;
    }

    private bool HasStepLanding(Vector3 raised, Vector3 horizontal, Vector3 down, float margin)
    {
        Vector3 over = raised + horizontal;
        if (!PathIsClear(raised, over)
            || !TestMove(GlobalTransform with { Origin = over }, down, _stepCollision, safeMargin: SafeMargin)
            || !Walkable(_stepCollision.GetNormal()))
            return false;

        float gainedHeight = raised.Y - GlobalPosition.Y + _stepCollision.GetTravel().Y;
        float surfaceHeight = _stepCollision.GetPosition().Y - (GlobalPosition.Y + FeetOffset);
        float heightLimit = MaximumStepHeight + SafeMargin;
        return gainedHeight > margin && gainedHeight <= heightLimit && surfaceHeight <= heightLimit;
    }
}
