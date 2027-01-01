using Godot;

/// <summary>
/// Crouches on its spring and hops at the frog in big arcs, biting as it lands. He can run under the hop.
/// A stomp always destroys it. The tongue only holds once it is down: before that it bites the tongue away.
/// </summary>
public partial class Stapler : CharacterBody3D, ITongueTarget, IBlastTarget
{
    [Signal] public delegate void CrouchedEventHandler();
    [Signal] public delegate void SnappedEventHandler();
    /// <summary>It bit the tongue away.</summary>
    [Signal] public delegate void BlockedEventHandler();
    [Signal] public delegate void HitPlayerEventHandler();
    [Signal] public delegate void DestroyedEventHandler();

    [Export(PropertyHint.Range, "1,30,0.5")] public float SightRange { get; set; } = 10f;
    [ExportGroup("Beat")]
    /// <summary>The warning before every hop.</summary>
    [Export(PropertyHint.Range, "0.1,3,0.05")] public float CrouchTime { get; set; } = 0.5f;
    /// <summary>The short stop after a hop.</summary>
    [Export(PropertyHint.Range, "0.05,2,0.05")] public float SnapTime { get; set; } = 0.35f;
    /// <summary>The long stop after the last hop in a row, or after hitting the frog.</summary>
    [Export(PropertyHint.Range, "0.1,5,0.05")] public float RestTime { get; set; } = 1.5f;
    [Export(PropertyHint.Range, "1,8,1")] public int HopsInRow { get; set; } = 3;
    [ExportGroup("Hop")]
    /// <summary>High enough to run under. The frog is 1.8 m with his hat.</summary>
    [Export(PropertyHint.Range, "0.5,8,0.1")] public float HopHeight { get; set; } = 3f;
    /// <summary>The farthest one hop takes it.</summary>
    [Export(PropertyHint.Range, "1,15,0.5")] public float HopReach { get; set; } = 7f;
    /// <summary>How much it aims ahead of a running frog. 0: where he is. 1: where he will be if he keeps straight on.</summary>
    [Export(PropertyHint.Range, "0,1,0.05")] public float Lead { get; set; } = 0.5f;
    /// <summary>Degrees a second while crouching.</summary>
    [Export(PropertyHint.Range, "0,1080,10")] public float TurnRate { get; set; } = 400f;
    [ExportGroup("Hits")]
    [Export(PropertyHint.Range, "0,20,0.5")] public float BumpSpeed { get; set; } = 9f;
    [Export(PropertyHint.Range, "0,20,0.5")] public float BumpLift { get; set; } = 5f;
    [Export(PropertyHint.Range, "0,20,0.5")] public float StompBounce { get; set; } = 6.5f;
    [Export(PropertyHint.Range, "0,20,0.5")] public float StompBounceHeld { get; set; } = 12.5f;

    private const float Gravity = 24f;
    private const float BodyHeight = 1.1f;
    // It is long: contact is measured from the nearest point of a line through its body.
    private const float HalfLength = 0.6f;
    private const float ContactRadius = 0.75f;
    private const float StompReach = 0.9f;
    /// <summary>How long after landing the bite still hurts.</summary>
    private const float BiteTime = 0.1f;
    private const float StompDeathDelay = 0.1f;
    private const float PlayerHeight = 1.8f;
    private const uint WorldLayer = 1;

    private readonly StaplerBrain _brain = new();
    private PlayerController _player;
    private Vector3 _travel;
    private float _playerFeet;
    private float _biting;
    private float _deathDelay = -1f;
    private bool _caught;

    public StaplerBrain.Mood Mood => _brain.Current;
    public float Progress => _brain.Progress;
    public bool StopsTongue => _brain.StopsTongue;
    public bool IsDying => _deathDelay >= 0f;
    public Vector3 TonguePerch => GlobalPosition + Vector3.Up * BodyHeight;

    private StaplerBrain.Settings Beat => new(SightRange, CrouchTime, SnapTime, RestTime, HopsInRow);

    public override void _PhysicsProcess(double delta)
    {
        float step = (float)delta;
        if (IsDying)
        {
            _deathDelay -= step;
            if (_deathDelay < 0f)
                BlowUp();
            return;
        }
        if (!FindPlayer() || (_caught && WaitForZip()) || IsDying)
            return;

        Vector3 offset = _player.GlobalPosition - GlobalPosition;
        _biting = Mathf.Max(0f, _biting - step);
        bool landed = IsOnFloor() && Velocity.Y <= 0f;
        if (_brain.Step(offset.Length(), CanSeePlayer(), landed, step, Beat))
            ChangeMood(offset);
        if (Mood == StaplerBrain.Mood.Crouch)
            Face(offset, TurnRate * step);

        bool flying = Mood == StaplerBrain.Mood.Hop;
        float rise = IsOnFloor() && Velocity.Y <= 0f ? 0f : Velocity.Y - Gravity * step;
        Velocity = new Vector3(flying ? _travel.X : 0f, rise, flying ? _travel.Z : 0f);
        MoveAndSlide();
        TouchPlayer();
        _playerFeet = _player.GlobalPosition.Y;
    }

