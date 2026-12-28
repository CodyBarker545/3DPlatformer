using Godot;

/// <summary>Swinging under a hook his tongue stuck to. TongueSwing holds the rules.</summary>
public partial class PlayerController
{
    [ExportGroup("Tongue Swing")]
    /// <summary>A tongue that caught the hook from closer by lets out to this, from the hook to his middle. 2 leaves it as it was shot.</summary>
    [Export(PropertyHint.Range, "2,8.5,0.25")] public float SwingLength = 6.5f;
    /// <summary>Fastest it lets out, in metres a second.</summary>
    [Export(PropertyHint.Range, "2,30,0.5")] public float SwingLetOutSpeed = 12f;
    /// <summary>Metres a second he pulls himself up while the left mouse button is held.</summary>
    [Export(PropertyHint.Range, "0,20,0.5")] public float SwingReelInSpeed = 5f;
    /// <summary>Metres a second he lets himself down while the right mouse button is held.</summary>
    [Export(PropertyHint.Range, "0,20,0.5")] public float SwingReelOutSpeed = 6f;
    /// <summary>He cannot pull himself closer to the hook than this.</summary>
    [Export(PropertyHint.Range, "2,8.5,0.25")] public float SwingShortestLength = 2.5f;
    /// <summary>Nor let himself down further. The tongue's own reach is always the limit.</summary>
    [Export(PropertyHint.Range, "2,8.5,0.25")] public float SwingLongestLength = 8.5f;
    /// <summary>How much speed pulling himself up costs, given back on the way down. 1 is a real weight, 0 is free.</summary>
    [Export(PropertyHint.Range, "0,1,0.05")] public float SwingReelWeight = 0.35f;
    /// <summary>Pull while he swings. Higher crosses faster.</summary>
    [Export(PropertyHint.Range, "5,80,1")] public float SwingGravity = 28f;
    /// <summary>How hard steering the way he is moving speeds him up.</summary>
    [Export(PropertyHint.Range, "0,60,1")] public float SwingPump = 14f;
    /// <summary>How hard steering against it slows him. Less than the pump, or holding one way would never build up a swing.</summary>
    [Export(PropertyHint.Range, "0,60,1")] public float SwingBrake = 10f;
    /// <summary>Degrees a second that steering sideways turns the swing.</summary>
    [Export(PropertyHint.Range, "0,360,5")] public float SwingTurnSpeed = 60f;
    /// <summary>Degrees from straight down where even the fastest swing turns back.</summary>
    [Export(PropertyHint.Range, "50,110,1")] public float SwingMaximumAngle = 80f;
    [Export(PropertyHint.Range, "5,40,0.5")] public float SwingMaximumSpeed = 19f;
    /// <summary>Seconds for speed away from the hook to bend into the arc as the tongue goes tight. Lower is snappier.</summary>
    [Export(PropertyHint.Range, "0.04,0.3,0.01")] public float SwingCatchTime = 0.12f;
    /// <summary>Degrees a second that a leap at the next hook is bent to pass under it instead of over it.</summary>
    [Export(PropertyHint.Range, "0,1000,10")] public float SwingCatchTurn = 360f;
    /// <summary>How fast a sideways wobble settles into a flat arc.</summary>
    [Export(PropertyHint.Range, "0,10,0.1")] public float SwingStraighten = 4f;
    /// <summary>Metres his feet pass over the floor under the hook. The tongue shortens for this by itself.</summary>
    [Export(PropertyHint.Range, "0,3,0.05")] public float SwingFloorClearance = 0.5f;
    /// <summary>Upward speed added when he lets go.</summary>
    [Export(PropertyHint.Range, "0,10,0.1")] public float SwingReleaseLift = 3f;
    /// <summary>He always leaves going up at least this fast. A jump is 10.</summary>
    [Export(PropertyHint.Range, "0,12,0.1")] public float SwingReleaseMinimumRise = 6f;
    /// <summary>Speed above his run that he loses each second in the flight after a swing.</summary>
    [Export(PropertyHint.Range, "0,60,0.5")] public float SwingFlightDrag = 3f;

