using Godot;

/// <summary>
/// A security lamp on a propeller. Hovers in place, is startled by the frog, then stares at him.
/// One stomp destroys him, and the tongue zips the frog in for one. Touching him any other way does no harm.
/// </summary>
public partial class Lookout : CharacterBody3D, ITongueTarget, IBlastTarget
{
    [Signal] public delegate void StartledEventHandler();
    [Signal] public delegate void DestroyedEventHandler();

    [ExportGroup("Senses")]
    /// <summary>Farther than the tongue reaches, so the fright is over before the frog can shoot.</summary>
    [Export(PropertyHint.Range, "1,30,0.5")] public float SightRange { get; set; } = 12f;
    [Export(PropertyHint.Range, "1,40,0.5")] public float LoseRange { get; set; } = 16f;
    [Export(PropertyHint.Range, "0,2,0.05")] public float StartleTime { get; set; } = 0.7f;
    /// <summary>How long he keeps staring once something hides the frog.</summary>
    [Export(PropertyHint.Range, "0,10,0.1")] public float ForgetTime { get; set; } = 1.5f;
    [ExportGroup("Hover")]
    [Export(PropertyHint.Range, "0,1,0.01")] public float BobHeight { get; set; } = 0.1f;
    [Export(PropertyHint.Range, "0.2,10,0.1")] public float BobPeriod { get; set; } = 2.2f;
    [ExportGroup("Hits")]
    /// <summary>The same bounce as the Clocker.</summary>
    [Export(PropertyHint.Range, "0,20,0.5")] public float StompBounce { get; set; } = 6.5f;
    [Export(PropertyHint.Range, "0,20,0.5")] public float StompBounceHeld { get; set; } = 12.5f;

    // The origin is the underside of the body.
    private const float BodyHeight = 0.9f;
    private const float StompReach = 1.05f;
    private const float ContactRadius = 0.75f;
    private const float StompDeathDelay = 0.1f;
    private const float PlayerHeight = 1.8f;
    private const uint WorldLayer = 1;

    private readonly LookoutBrain _brain = new();
    private PlayerController _player;
    private Vector3 _home;
    private float _bobTime;
    private float _playerFeet;
    private float _deathDelay = -1f;
    private bool _caught;

    public LookoutBrain.Mood Mood => _brain.Current;
    public bool IsDying => _deathDelay >= 0f;
    public Vector3 TonguePerch => GlobalPosition + Vector3.Up * BodyHeight;
    public bool WasStomped { get; private set; }
    public Vector3 Center => GlobalPosition + Vector3.Up * (BodyHeight * 0.5f);
    /// <summary>The frog's chest, or null before he exists.</summary>
    public Vector3? PlayerChest => IsInstanceValid(_player) ? _player.GlobalPosition + Vector3.Up * 0.9f : null;

    private LookoutBrain.Settings Senses => new(SightRange, LoseRange, StartleTime, ForgetTime);

    public override void _Ready()
    {
        _home = GlobalPosition;
        // Neighbours in a line bob out of step.
        _bobTime = GD.Hash(GetPath().ToString()) % 1000 * 0.001f * BobPeriod;
    }

    public override void _PhysicsProcess(double delta)
    {
        float step = (float)delta;
        if (IsDying)
        {
            _deathDelay -= step;
            MoveAndSlide();
            if (_deathDelay < 0f)
                BlowUp();
            return;
        }

        if (_caught && (WaitForZip() || IsDying))
            return;

        _bobTime += step;
        GlobalPosition = _home + Vector3.Up * (Mathf.Sin(_bobTime * Mathf.Tau / BobPeriod) * BobHeight);
        if (!FindPlayer())
            return;

        if (_brain.Step(Center.DistanceTo(PlayerChest.Value), CanSeePlayer(), step, Senses)
            && Mood == LookoutBrain.Mood.Startled)
            EmitSignal(SignalName.Startled);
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
        // Contact is judged below, so he never acts as a floor or a wall for the frog.
        AddCollisionExceptionWith(_player);
        _playerFeet = _player.GlobalPosition.Y;
        return true;
    }

    private bool CanSeePlayer()
    {
        using var query = PhysicsRayQueryParameters3D.Create(Center, PlayerChest.Value, WorldLayer, [_player.GetRid()]);
        return GetWorld3D().DirectSpaceState.IntersectRay(query).Count == 0;
    }

    private void TouchPlayer()
    {
        Vector3 offset = _player.GlobalPosition - GlobalPosition;
        float distance = new Vector2(offset.X, offset.Z).Length();
        if (offset.Y > BodyHeight || offset.Y < -PlayerHeight || distance > StompReach)
            return;

        if (ClockerBrain.IsStomp(_playerFeet, GlobalPosition.Y, BodyHeight, _player.Velocity.Y))
        {
            BeStomped();
        }
        else if (distance <= ContactRadius)
            _brain.Startle(Senses);
    }

    private void BeStomped()
    {
        WasStomped = true;
        _player.BounceOff(StompBounce, StompBounceHeld);
        StartDying(StompDeathDelay);
    }

    /// <summary>He is held still while the frog zips in, then takes it like a stomp.</summary>
    public bool TakeTongueHit(Vector3 direction)
    {
        if (IsDying || !IsInstanceValid(_player))
            return false;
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
        CollisionLayer = 0; // The next shot passes through to the one behind.
    }

    private void BlowUp()
    {
        RobotTally.Add(this);
        EmitSignal(SignalName.Destroyed);
        QueueFree();
    }
}