    private void ChangeMood(Vector3 offset)
    {
        switch (Mood)
        {
            case StaplerBrain.Mood.Crouch:
                EmitSignal(SignalName.Crouched);
                break;
            case StaplerBrain.Mood.Hop:
                TakeOff(offset);
                break;
            case StaplerBrain.Mood.Snap or StaplerBrain.Mood.Rest when _biting <= 0f:
                _biting = BiteTime;
                EmitSignal(SignalName.Snapped);
                break;
        }
    }

    private void TakeOff(Vector3 offset)
    {
        float up = StaplerBrain.HopSpeed(HopHeight, Gravity);
        float airTime = 2f * up / Gravity;
        Vector3 travel = StaplerBrain.HopTravel(offset, _player.Velocity, airTime, Lead, HopReach);
        // Never off an edge: a shorter hop, or straight up and down.
        for (int tries = 0; tries < 4 && !FloorAt(travel); tries++)
            travel *= tries == 3 ? 0f : 0.7f;
        Face(travel, 360f);
        _travel = travel / airTime;
        Velocity = Vector3.Up * up;
    }

    private bool FloorAt(Vector3 travel)
    {
        // From hop height, so it can also hop onto something low.
        Vector3 from = GlobalPosition + travel + Vector3.Up * 1.5f;
        using var query = PhysicsRayQueryParameters3D.Create(from, from + Vector3.Down * 3f, WorldLayer, [_player.GetRid()]);
        return GetWorld3D().DirectSpaceState.IntersectRay(query).Count > 0;
    }

    private bool FindPlayer()
    {
        if (IsInstanceValid(_player))
            return true;
        _player = GetTree().GetFirstNodeInGroup("player") as PlayerController;
        if (_player == null)
            return false;
        // Contact is judged below, so it never acts as a floor or a wall for the frog.
        AddCollisionExceptionWith(_player);
        _playerFeet = _player.GlobalPosition.Y;
        return true;
    }

    private bool CanSeePlayer()
    {
        using var query = PhysicsRayQueryParameters3D.Create(GlobalPosition + Vector3.Up * 0.9f,
            _player.GlobalPosition + Vector3.Up * 0.9f, WorldLayer, [_player.GetRid()]);
        return GetWorld3D().DirectSpaceState.IntersectRay(query).Count == 0;
    }

    private void Face(Vector3 direction, float maximumDegrees)
    {
        if (new Vector2(direction.X, direction.Z).LengthSquared() < 0.0001f)
            return;
        float turn = Mathf.AngleDifference(Rotation.Y, Mathf.Atan2(-direction.X, -direction.Z));
        float limit = Mathf.DegToRad(maximumDegrees);
        RotateY(Mathf.Clamp(turn, -limit, limit));
    }

    private void TouchPlayer()
    {
        Vector3 offset = _player.GlobalPosition - GlobalPosition;
        Vector3 forward = -GlobalBasis.Z;
        offset -= forward * Mathf.Clamp(offset.Dot(forward), -HalfLength, HalfLength);
        float distance = new Vector2(offset.X, offset.Z).Length();
        if (offset.Y > BodyHeight || offset.Y < -PlayerHeight || distance > StompReach)
            return;

        // Against its own speed, so it can be stomped on the way up as well as on the way down.
        if (offset.Y > 0f && ClockerBrain.IsStomp(_playerFeet, GlobalPosition.Y, BodyHeight, _player.Velocity.Y - Velocity.Y))
        {
            BeStomped();
        }
        else if (distance <= ContactRadius && (Mood == StaplerBrain.Mood.Hop || _biting > 0f))
        {
            Vector3 away = distance > 0.01f ? new Vector3(offset.X, 0f, offset.Z) / distance : forward;
            if (!_player.KnockBack(away * BumpSpeed + Vector3.Up * BumpLift))
                return;
            _brain.HitFrog(Beat);
            EmitSignal(SignalName.HitPlayer);
        }
    }

    private void BeStomped()
    {
        _player.BounceOff(StompBounce, StompBounceHeld);
        StartDying();
    }

    public void TakeBlast()
    {
        if (!IsDying)
            StartDying();
    }

    private void StartDying()
    {
        Velocity = Vector3.Zero;
        _deathDelay = StompDeathDelay;
        CollisionLayer = 0; // A second shot passes through.
    }

    /// <summary>It is held still while the frog zips in, then takes it like a stomp.</summary>
    public bool TakeTongueHit(Vector3 direction)
    {
        if (IsDying || !IsInstanceValid(_player))
            return false;
        if (StopsTongue)
        {
            EmitSignal(SignalName.Blocked);
            return false;
        }
        Velocity = Vector3.Zero;
        return _caught = true;
    }

    // Returns false once the frog has landed on it or the tongue has lost it.
    private bool WaitForZip()
    {
        if (_player.HasZippedTo(this))
            BeStomped();
        return _caught = !IsDying && _player.IsZippingTo(this);
    }

    private void BlowUp()
    {
        RobotTally.Add(this);
        EmitSignal(SignalName.Destroyed);
        QueueFree();
    }
}
