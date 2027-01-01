using Godot;

/// <summary>
/// Stands his ground and slams his stamp so hard that he is flung up flat behind it. Each slam sends out a shock wave to jump.
/// His stamp covers him until it lands. After that one stomp destroys him, and the tongue zips the frog in for one.
/// </summary>
public partial class Stamper : CharacterBody3D, ITongueTarget, IBlastTarget
{
    [Signal] public delegate void SlammedEventHandler();
    /// <summary>A hit that his stamp stopped.</summary>
    [Signal] public delegate void BlockedEventHandler();
    /// <summary>He or his own shock wave hit the frog.</summary>
    [Signal] public delegate void HitPlayerEventHandler();
    [Signal] public delegate void DestroyedEventHandler();

    /// <summary>Longer than the tongue, so the frog has to deal with the wave.</summary>
    [Export(PropertyHint.Range, "1,30,0.5")] public float SightRange { get; set; } = 10f;
    [ExportGroup("Beat")]
    /// <summary>The warning: he heaves the stamp up and leans back.</summary>
    [Export(PropertyHint.Range, "0.1,3,0.05")] public float RaiseTime { get; set; } = 0.8f;
    [Export(PropertyHint.Range, "0.05,1,0.01")] public float SlamTime { get; set; } = 0.18f;
    /// <summary>From the smack until he drops: his legs fly up and he dangles.</summary>
    [Export(PropertyHint.Range, "0.1,3,0.05")] public float HangTime { get; set; } = 1.2f;
    [Export(PropertyHint.Range, "0.05,2,0.05")] public float DropTime { get; set; } = 0.3f;
    [Export(PropertyHint.Range, "0,4,0.05")] public float RestTime { get; set; } = 0.9f;
    /// <summary>How long he shows off after hitting the frog, in place of the rest.</summary>
    [Export(PropertyHint.Range, "0.3,4,0.05")] public float CrowTime { get; set; } = 1.3f;
    /// <summary>Degrees a second while the stamp is going up. He can't turn during the slam.</summary>
    [Export(PropertyHint.Range, "0,720,10")] public float TurnRate { get; set; } = 200f;
    /// <summary>Extra seconds before his first slam each time the frog turns up, to put neighbours out of step.</summary>
    [Export(PropertyHint.Range, "0,5,0.05")] public float StartDelay { get; set; } = 0f;
    [ExportGroup("Shock Wave")]
    [Export] public PackedScene Wave { get; set; }
    /// <summary>Metres a second. The frog runs at 10.</summary>
    [Export(PropertyHint.Range, "1,30,0.5")] public float WaveSpeed { get; set; } = 9f;
    [Export(PropertyHint.Range, "1,30,0.5")] public float WaveReach { get; set; } = 9f;
    /// <summary>The frog's feet must be higher than this as it passes.</summary>
    [Export(PropertyHint.Range, "0.1,2,0.05")] public float WaveHeight { get; set; } = 0.5f;
    [ExportGroup("Hits")]
    [Export(PropertyHint.Range, "0,20,0.5")] public float BumpSpeed { get; set; } = 9f;
    [Export(PropertyHint.Range, "0,20,0.5")] public float BumpLift { get; set; } = 5f;
    [Export(PropertyHint.Range, "0,20,0.5")] public float StompBounce { get; set; } = 6.5f;
    [Export(PropertyHint.Range, "0,20,0.5")] public float StompBounceHeld { get; set; } = 12.5f;
    /// <summary>The bounce off the raised stamp, which does him no harm.</summary>
    [Export(PropertyHint.Range, "0,20,0.5")] public float StampBounce { get; set; } = 7f;

    /// <summary>How far in front of him the stamp lands.</summary>
    public const float StampAhead = 1.4f;
    private const float Gravity = 24f;
    private const float BodyHeight = 1.25f;
    private const float RaisedHeight = 2.1f;
    private const float ContactRadius = 0.9f;
    // Bowed over the planted stamp he is this much longer in front than when he stands.
    private const float BowedReach = 1.25f;
    private const float StandingReach = 0.3f;
    private const float StompReach = 1.05f;
    private const float StompDeathDelay = 0.1f;
    private const float PlayerHeight = 1.8f;
    private const uint WorldLayer = 1;

    private readonly StamperBrain _brain = new();
    private PlayerController _player;
    private CollisionShape3D _stampShape;
    private float _playerFeet;
    private float _deathDelay = -1f;
    private bool _caught;
    private float _wait;

    public StamperBrain.Mood Mood => _brain.Current;
    public float Progress => _brain.Progress;
    public bool CanBeHurt => _brain.CanBeHurt;
    public bool IsCrowing => _brain.IsCrowing;
    public bool IsDying => _deathDelay >= 0f;
    public Vector3 TonguePerch => GlobalPosition + Vector3.Up * BodyHeight;
    public bool WasStomped { get; private set; }
    public Vector3 Center => GlobalPosition + Vector3.Up * 0.8f;

