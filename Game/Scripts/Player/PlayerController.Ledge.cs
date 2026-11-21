using Godot;
using static PlayerMovement.MovementState;

public partial class PlayerController
{
    [ExportGroup("Ledge Movement")]
    [Export(PropertyHint.Range, "0,1,0.01")] public float LedgeReach = 0.45f;
    [Export(PropertyHint.Range, "0.1,2,0.01")] public float LedgeMaximumHeight = 1.1f;
    [Export(PropertyHint.Range, "0.05,1,0.01")] public float LedgeMinimumHeight = 0.3f;
    [Export(PropertyHint.Range, "0.05,1,0.01")] public float LedgeCatchDuration = 0.2f;
    [Export(PropertyHint.Range, "0.05,1,0.01")] public float LedgeClimbDuration = 0.4f;
    [Export(PropertyHint.Range, "0,1,0.01")] public float LedgeRegrabCooldown = 0.2f;
    [Export(PropertyHint.Range, "0.02,0.5,0.01")] public float LedgeLandingClearance = 0.1f;
    [ExportGroup("Step Assistance")]
    [Export(PropertyHint.Range, "0,0.3,0.01")] public float MaximumStepHeight = 0.2f;

    private const float LedgeEdgeInset = 0.08f;
    private const float LedgeWallGap = 0.025f;
    private const float HangHandHeight = 0.94f;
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
    private FrogLedgePose _ledgePose;
    private Ledge? _ledge;
    private Ledge? _releasedLedge;
    private Vector3 _releasedLedgePosition;
    private Vector3 _lastLedgePosition;
    private Vector3 _ledgeMotionStart;
    private float _ledgeElapsed;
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
        _ledgePose = new FrogLedgePose(_mesh,
            _mesh.GetNode<Skeleton3D>("FrogHero/SmartRigArmature/Skeleton3D"));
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
        ledge = default;
        float radius = CapsuleRadius;
        Vector3 low = feet + Vector3.Up * Mathf.Max(0.05f, LedgeMinimumHeight - ContactTolerance);
        var face = LedgeRay(low, low + approach * (radius + LedgeReach));
        if (face.Count == 0)
            return false;

        Vector3 normal = face["normal"].AsVector3();
        if (Mathf.Abs(normal.Y) > MaximumWallNormalY)
            return false;

        Vector3 outward = new Vector3(normal.X, 0f, normal.Z).Normalized();
        WallContact wall = new(face["rid"].AsRid(), outward);
        if (outward.Dot(approach) > -0.2f || !CanJumpFrom(wall))
            return false;

        Vector3 facePoint = face["position"].AsVector3();
        facePoint.Y = feet.Y;
        Vector3 nearTop = facePoint - outward * LedgeEdgeInset;
        Vector3 landingProbe = facePoint - outward * (radius + LedgeEdgeInset);
        float top = feet.Y + LedgeMaximumHeight + ContactTolerance;
        if (!TryLedgeTop(wall, nearTop, top, feet.Y, out Vector3 edgeSurface)
            || !TryLedgeTop(wall, landingProbe, top, feet.Y, out Vector3 landingSurface))
            return false;

        float height = edgeSurface.Y - feet.Y;
        if (height < lowestCatchHeight || height > LedgeMaximumHeight)
            return false;

        Vector3 edge = facePoint with { Y = edgeSurface.Y };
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

    private bool LedgeStillExists(Ledge ledge)
    {
        Vector3 wallOffset = ledge.Wall.Direction * LedgeEdgeInset;
        Vector3 justBelowEdge = ledge.Edge - Vector3.Up * ContactTolerance * 2f;
        var face = LedgeRay(justBelowEdge + wallOffset, justBelowEdge - wallOffset);
        if (face.Count == 0 || face["rid"].AsRid() != ledge.Wall.Collider
            || face["normal"].AsVector3().Dot(ledge.Wall.Direction) < 0.9f
            || face["position"].AsVector3().DistanceTo(justBelowEdge) > ContactTolerance)
            return false;

        return TryLedgeTop(ledge.Wall, ledge.Edge - wallOffset,
            ledge.Edge.Y + ContactTolerance, ledge.Edge.Y - ContactTolerance, out _)
            && TryLedgeTop(ledge.Wall, ledge.AboveLanding, ledge.LandingY + FeetOffset + ContactTolerance,
                ledge.LandingY + FeetOffset - ContactTolerance, out _);
    }

