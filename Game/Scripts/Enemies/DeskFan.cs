using Godot;

/// <summary>
/// Stands still and sweeps its wind from side to side, which shoves the frog but does not hurt him: what he is blown into does.
/// From the front its blades throw the tongue back, so hit it while it looks away or droops. A stomp always works.
/// </summary>
public partial class DeskFan : CharacterBody3D, ITongueTarget, IBlastTarget
{
    [Signal] public delegate void WoundUpEventHandler();
    /// <summary>The blades threw the tongue back.</summary>
    [Signal] public delegate void BlockedEventHandler();
    [Signal] public delegate void DestroyedEventHandler();

    [Export(PropertyHint.Range, "1,30,0.5")] public float SightRange { get; set; } = 11f;
    [ExportGroup("Round")]
    /// <summary>The warning: it turns to him and the blades pick up.</summary>
    [Export(PropertyHint.Range, "0.1,3,0.05")] public float WindUpTime { get; set; } = 0.8f;
    [Export(PropertyHint.Range, "0.5,15,0.1")] public float BlowTime { get; set; } = 4.5f;
    /// <summary>It hangs its head, open from every side.</summary>
    [Export(PropertyHint.Range, "0.3,6,0.1")] public float DroopTime { get; set; } = 1.5f;
    [ExportGroup("Wind")]
    /// <summary>Metres a second he is shoved. He runs at 10, so he can still walk into it.</summary>
    [Export(PropertyHint.Range, "0,12,0.5")] public float WindSpeed { get; set; } = 7f;
    [Export(PropertyHint.Range, "1,30,0.5")] public float WindReach { get; set; } = 11f;
    /// <summary>Degrees to either side of where it looks.</summary>
    [Export(PropertyHint.Range, "5,90,1")] public float WindAngle { get; set; } = 25f;
    /// <summary>How high above and below its middle it blows.</summary>
    [Export(PropertyHint.Range, "0.5,10,0.5")] public float WindHeight { get; set; } = 3f;
    /// <summary>Degrees it turns to either side.</summary>
    [Export(PropertyHint.Range, "0,120,5")] public float SweepAngle { get; set; } = 50f;
    /// <summary>Seconds for a whole sweep, there and back.</summary>
    [Export(PropertyHint.Range, "0.5,15,0.1")] public float SweepTime { get; set; } = 3f;
    [Export(PropertyHint.Range, "0,720,10")] public float TurnRate { get; set; } = 300f;
    [ExportGroup("Hits")]
    [Export(PropertyHint.Range, "0,20,0.5")] public float StompBounce { get; set; } = 6.5f;
    [Export(PropertyHint.Range, "0,20,0.5")] public float StompBounceHeld { get; set; } = 12.5f;

    private const float Gravity = 24f;
    private const float BodyHeight = 1.85f;
    private const float MiddleHeight = 1.2f;
    private const float StompReach = 1f;
    private const float StompDeathDelay = 0.1f;
    private const float PlayerHeight = 1.8f;
    private const uint WorldLayer = 1;

    private readonly DeskFanBrain _brain = new();
    private PlayerController _player;
    private float _middleYaw;
    private float _playerFeet;
    private float _deathDelay = -1f;
    private bool _caught;

    public DeskFanBrain.Mood Mood => _brain.Current;
    public float Progress => _brain.Progress;
    public float Strength => _brain.Strength;
    public bool IsDying => _deathDelay >= 0f;
    public Vector3 TonguePerch => GlobalPosition + Vector3.Up * BodyHeight;
    public Vector3 Middle => GlobalPosition + Vector3.Up * MiddleHeight;

    /// <summary>The frog is where the blades cover it.</summary>
    public bool CoversFrom(Vector3 position) =>
        _brain.CoversFront && DeskFanBrain.InFront(position - GlobalPosition, -GlobalBasis.Z, WindAngle);

    private DeskFanBrain.Settings Round => new(SightRange, WindUpTime, BlowTime, DroopTime);

    public override void _PhysicsProcess(double delta)
    {
        float step = (float)delta;
        if (!IsOnFloor() || Velocity.Y > 0f)
        {
            Velocity += Vector3.Down * Gravity * step;
            MoveAndSlide();
        }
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
        bool canSee = CanReachPlayer();
        if (_brain.Step(offset.Length(), canSee, step, Round))
        {
            if (Mood == DeskFanBrain.Mood.WindUp)
                EmitSignal(SignalName.WoundUp);
            else if (Mood == DeskFanBrain.Mood.Blow)
                _middleYaw = Rotation.Y;
        }
        if (Mood == DeskFanBrain.Mood.WindUp)
            Face(offset, TurnRate * step);
        else if (Mood == DeskFanBrain.Mood.Blow)
            Rotation = new Vector3(0f, _middleYaw + Mathf.DegToRad(DeskFanBrain.Sweep(Progress * BlowTime, SweepTime, SweepAngle)), 0f);
        if (canSee)
            BlowAtPlayer();
        TouchPlayer(offset);
        _playerFeet = _player.GlobalPosition.Y;
    }

    private void BlowAtPlayer()
    {
        Vector3 offset = _player.GlobalPosition + Vector3.Up * 0.75f - Middle;
        if (Strength <= 0f || Mathf.Abs(offset.Y) > WindHeight || !DeskFanBrain.InFront(offset, -GlobalBasis.Z, WindAngle))
            return;
        float distance = new Vector2(offset.X, offset.Z).Length();
        _player.Blow(-GlobalBasis.Z * WindSpeed * Strength * DeskFanBrain.Falloff(distance, WindReach));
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

    /// <summary>Nothing solid in between, for its eye and for its wind.</summary>
    private bool CanReachPlayer()
    {
        using var query = PhysicsRayQueryParameters3D.Create(Middle, _player.GlobalPosition + Vector3.Up * 0.9f, WorldLayer, [_player.GetRid()]);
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

    // Walking into it does nothing. Only coming down on it counts.
    private void TouchPlayer(Vector3 offset)
    {
        if (offset.Y <= BodyHeight && offset.Y >= -PlayerHeight && new Vector2(offset.X, offset.Z).Length() <= StompReach
            && ClockerBrain.IsStomp(_playerFeet, GlobalPosition.Y, BodyHeight, _player.Velocity.Y))
            BeStomped();
    }

    private void BeStomped()
    {
        _player.BounceOff(StompBounce, StompBounceHeld);
        StartDying();
    }

    /// <summary>From the side, or while it droops, it is held still while the frog zips in, then takes it like a stomp.</summary>
    public bool TakeTongueHit(Vector3 direction)
    {
        if (IsDying || !IsInstanceValid(_player))
            return false;
        if (CoversFrom(_player.GlobalPosition))
        {
            EmitSignal(SignalName.Blocked);
            return false;
        }
        return _caught = true;
    }

    // Returns false once the frog has landed on it or the tongue has lost it.
    private bool WaitForZip()
    {
        if (_player.HasZippedTo(this))
            BeStomped();
        return _caught = !IsDying && _player.IsZippingTo(this);
    }

    public void TakeBlast()
    {
        if (!IsDying)
            StartDying();
    }

    private void StartDying()
    {
        _deathDelay = StompDeathDelay;
        CollisionLayer = 0; // A second shot passes through.
    }

    private void BlowUp()
    {
        RobotTally.Add(this);
        EmitSignal(SignalName.Destroyed);
        QueueFree();
    }
}
