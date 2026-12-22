using Godot;

public partial class PlayerController
{
    [ExportGroup("Combat")]
    /// <summary>Seconds after a hit when nothing can hit him again.</summary>
    [Export(PropertyHint.Range, "0,5,0.1")] public float HitSafeTime = 1.5f;

    /// <summary>Forward speed he keeps when he springs off an enemy his tongue pulled him to. He runs at 10.</summary>
    [Export(PropertyHint.Range, "0,20,0.5")] public float ZipExitSpeed = 6f;

    private float _hitSafeRemaining;
    private bool _zipJump;
    private bool _bounced;
    private const float ZipArrival = 0.35f;

    public bool IsSafeFromHits => _hitSafeRemaining > 0f;

    /// <summary>True for the higher bounce: jump is held, or was tapped during the zip.</summary>
    public bool WantsHighBounce => Input.IsActionPressed("jump") || _zipJump;

    /// <summary>True while the tongue is pulling him to this enemy.</summary>
    public bool IsZippingTo(ITongueTarget enemy) => _tongue.Catch == enemy;

    /// <summary>True once a zip has put his feet on this enemy.</summary>
    public bool HasZippedTo(ITongueTarget enemy) =>
        IsZippingTo(enemy) && GlobalPosition.DistanceTo(enemy.TonguePerch) < ZipArrival;

    /// <summary>Springs him off an enemy he landed on, with his air dash and tongue back.</summary>
    public void BounceUp(float speed)
    {
        // The pull slows to nothing as he arrives, so his way out comes from the shot.
        Vector3 forward = _tongue.Catch != null ? _tongue.ShotDirection * ZipExitSpeed : Velocity;
        LeaveCurrentMove();
        _movement.RechargeAirDash();
        _bounced = true;
        Velocity = new Vector3(forward.X, speed, forward.Z);
        MoveAndCheckWall();
        EmitSignal(SignalName.Bounced);
    }

    /// <summary>Knocks him away from a hit. Returns false if he was still safe from the last one.</summary>
    public bool KnockBack(Vector3 velocity)
    {
        if (IsSafeFromHits)
            return false;
        _hitSafeRemaining = HitSafeTime;
        LeaveCurrentMove();
        // Steering fades back in the way it does after a wall kick.
        _wallJumpControlRemaining = WallJumpControlLock * 2f;
        Velocity = velocity;
        MoveAndCheckWall();
        EmitSignal(SignalName.Knocked);
        return true;
    }

    private void LeaveCurrentMove()
    {
        if (_ledge.HasValue)
            LeaveLedge();
        _tongueRequested = false;
        _zipJump = false;
        _carried = Vector3.Zero;
        _tongue.ReleaseAttachment();
        _movement.ResetAirborneMovement();
        ClearWallSlide();
        ConsumeJump();
        _jumpCutConsumed = true; // Letting go of jump must not cut the launch short.
    }
}
