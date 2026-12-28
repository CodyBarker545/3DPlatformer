using Godot;

public partial class TongueGrapple : Node3D
{
    /// <summary>The shot hit something that will not hold it.</summary>
    [Signal] public delegate void SlippedOffEventHandler();
    /// <summary>The tongue is back in his mouth. A reset does not raise this.</summary>
    [Signal] public delegate void ReturnedEventHandler();
    /// <summary>The tip met something, at this point and facing. Held is false when it slips off or is blocked.</summary>
    [Signal] public delegate void StruckEventHandler(Vector3 at, Vector3 normal, Node3D what, bool held);

    [Export(PropertyHint.Range, "0.5,30,0.25")] public float Range { get; set; } = 8.5f;
    [Export(PropertyHint.Range, "1,120,1")] public float ExtensionSpeed { get; set; } = 70f;
    [Export(PropertyHint.Range, "1,120,1")] public float RetractionSpeed { get; set; } = 85f;
    [Export(PropertyHint.Range, "1,40,1")] public float PullSpeed { get; set; } = 20f;
    [Export(PropertyHint.Range, "0.1,3,0.05")] public float PullTimeout { get; set; } = 1.2f;
    /// <summary>How far off an enemy the reticle may be and still hit it, in degrees. Swing hooks get the same help. 0 turns the help off.</summary>
    [Export(PropertyHint.Range, "0,15,0.5")] public float AimHelp { get; set; } = 5f;
    /// <summary>Shots he gets each time he is in the air. Landing, a ledge, a wall kick, a swing or an enemy gives them back.
    /// Being pulled to a wall uses one, even from the ground. 0 takes the limit off.</summary>
    [Export(PropertyHint.Range, "0,5,1")] public float AirShots { get; set; } = 1f;
    [Export(PropertyHint.Layers3DPhysics)] public uint SurfaceMask { get; set; } = uint.MaxValue;

    private enum Phase { Ready, Extending, Attached, Retracting }

    private const float SurfaceClearance = 0.02f;
    private const float ArrivalDistance = 0.035f;
    private const float StallTimeout = 0.10f;
    /// <summary>Anything in this group is too wet or smooth to hold: the tongue slips off.</summary>
    public static readonly StringName SlickGroup = "tongue_slick";

    private const float CatchDepth = 0.3f; // How far below the perch the tongue holds an enemy.

    private CharacterBody3D _player;
    private CollisionShape3D _bodyShape;
    private BoneAttachment3D _mouthAttachment;
    private Node3D _mouth;
    private Node3D _visualRoot;
    private Vector3 _shotOrigin;
    private Control _reticle;
    private TongueView _view;
    private PhysicsRayQueryParameters3D _shotQuery;
    private Phase _phase;
    private Vector3 _shotDirection;
    private Vector3 _tip;
    private float _remainingRange;
    private Node3D _surface;
    private Vector3 _contactPoint;
    private Vector3 _contactNormal;
    private Vector3 _surfaceNormal = Vector3.Up;
    private int _airShotsUsed;
    private float _pullTime;
    private float _stallTime;
    private float _lastDistance; // From the end of the pull, a tick ago.

    public bool CanFire => _phase == Phase.Ready;
    /// <summary>False once he has used his shot in the air and has not earned it back.</summary>
    public bool HasShot => AirShots <= 0f || _airShotsUsed < AirShots;
    /// <summary>Counts tries with no shot left, so sound and pose can answer each one.</summary>
    public int EmptyCount { get; private set; }
    public bool IsExtending => _phase == Phase.Extending;
    public bool IsAttached => _phase == Phase.Attached;
    /// <summary>The enemy he is zipping to, or null.</summary>
    public ITongueTarget Catch { get; private set; }
    /// <summary>The hook he is swinging under, or null.</summary>
    public SwingHook Hook { get; private set; }
    /// <summary>On its way home from a hook he let go of.</summary>
    public bool IsLeavingHook { get; private set; }
    public Vector3 Tip => _tip;
    /// <summary>Counts shots, so the body pose can react to each one.</summary>
    public int ShotCount { get; private set; }
    public Vector3 ShotDirection => _shotDirection;
    /// <summary>From the body to where the current pull ends.</summary>
    public Vector3 PullOffset { get; private set; }
    /// <summary>Metres left once this tick's pull has moved the body.</summary>
    public float PullRemaining { get; private set; }

    // The shot reaction and pull pose move the drawn mouth. Shots start from, and return to,
    // the mouth of the movement pose underneath, so those poses never change a result.
    private Vector3 ShotOrigin => _visualRoot.GlobalTransform * _shotOrigin;