    private StamperBrain.Settings Beat => new(SightRange, RaiseTime, SlamTime, HangTime, DropTime, RestTime, CrowTime);

    /// <summary>How far his body stretches in front of his feet, following StamperView's poses.</summary>
    private float ForwardReach => Mood switch
    {
        StamperBrain.Mood.Raise => Mathf.Lerp(StandingReach, 0f, Progress),
        StamperBrain.Mood.Slam => BowedReach * Progress * Progress,
        StamperBrain.Mood.Hang => BowedReach,
        StamperBrain.Mood.Drop => Mathf.Lerp(BowedReach, StandingReach, Progress * Progress),
        _ => StandingReach,
    };

    public override void _Ready()
    {
        _wait = StartDelay;
        _stampShape = GetNode<CollisionShape3D>("StampShape");
    }

    public override void _PhysicsProcess(double delta)
    {
        float step = (float)delta;
        if (!IsOnFloor() || Velocity.Y > 0f)
            Velocity += Vector3.Down * Gravity * step;
        MoveAndSlide();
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
        if (Mood == StamperBrain.Mood.Bored)
            _wait = offset.Length() <= SightRange ? _wait - step : StartDelay;
        if (_wait <= 0f && _brain.Step(offset.Length(), CanSeePlayer(), step, Beat) && Mood == StamperBrain.Mood.Hang)
            Slam();
        if (Mood == StamperBrain.Mood.Raise || (IsCrowing && Mood == StamperBrain.Mood.Rest))
            Face(offset, TurnRate * step);
        // The tongue can catch him by the stamp while it is planted.
        _stampShape.Disabled = Mood is not (StamperBrain.Mood.Hang or StamperBrain.Mood.Drop);
        TouchPlayer(offset);
        _playerFeet = _player.GlobalPosition.Y;
    }

    private void Slam()
    {
        EmitSignal(SignalName.Slammed);
        if (Wave == null)
            return;
        var wave = Wave.Instantiate<ShockWave>();
        wave.Speed = WaveSpeed;
        wave.Reach = WaveReach;
        wave.Height = WaveHeight;
        wave.PushSpeed = BumpSpeed;
        wave.PushLift = BumpLift;
        wave.HitPlayer += Crow;
        GetParent().AddChild(wave);
        wave.GlobalPosition = GlobalPosition - GlobalBasis.Z * StampAhead;
    }

    private bool FindPlayer()
    {
        if (IsInstanceValid(_player))
            return true;
        _player = GetTree().GetFirstNodeInGroup("player") as PlayerController;
        if (_player == null)
            return false;
        // Contact is judged below, so he never acts as a floor or a wall for the frog.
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

    private void TouchPlayer(Vector3 offset)
    {
        float height = CanBeHurt ? BodyHeight : RaisedHeight;
        // From the nearest point of the line between his feet and the stamp, so all of him counts.
        Vector3 forward = -GlobalBasis.Z;
        offset -= forward * Mathf.Clamp(offset.Dot(forward), 0f, ForwardReach);
        float distance = new Vector2(offset.X, offset.Z).Length();
        if (offset.Y > height || offset.Y < -PlayerHeight || distance > StompReach)
            return;

        if (ClockerBrain.IsStomp(_playerFeet, GlobalPosition.Y, height, _player.Velocity.Y))
        {
            if (!CanBeHurt)
            {
                _player.BounceOff(StampBounce, StompBounceHeld);
                EmitSignal(SignalName.Blocked);
                return;
            }
            BeStomped();
        }
        else if (distance <= ContactRadius && !CanBeHurt)
        {
            Vector3 away = distance > 0.01f ? new Vector3(offset.X, 0f, offset.Z) / distance : -GlobalBasis.Z;
            if (_player.KnockBack(away * BumpSpeed + Vector3.Up * BumpLift))
                Crow();
        }
    }

    private void Crow()
    {
        if (IsDying)
            return;
        _brain.HitFrog(Beat);
        EmitSignal(SignalName.HitPlayer);
    }

    private void BeStomped()
    {
        WasStomped = true;
        _player.BounceOff(StompBounce, StompBounceHeld);
        Velocity = Vector3.Zero;
        StartDying(StompDeathDelay);
    }

    /// <summary>He is held still while the frog zips in, then takes it like a stomp.</summary>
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

    // Returns false once the frog has landed on him or the tongue has lost him.
    private bool WaitForZip()
    {
        if (_player.HasZippedTo(this))
            BeStomped();
        return _caught = !IsDying && _player.IsZippingTo(this);
    }

    public void TakeBlast()
    {
        if (!IsDying)
            StartDying(StompDeathDelay);
    }

    private void StartDying(float delay)
    {
        _deathDelay = delay;
        CollisionLayer = 0; // A second shot passes through.
    }

    private void BlowUp()
    {
        RobotTally.Add(this);
        EmitSignal(SignalName.Destroyed);
        QueueFree();
    }
}