    private const float SwingBodyHeight = 0.9f; // The middle of the capsule hangs on the tongue.
    private const float SwingTuckSpeed = 6f;
    private const float SwingFloorGrace = 0.3f;
    private const float SwingWallBounce = 0.35f;

    private readonly TongueSwing _swing = new();
    private SwingHook _hook;
    private Vector3 _hookPoint;
    private Vector3 _hookVelocity;
    private bool _reelingIn, _reelingOut; // Only for buttons pressed since the catch, so the shot itself never reels.

    public bool IsSwinging => _hook != null;
    /// <summary>His speed around the hook, without the hook's own.</summary>
    public Vector3 SwingVelocity => IsSwinging ? _swing.Velocity : Vector3.Zero;
    /// <summary>Degrees from hanging straight down.</summary>
    public float SwingAngle => IsSwinging ? _swing.Angle : 0f;

    /// <summary>Degrees past straight down, seen the way he faces: negative behind the hook, positive once he is past it.</summary>
    public float SwingAhead => IsSwinging ? Mathf.Sign(_swing.Offset.Dot(_swing.Heading)) * _swing.Angle : 0f;
    /// <summary>Speed around the hook, positive the way he faces and negative on the way back.</summary>
    public float SwingSpeedAhead => IsSwinging ? _swing.Velocity.Length() * Mathf.Sign(_swing.Velocity.Dot(_swing.Heading)) : 0f;
    /// <summary>Flying off a hook he let go of, until he lands or does anything else.</summary>
    public bool IsLeaping => !IsSwinging && _movement.IsFlying && !IsOnFloor() && !IsWallSliding && !_ledge.HasValue;

    private TongueSwing.Settings SwingSettings => new(SwingGravity, SwingPump, SwingBrake, SwingTurnSpeed,
        SwingMaximumAngle, SwingMaximumSpeed, SwingCatchTime, SwingCatchTurn, SwingStraighten, SwingTuckSpeed, SwingLength,
        SwingLetOutSpeed, SwingShortestLength, Mathf.Min(SwingLongestLength, _tongue.Range), SwingReelInSpeed,
        SwingReelOutSpeed, SwingReelWeight);

    /// <summary>Runs the whole tick while his tongue holds a hook. Returns false when it does not.</summary>
    private bool AdvanceSwing(float step, bool jumpPressed, bool wasGrounded)
    {
        if (_tongue.Hook is not SwingHook hook)
        {
            _hook = null;
            return false;
        }
        if (_hook != hook)
            BeginSwing(hook);
        else
            _hookVelocity = (hook.GlobalPosition - _hookPoint) / step;
        _hookPoint = hook.GlobalPosition;

        if (jumpPressed)
        {
            LetGoOfHook(step);
            return true;
        }

        _swing.Step(step, SwingRoom(), SwingDrop(), SteeringDirection(), SwingReel(), SwingSettings);
        Vector3 middle = GlobalPosition + Vector3.Up * SwingBodyHeight;
        Vector3 move = (_hookPoint + _swing.Offset - middle) / step;
        Velocity = move;
        MoveAndCheckWall();
        for (int i = 0; i < GetSlideCollisionCount(); i++)
            _swing.Bounce(GetSlideCollision(i).GetNormal(), IsOnFloor() ? 0f : SwingWallBounce);
        // Only a blocked move changes the arc. Rounding must not.
        middle = GlobalPosition + Vector3.Up * SwingBodyHeight;
        if (middle.DistanceTo(_hookPoint + _swing.Offset) > 0.005f)
            _swing.MoveTo(middle - _hookPoint);
        Velocity = _swing.Velocity + _hookVelocity;

        // A shot from the ground drags him along it for a moment before he lifts off.
        if (IsOnFloor() && _swing.Seconds > SwingFloorGrace)
        {
            _tongue.ReleaseAttachment();
            _hook = null;
        }
        ResetTurnaroundVisual();
        FaceDirection(_swing.Heading, Mathf.Clamp(TurnSpeed * step, 0f, 1f));
        UpdateAnimation(step, false, wasGrounded, pulledByTongue: IsSwinging);
        DrawTongue();
        return true;
    }