    public override void _Ready()
    {
        _player = GetParent<CharacterBody3D>();
        _bodyShape = _player.GetNode<CollisionShape3D>("CollisionShape3D");
        _mouthAttachment = _player.GetNode<BoneAttachment3D>("VisualRoot/MouthAttachment");
        // Levels save the bone's number, which changes whenever the skeleton gains bones.
        _mouthAttachment.BoneName = "mixamorig_Head";
        _mouth = _mouthAttachment.GetNode<Node3D>("TongueOrigin");
        _visualRoot = _mouthAttachment.GetParent<Node3D>();
        _reticle = _player.GetNode<Control>("TongueAimHUD/Center/Reticle");
        _shotQuery = new PhysicsRayQueryParameters3D { Exclude = [_player.GetRid()] };

        _view = GetNode<TongueView>("TongueView");
    }

    /// <summary>Call after the movement animation advances and before the tongue poses are added.</summary>
    public void CaptureShotOrigin()
    {
        _mouthAttachment.OnSkeletonUpdate();
        _shotOrigin = _visualRoot.GlobalTransform.AffineInverse() * _mouth.GlobalPosition;
    }

    public Vector3 GetAimPoint(Camera3D camera)
    {
        Vector2 screenPoint = ReticleScreenPoint;
        Vector3 look = camera.ProjectRayNormal(screenPoint);
        _shotQuery.From = camera.ProjectRayOrigin(screenPoint);
        float aimDistance = Range + _shotQuery.From.DistanceTo(ShotOrigin);
        _shotQuery.To = _shotQuery.From + look * aimDistance;
        _shotQuery.CollisionMask = SurfaceMask;
        var hit = _player.GetWorld3D().DirectSpaceState.IntersectRay(_shotQuery);
        // The ring he just left can hang between the camera and him. It must not take the aim from the next one.
        float past = (ShotOrigin - _shotQuery.From).Dot(look);
        if (hit.Count > 0 && hit["collider"].AsGodotObject() is SwingHook
            && (hit["position"].AsVector3() - _shotQuery.From).Dot(look) < past)
        {
            _shotQuery.From += look * past;
            hit = _player.GetWorld3D().DirectSpaceState.IntersectRay(_shotQuery);
        }
        if (hit.Count > 0 && hit["collider"].AsGodotObject() is ITongueTarget or SwingHook)
            return hit["position"].AsVector3();
        Vector3 aimPoint = hit.Count > 0 ? hit["position"].AsVector3() : _shotQuery.To;
        return NearestTarget(camera.ProjectRayOrigin(screenPoint), look) ?? aimPoint;
    }

    // The enemy or swing hook closest to the reticle, if it is close enough, in reach and in plain sight of his mouth.
    private Vector3? NearestTarget(Vector3 eye, Vector3 look)
    {
        if (AimHelp <= 0f)
            return null;
        var space = _player.GetWorld3D().DirectSpaceState;
        Vector3 mouth = ShotOrigin;
        using var around = new PhysicsShapeQueryParameters3D
        {
            Shape = new SphereShape3D { Radius = Range }, Transform = new Transform3D(Basis.Identity, mouth),
            CollisionMask = SurfaceMask, Exclude = [_player.GetRid()]
        };
        Vector3? best = null;
        float closest = Mathf.DegToRad(AimHelp);
        foreach (var found in space.IntersectShape(around, 128))
        {
            if (found["collider"].AsGodotObject() is not (Node3D enemy and (ITongueTarget or SwingHook)))
                continue;
            Vector3 middle = enemy is ITongueTarget target
                ? (enemy.GlobalPosition + target.TonguePerch) * 0.5f : enemy.GlobalPosition;
            float angle = look.AngleTo(middle - eye);
            if (angle >= closest || mouth.DistanceTo(middle) > Range || (enemy is SwingHook && (middle - mouth).Dot(look) < 0f))
                continue;
            _shotQuery.From = mouth;
            _shotQuery.To = middle;
            var sight = space.IntersectRay(_shotQuery);
            if (sight.Count == 0 || sight["collider"].AsGodotObject() != enemy)
                continue;
            closest = angle;
            best = middle;
        }
        return best;
    }

    public Vector2 ReticleScreenPoint => _reticle.GetGlobalTransformWithCanvas() * (_reticle.Size * 0.5f);

    public void FireAtReticle(Vector3 aimPoint, Camera3D camera) =>
        Fire(aimPoint, camera.ProjectRayNormal(ReticleScreenPoint));

