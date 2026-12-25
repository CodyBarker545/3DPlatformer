using Godot;

public partial class PlayerController
{
    [ExportGroup("Combat")]
    /// <summary>Seconds after a hit when nothing can hit him again.</summary>
    [Export(PropertyHint.Range, "0,5,0.1")] public float HitSafeTime = 1.5f;

    /// <summary>Forward speed he keeps when he springs off an enemy his tongue pulled him to. He runs at 10.</summary>
    [Export(PropertyHint.Range, "0,20,0.5")] public float ZipExitSpeed = 6f;

    /// <summary>A tap of jump this many seconds before he lands on an enemy still gives the high bounce.</summary>
    [Export(PropertyHint.Range, "0,0.5,0.01")] public float BounceTapBefore = 0.2f;

    /// <summary>A tap this many seconds after a short bounce still turns it into the high one.</summary>
    [Export(PropertyHint.Range, "0,0.5,0.01")] public float BounceTapAfter = 0.12f;

    private float _bounceTapRemaining;
    private float _lateBounceRemaining;
    private float _lateBounceSpeed;
    private float _bounceStartY;
    private float _hitSafeRemaining;
    private bool _zipJump;
    private bool _bounced;
    private const float ZipArrival = 0.35f;

    public bool IsSafeFromHits => _hitSafeRemaining > 0f;

    /// <summary>True for the higher bounce: jump is held, was tapped just before, or was tapped during the zip.</summary>
    public bool WantsHighBounce => Input.IsActionPressed("jump") || _zipJump || _bounceTapRemaining > 0f;

    /// <summary>True while the tongue is pulling him to this enemy.</summary>
    public bool IsZippingTo(ITongueTarget enemy) => _tongue.Catch == enemy;

    /// <summary>True once a zip has put his feet on this enemy.</summary>
    public bool HasZippedTo(ITongueTarget enemy) =>
        IsZippingTo(enemy) && GlobalPosition.DistanceTo(enemy.TonguePerch) < ZipArrival;

    /// <summary>Springs him off an enemy: high if he jumps as he lands, short if he does not.</summary>
    public void BounceOff(float shortSpeed, float highSpeed)
    {
        bool high = WantsHighBounce;
        BounceUp(high ? highSpeed : shortSpeed);
        if (high)
            return;
        _lateBounceRemaining = BounceTapAfter;
        _lateBounceSpeed = highSpeed;
        _bounceStartY = GlobalPosition.Y;
    }

    // A tap just after a short bounce tops it up to exactly the height a well-timed one gives.
    private void AdvanceBounceTaps(bool jumpPressed, float step)
    {
        if (jumpPressed && _lateBounceRemaining > 0f && !IsOnFloor())
        {
            float risen = Mathf.Max(0f, GlobalPosition.Y - _bounceStartY);
            float speed = Mathf.Sqrt(Mathf.Max(0f, _lateBounceSpeed * _lateBounceSpeed - 2f * Gravity * risen));
            Velocity = new Vector3(Velocity.X, Mathf.Max(Velocity.Y, speed), Velocity.Z);
            _lateBounceRemaining = 0f;
            ConsumeJump();
            _jumpCutConsumed = true;
            return;
        }
        _bounceTapRemaining = jumpPressed ? BounceTapBefore : Mathf.Max(0f, _bounceTapRemaining - step);
        _lateBounceRemaining = Mathf.Max(0f, _lateBounceRemaining - step);
    }

    /// <summary>Springs him off an enemy he landed on, with his air dash and tongue shot back.</summary>
    public void BounceUp(float speed)
    {
        // The pull slows to nothing as he arrives, so his way out comes from the shot.
        Vector3 forward = _tongue.Catch != null ? _tongue.ShotDirection * ZipExitSpeed : Velocity;
        LeaveCurrentMove();
        _movement.RechargeAirDash();
        _tongue.Recharge();
        _bounced = true;
        Velocity = new Vector3(forward.X, speed, forward.Z);
        MoveAndCheckWall();
        EmitSignal(SignalName.Bounced);
    }

    /// <summary>Knocks him away from a hit, which costs one health. Returns false if he was still safe from the last one.</summary>
    public bool KnockBack(Vector3 velocity)
    {
        if (IsSafeFromHits || IsDefeated || CannotBeHurt)
            return false;
        _hitSafeRemaining = HitSafeTime;
        LeaveCurrentMove();
        // Steering fades back in the way it does after a wall kick.
        _wallJumpControlRemaining = WallJumpControlLock * 2f;
        Velocity = velocity;
        MoveAndCheckWall();
        LoseHealth();
        EmitSignal(SignalName.Knocked);
        return true;
    }

    private void LeaveCurrentMove()
    {
        if (_ledge.HasValue)
            LeaveLedge();
        _tongueRequested = false;
        _zipJump = false;
        _bounceTapRemaining = _lateBounceRemaining = 0f;
        _carried = Vector3.Zero;
        _tongue.ReleaseAttachment();
        _hook = null;
        _movement.ResetAirborneMovement();
        ClearWallSlide();
        ConsumeJump();
        _jumpCutConsumed = true; // Letting go of jump must not cut the launch short.
    }
}