    /// <summary>Call for input nothing on screen has used. Returns true if it was for the swing.</summary>
    private bool ReadSwingInput(InputEvent @event)
    {
        if (!IsSwinging)
            return false;
        _reelingIn |= @event.IsActionPressed("swing_reel_in");
        _reelingOut |= @event.IsActionPressed("swing_reel_out");
        return @event.IsActionPressed("tongue_grapple"); // The tongue is busy, so a click must not shoot later.
    }

    private float SwingReel()
    {
        _reelingIn &= Input.IsActionPressed("swing_reel_in");
        _reelingOut &= Input.IsActionPressed("swing_reel_out");
        return (_reelingOut ? 1f : 0f) - (_reelingIn ? 1f : 0f);
    }

    private void BeginSwing(SwingHook hook)
    {
        if (_ledge.HasValue)
            LeaveLedge(applyDropCooldown: false);
        _hook = hook;
        _tongue.Recharge();
        _hookVelocity = hook.Velocity;
        var facing = new Vector3(Mathf.Sin(_visualYaw), 0f, Mathf.Cos(_visualYaw));
        _swing.Begin(GlobalPosition + Vector3.Up * SwingBodyHeight - hook.GlobalPosition, Velocity - _hookVelocity, facing, SwingSettings);
        _reelingIn = _reelingOut = false;
        _carried = Vector3.Zero;
        LeaveKickedWall();
        _lastJumpWall = null;
        _movement.ResetAirborneMovement();
        _movement.RechargeAirDash();
        _wallJumpControlRemaining = 0f;
        ClearWallSlide();
        ForgetJumpTaps();
    }

    // Space only lets go: the same press must not also jump, kick off a wall or raise a later bounce.
    private void ForgetJumpTaps()
    {
        ConsumeJump();
        _jumpCutConsumed = true;
        _bounceTapRemaining = _lateBounceRemaining = 0f;
    }

    private void LetGoOfHook(float step)
    {
        _tongue.ReleaseAttachment();
        _hook = null;
        ForgetJumpTaps();
        _movement.RechargeAirDash();
        _movement.BeginFlight();
        Velocity = TongueSwing.LetGo(_swing.Velocity, SwingReleaseLift, SwingReleaseMinimumRise);
        CarryPlatformSpeed(_hookVelocity);
        EmitSignal(SignalName.Jumped, (int)JumpKind.SwingLeap);
        ResetTurnaroundVisual();
        MoveAndCheckWall();
        UpdateAnimation(step, jumpAccepted: true, wasGrounded: false);
        DrawTongue();
    }

    // How far he can come down before his feet are too near what is under him.
    private float SwingDrop()
    {
        Vector3 middle = GlobalPosition + Vector3.Up * SwingBodyHeight;
        var hit = LedgeRay(middle, middle + Vector3.Down * (_tongue.Range + 4f));
        return hit.Count == 0 ? float.PositiveInfinity
            : middle.Y - hit["position"].AsVector3().Y - SwingBodyHeight - SwingFloorClearance;
    }

    // Longest tongue that keeps his feet off whatever is under the hook.
    private float SwingRoom()
    {
        var hit = LedgeRay(_hookPoint, _hookPoint + Vector3.Down * (_tongue.Range + 4f));
        return hit.Count == 0 ? float.PositiveInfinity
            : _hookPoint.Y - hit["position"].AsVector3().Y - SwingBodyHeight - SwingFloorClearance;
    }
}