    /// <summary>Gives back his shot in the air.</summary>
    public void Recharge() => _airShotsUsed = 0;

    public void Fire(Vector3 aimPoint, Vector3 cameraForward)
    {
        if (!HasShot)
        {
            EmptyCount++;
            return;
        }
        if (!_player.IsOnFloor())
            _airShotsUsed++;
        _tip = ShotOrigin;
        // Pressed against a wall, the mouth sits just inside it and a ray from there would pass
        // through. Start from the body so a hugged wall still blocks the shot.
        Vector3 center = _bodyShape.GlobalPosition;
        _shotQuery.From = center;
        _shotQuery.To = _tip;
        _shotQuery.CollisionMask = SurfaceMask;
        var blocked = _player.GetWorld3D().DirectSpaceState.IntersectRay(_shotQuery);
        if (blocked.Count > 0)
        {
            Vector3 face = blocked["position"].AsVector3();
            _tip = face + (center - face).LimitLength(0.05f);
        }
        Vector3 direction = aimPoint - _tip;
        _shotDirection = direction.Dot(cameraForward) > 0f ? direction.Normalized() : cameraForward.Normalized();
        _remainingRange = Range;
        _phase = Phase.Extending;
        ShotCount++;
    }

    public void Advance(float delta)
    {
        if (Hook != null)
        {
            if (IsInstanceValid(Hook) && Hook.IsInsideTree())
                _tip = Hook.GlobalPosition;
            else
                Retract();
        }
        if (_phase == Phase.Extending)
            Extend(delta);
        else if (_phase == Phase.Retracting)
        {
            Vector3 mouth = ShotOrigin;
            _tip = _tip.MoveToward(mouth, RetractionSpeed * delta);
            if (_tip == mouth)
            {
                _phase = Phase.Ready;
                IsLeavingHook = false;
                EmitSignal(SignalName.Returned);
            }
        }
    }

    private void Extend(float delta)
    {
        float travel = Mathf.Min(_remainingRange, ExtensionSpeed * delta);
        _shotQuery.From = _tip;
        _shotQuery.To = _tip + _shotDirection * travel;
        _shotQuery.CollisionMask = SurfaceMask;
        var hit = _player.GetWorld3D().DirectSpaceState.IntersectRay(_shotQuery);
        if (hit.Count == 0)
        {
            _tip = _shotQuery.To;
            _remainingRange -= travel;
            if (_remainingRange <= 0f)
                Retract();
            return;
        }

        _tip = hit["position"].AsVector3();
        Vector3 at = _tip, normal = hit["normal"].AsVector3();
        var what = hit["collider"].AsGodotObject() as Node3D;
        if (hit["collider"].AsGodotObject() is ITongueTarget target)
        {
            if (!target.TakeTongueHit(_shotDirection))
            {
                EmitSignal(SignalName.SlippedOff);
                Retract();
                EmitSignal(SignalName.Struck, at, normal, what, false);
                return;
            }
            Catch = target;
            Recharge();
            _pullTime = _stallTime = 0f;
            _phase = Phase.Attached;
            EmitSignal(SignalName.Struck, at, normal, what, true);
            return;
        }

        if (what is SwingHook hook)
        {
            Hook = hook;
            _tip = hook.GlobalPosition;
            _phase = Phase.Attached;
            EmitSignal(SignalName.Struck, at, normal, what, true);
            return;
        }

        if (hit["collider"].AsGodotObject() is Node wall && wall.IsInGroup(SlickGroup))
        {
            EmitSignal(SignalName.SlippedOff);
            Retract();
            EmitSignal(SignalName.Struck, at, normal, what, false);
            return;
        }

        _contactPoint = _tip;
        _contactNormal = hit["normal"].AsVector3();
        _surface = hit["collider"].AsGodotObject() as Node3D;
        if (_surface != null)
        {
            _contactPoint = _surface.ToLocal(_contactPoint);
            _contactNormal = _surface.GlobalBasis.Transposed() * _contactNormal;
        }

        _airShotsUsed = Mathf.Max(_airShotsUsed, 1);
        _pullTime = 0f;
        _stallTime = 0f;
        _lastDistance = float.PositiveInfinity;
        _phase = Phase.Attached;
        EmitSignal(SignalName.Struck, at, normal, what, true);
    }

