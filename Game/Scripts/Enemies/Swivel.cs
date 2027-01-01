using Godot;

/// <summary>
/// An office chair that spins at the frog and bounces off walls until it is dizzy. Then its seat is open:
/// landing on it, by foot or by tongue, flings him high and destroys it.
/// </summary>
public partial class Swivel : CharacterBody3D, ITongueTarget, IBlastTarget
{
    [Signal] public delegate void WoundUpEventHandler();
    /// <summary>It rolled into a wall, or turned back at an edge.</summary>
    [Signal] public delegate void BonkedEventHandler();
    /// <summary>A hit that its whirling back threw off.</summary>
    [Signal] public delegate void BlockedEventHandler();
    [Signal] public delegate void HitPlayerEventHandler();
    [Signal] public delegate void DestroyedEventHandler();

    /// <summary>Longer than the tongue, so it is spinning before he can reach it.</summary>
    [Export(PropertyHint.Range, "1,30,0.5")] public float SightRange { get; set; } = 10f;
    [ExportGroup("Round")]
    /// <summary>The warning: it turns backward and sinks on its post.</summary>
    [Export(PropertyHint.Range, "0.1,3,0.05")] public float WindUpTime { get; set; } = 0.7f;
    [Export(PropertyHint.Range, "0.5,10,0.1")] public float SpinTime { get; set; } = 3f;
    /// <summary>His chance.</summary>
    [Export(PropertyHint.Range, "0.3,6,0.1")] public float DizzyTime { get; set; } = 2f;
    [ExportGroup("Rolling")]
    /// <summary>Metres a second. The frog runs at 10.</summary>
    [Export(PropertyHint.Range, "1,20,0.5")] public float SpinSpeed { get; set; } = 8f;
    /// <summary>Degrees a second it can bend toward him. Low enough to sidestep.</summary>
    [Export(PropertyHint.Range, "0,360,5")] public float SteerRate { get; set; } = 70f;
    [ExportGroup("Hits")]
    [Export(PropertyHint.Range, "0,20,0.5")] public float BumpSpeed { get; set; } = 9f;
    [Export(PropertyHint.Range, "0,20,0.5")] public float BumpLift { get; set; } = 5f;
    /// <summary>How fast the seat throws him up, jump or no jump. 16 is about 5 m; a held stomp on a Clocker is 12.5, about 3 m.</summary>
    [Export(PropertyHint.Range, "5,30,0.5")] public float FlingSpeed { get; set; } = 16f;
    /// <summary>The bounce off the top while it spins, which does it no harm.</summary>
    [Export(PropertyHint.Range, "0,20,0.5")] public float SpinBounce { get; set; } = 7f;

    private const float Gravity = 24f;
    private const float SeatHeight = 0.95f;
    private const float ContactRadius = 1f;
    private const float StompReach = 1.1f;
    private const float StompDeathDelay = 0.12f;
    private const float PlayerHeight = 1.8f;
    private const uint WorldLayer = 1;

    private readonly SwivelBrain _brain = new();
    private PlayerController _player;
    private Vector3 _heading = Vector3.Forward;
    private float _playerFeet;
    private float _deathDelay = -1f;
    private bool _caught;

    public SwivelBrain.Mood Mood => _brain.Current;
    public float Progress => _brain.Progress;
    public float Pace => _brain.Pace;
    public bool CanBeHurt => _brain.CanBeHurt;
    public bool IsDying => _deathDelay >= 0f;
    public Vector3 TonguePerch => GlobalPosition + Vector3.Up * SeatHeight;

    private SwivelBrain.Settings Round => new(SightRange, WindUpTime, SpinTime, DizzyTime);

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
        if (_brain.Step(offset.Length(), CanSeePlayer(), step, Round) && Mood == SwivelBrain.Mood.WindUp)
            EmitSignal(SignalName.WoundUp);
        Roll(new Vector3(offset.X, 0f, offset.Z), step);
        TouchPlayer();
        _playerFeet = _player.GlobalPosition.Y;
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

    private void Roll(Vector3 toPlayer, float step)
    {
        bool aimable = toPlayer.LengthSquared() > 0.01f;
        if (Mood == SwivelBrain.Mood.WindUp && aimable)
            _heading = toPlayer.Normalized();
        else if (Mood == SwivelBrain.Mood.Spin && aimable)
        {
            float limit = Mathf.DegToRad(SteerRate) * step;
            float turn = _heading.SignedAngleTo(toPlayer, Vector3.Up);
            _heading = _heading.Rotated(Vector3.Up, Mathf.Clamp(turn, -limit, limit));
        }

        bool spinning = Mood == SwivelBrain.Mood.Spin;
        if (spinning && IsOnFloor() && !FloorAhead(_heading))
        {
            _heading = -_heading;
            EmitSignal(SignalName.Bonked);
            // In a corner there may be no floor either way.
            spinning = FloorAhead(_heading);
        }
        Vector3 roll = spinning ? _heading * SpinSpeed * Pace : Vector3.Zero;
        float fall = IsOnFloor() && Velocity.Y <= 0f ? 0f : Velocity.Y - Gravity * step;
        Velocity = new Vector3(roll.X, fall, roll.Z);
        MoveAndSlide();
        if (!spinning || !IsOnWall())
            return;
        Vector3 rebound = SwivelBrain.Rebound(_heading, GetWallNormal());
        if (rebound != _heading)
            EmitSignal(SignalName.Bonked);
        _heading = rebound;
    }

    private bool FloorAhead(Vector3 direction)
    {
        Vector3 from = GlobalPosition + direction * 0.8f + Vector3.Up * 0.5f;
        using var query = PhysicsRayQueryParameters3D.Create(from, from + Vector3.Down * 1.2f, WorldLayer, [_player.GetRid()]);
        return GetWorld3D().DirectSpaceState.IntersectRay(query).Count > 0;
    }

    private void TouchPlayer()
    {
        Vector3 offset = _player.GlobalPosition - GlobalPosition;
        float distance = new Vector2(offset.X, offset.Z).Length();
        if (offset.Y > SeatHeight || offset.Y < -PlayerHeight || distance > StompReach)
            return;

        if (ClockerBrain.IsStomp(_playerFeet, GlobalPosition.Y, SeatHeight, _player.Velocity.Y))
        {
            if (CanBeHurt)
            {
                Fling();
                return;
            }
            _player.BounceUp(SpinBounce);
            EmitSignal(SignalName.Blocked);
        }
        else if (distance <= ContactRadius && Mood == SwivelBrain.Mood.Spin)
        {
            Vector3 away = distance > 0.01f ? new Vector3(offset.X, 0f, offset.Z) / distance : _heading;
            if (!_player.KnockBack(away * BumpSpeed + Vector3.Up * BumpLift))
                return;
            _brain.HitFrog(Round);
            EmitSignal(SignalName.HitPlayer);
        }
    }

    private void Fling()
    {
        _player.BounceUp(FlingSpeed);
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

    /// <summary>Dizzy, it is held still while the frog zips to the seat.</summary>
    public bool TakeTongueHit(Vector3 direction)
    {
        if (IsDying || !IsInstanceValid(_player))
            return false;
        if (!CanBeHurt)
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
            Fling();
        return _caught = !IsDying && _player.IsZippingTo(this);
    }

    private void BlowUp()
    {
        RobotTally.Add(this);
        EmitSignal(SignalName.Destroyed);
        QueueFree();
    }
}
