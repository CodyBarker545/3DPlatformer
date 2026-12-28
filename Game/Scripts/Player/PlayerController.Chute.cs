using Godot;

/// <summary>Slippery ground in the group "chute": he slides down it by himself, steers and can jump off with all his speed.</summary>
public partial class PlayerController
{
    [ExportGroup("Chute")]
    /// <summary>How hard the slope pulls him. Higher gets fast sooner.</summary>
    [Export(PropertyHint.Range, "5,80,1")] public float ChuteGravity = 34f;
    [Export(PropertyHint.Range, "5,30,0.5")] public float ChuteMaximumSpeed = 18f;
    /// <summary>How hard he steers to the sides.</summary>
    [Export(PropertyHint.Range, "0,60,1")] public float ChuteSteering = 26f;
    /// <summary>Part of the steering that also works straight ahead and back.</summary>
    [Export(PropertyHint.Range, "0,1,0.05")] public float ChuteBraking = 0.2f;

    /// <summary>How quickly the view swings round behind him while the mouse rests. 0 leaves it to the mouse.</summary>
    [Export(PropertyHint.Range, "0,10,0.5")] public float ChuteCameraTurn = 4f;

    public static readonly StringName ChuteGroup = "chute";

    public bool IsOnChute { get; private set; }

    // Runs the whole tick while he is on a chute. Returns false when he is not.
    private bool AdvanceChute(float step, bool jumpPressed, bool wasGrounded)
    {
        bool was = IsOnChute;
        IsOnChute = wasGrounded && ChuteBelow(out _);
        if (!IsOnChute || !ChuteBelow(out Vector3 normal))
        {
            if (was)
                _movement.SetChute(false);
            return false;
        }
        _movement.SetChute(true);
        _movement.RechargeAirDash();

        Vector3 flat = new(Velocity.X, 0f, Velocity.Z);
        Vector3 downhill = new(normal.X, 0f, normal.Z);
        flat += downhill * normal.Y * ChuteGravity * step;
        Vector3 wish = CalculateCameraRelativeMovement(ReadMovementInput(), _camera.GlobalBasis.X, -_camera.GlobalBasis.Z, 1f);
        if (flat.LengthSquared() > 0.01f)
        {
            Vector3 ahead = flat.Normalized() * wish.Dot(flat.Normalized());
            wish = wish - ahead + ahead * ChuteBraking;
        }
        flat = (flat + wish * ChuteSteering * step).LimitLength(ChuteMaximumSpeed);

        bool jumped = jumpPressed || _jumpBufferRemaining > 0f;
        if (jumped)
        {
            ConsumeJump();
            _movement.SetChute(false);
            IsOnChute = false;
        }
        // Off the end or into the air he keeps his speed, as after a swing.
        _movement.BeginFlight();
        Velocity = flat + Vector3.Up * (jumped ? JumpVelocity : -(normal.X * flat.X + normal.Z * flat.Z) / normal.Y);
        if (jumped)
            EmitSignal(SignalName.Jumped, (int)JumpKind.Jump);
        if (_camera.GetParent() is ThirdPersonCamera view)
            view.Follow(flat, ChuteCameraTurn, step);
        FaceDirection(flat, Mathf.Clamp(TurnSpeed * step, 0f, 1f));
        ResetTurnaroundVisual();
        MoveAndCheckWall();
        UpdateAnimation(step, jumped, wasGrounded);
        DrawTongue();
        return true;
    }

    private bool ChuteBelow(out Vector3 normal)
    {
        Vector3 from = GlobalPosition + Vector3.Up * 0.5f;
        var hit = GetWorld3D().DirectSpaceState.IntersectRay(
            PhysicsRayQueryParameters3D.Create(from, from + Vector3.Down * 1.1f, CollisionMask, [GetRid()]));
        normal = hit.Count > 0 ? hit["normal"].AsVector3() : Vector3.Up;
        return hit.Count > 0 && normal.Y > 0.5f && hit["collider"].As<Node>() is { } floor && floor.IsInGroup(ChuteGroup);
    }
}