    public bool TryGetPullVelocity(float delta, float maximumWallNormalY, out Vector3 velocity)
    {
        velocity = Vector3.Zero;
        if (_phase != Phase.Attached)
            return false;

        if (Catch != null)
            return TryGetZipVelocity(delta, out velocity);

        if (_surface != null && (!IsInstanceValid(_surface) || !_surface.IsInsideTree()))
        {
            Retract();
            return false;
        }

        _tip = _surface == null ? _contactPoint : _surface.ToGlobal(_contactPoint);
        Vector3 normal = _surface == null ? _contactNormal
            : (_surface.GlobalBasis.Inverse().Transposed() * _contactNormal).Normalized();
        _surfaceNormal = normal;

        // Keep the tongue on the contact. Move the capsule to the near side of its plane.
        var capsule = (CapsuleShape3D)_bodyShape.Shape;
        float halfSegment = capsule.Height * 0.5f - capsule.Radius;
        Vector3 capsuleUp = _bodyShape.GlobalBasis.Y.Normalized();
        float clearance = capsule.Radius + halfSegment * Mathf.Abs(normal.Dot(capsuleUp));
        bool pullToWall = Mathf.Abs(normal.Y) <= maximumWallNormalY;
        // Let the capsule make contact on walls. MoveAndSlide and the stall timer end the pull.
        Vector3 destination = _tip + normal * (clearance + (pullToWall ? -SurfaceClearance : SurfaceClearance));
        Vector3 offset = destination - _bodyShape.GlobalPosition;
        PullOffset = offset;
        PullRemaining = Mathf.Max(0f, offset.Length() - PullSpeed * delta);
        bool arrived = !pullToWall && offset.LengthSquared() <= ArrivalDistance * ArrivalDistance;
        if (arrived || _pullTime >= PullTimeout)
        {
            // Being set down on top of something is a landing, a moment before his feet touch.
            if (arrived && normal.Y > 0f)
                Recharge();
            Retract();
            return false;
        }

        velocity = offset.LimitLength(PullSpeed * delta) / delta;
        return true;
    }

    // He stops on the perch and waits there for the enemy to throw him off.
    private bool TryGetZipVelocity(float delta, out Vector3 velocity)
    {
        velocity = Vector3.Zero;
        if (!IsInstanceValid((GodotObject)Catch) || _pullTime >= PullTimeout)
        {
            Retract();
            return false;
        }

        _tip = Catch.TonguePerch + Vector3.Down * CatchDepth;
        _surfaceNormal = -_shotDirection;
        PullOffset = Catch.TonguePerch - _player.GlobalPosition;
        PullRemaining = Mathf.Max(0f, PullOffset.Length() - PullSpeed * delta);
        velocity = PullOffset.LimitLength(PullSpeed * delta) / delta;
        return true;
    }

    public bool FinishPullStep(float delta, Vector3 requestedMove, Vector3 actualMove)
    {
        _pullTime += delta;
        bool stalled;
        if (Catch != null)
            stalled = actualMove.Dot(requestedMove.Normalized()) < requestedMove.Length() * 0.1f;
        else
        {
            // Only getting closer counts. Being swept along by a wall that moves is not being pulled.
            float distance = PullOffset.Length();
            stalled = _lastDistance - distance < PullSpeed * delta * 0.1f;
            _lastDistance = distance;
        }
        _stallTime = stalled ? _stallTime + delta : 0f;
        if (_stallTime < StallTimeout)
            return false;

        Retract();
        return true;
    }

    private void Retract()
    {
        _surface = null;
        Catch = null;
        IsLeavingHook = Hook != null;
        Hook = null;
        _phase = Phase.Retracting;
    }

    public void ReleaseAttachment()
    {
        if (IsAttached)
            Retract();
    }

    public void Reset()
    {
        _surface = null;
        Catch = null;
        Hook = null;
        IsLeavingHook = false;
        _phase = Phase.Ready;
        Recharge();
        _view.Clear();
    }

    /// <summary>Call once a tick, after the pose is final. Also finishes the swallow once the tongue is ready again.</summary>
    public void UpdateVisual()
    {
        // The controller advances the animation manually before drawing the tongue.
        _mouthAttachment.OnSkeletonUpdate();
        if (Hook != null)
            _surfaceNormal = (_mouth.GlobalPosition - _tip).Normalized();
        TongueShape.Phase phase = _phase switch
        {
            Phase.Extending => TongueShape.Phase.Extending,
            Phase.Attached => TongueShape.Phase.Attached,
            Phase.Retracting => TongueShape.Phase.Retracting,
            _ => TongueShape.Phase.Idle
        };
        _view.Draw(phase, _tip, ShotOrigin, _surfaceNormal, Range, (float)GetPhysicsProcessDeltaTime());
    }
}