    private bool PathIsClear(Vector3 from, Vector3 to) => !TestMove(
        GlobalTransform with { Origin = from }, to - from, safeMargin: SafeMargin);

    private bool BeginLedgeCatch(Ledge ledge, float delta)
    {
        _ledge = ledge;
        _ledgeMotionStart = GlobalPosition;
        _ledgeElapsed = _ledgePoseWeight = 0f;
        _movement.SetLedgeState(LedgeCatch);
        _wallContact = null;
        _wallJumpControlRemaining = 0f;
        Velocity = Vector3.Zero;
        ConsumeJump();
        _tongue.ReleaseAttachment();
        UpdateLedgePose(ledge, delta);
        return true;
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
                _tongue.UpdateVisual();
                return true;
            }
            if (progress >= 1f)
            {
                LeaveLedge();
                return false;
            }
        }

        _ledgePoseWeight = Mathf.Lerp(_climbInitialPoseWeight, 1f, Mathf.Min(progress * 6f, 1f))
            * (1f - EaseLedgeMotion(Mathf.Clamp((progress - 0.32f) / 0.60f, 0f, 1f)));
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
        FaceDirection(-ledge.Wall.Direction, Mathf.Min(TurnSpeed * delta, 1f));
        _ledgePose.Restore();
        if (_animationState != PlayerAnimationState.Falling)
        {
            _animationTree.Set("parameters/Movement/Falling/blend_position", 0f);
            _animationTree.Set("parameters/MovementClock/scale", 1f);
            _animationPlayback.Travel("Falling");
            _animationState = PlayerAnimationState.Falling;
        }
        _animationTree.Advance(GameplayState == LedgeHang ? 0.0 : delta);
        _ledgePose.Apply(ledge.Edge, ledge.Wall.Direction, _ledgePoseWeight);
        _tongue.UpdateVisual();
    }

    private bool TrySmallStep(float delta)
    {
        Vector3 horizontal = new Vector3(Velocity.X, 0f, Velocity.Z) * delta;
        if (MaximumStepHeight <= 0f || horizontal.LengthSquared() < 0.0001f)
            return false;

        Transform3D start = GlobalTransform;
        if (!TestMove(start, horizontal, _stepCollision, safeMargin: SafeMargin)
            || Walkable(_stepCollision.GetNormal()))
            return false;

        float margin = SafeMargin * 2f;
        Vector3 rise = Vector3.Up * (MaximumStepHeight + margin);
        Vector3 raised = start.Origin + rise;
        Vector3 over = raised + horizontal;
        Vector3 down = -rise - Vector3.Up * margin;
        if (!PathIsClear(start.Origin, raised) || !PathIsClear(raised, over)
            || !TestMove(start with { Origin = over }, down, _stepCollision, safeMargin: SafeMargin)
            || !Walkable(_stepCollision.GetNormal()))
            return false;

        float gainedHeight = rise.Y + _stepCollision.GetTravel().Y;
        if (gainedHeight <= margin || gainedHeight > MaximumStepHeight + SafeMargin)
            return false;

        Vector3 velocity = Velocity;
        MoveAndCollide(rise, safeMargin: SafeMargin);
        MoveAndCollide(horizontal, safeMargin: SafeMargin);
        Velocity = down / delta;
        MoveAndCheckWall();
        Velocity = velocity with { Y = 0f };
        return true;
    }
}
