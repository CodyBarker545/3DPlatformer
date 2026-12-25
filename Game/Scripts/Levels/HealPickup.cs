using Godot;

/// <summary>
/// A jar of jam that gives back one part of his health. Left alone when he is full. One placed in a level comes back after
/// a while. One dropped by a robot flies to him when he is hurt and close, and blinks before it goes. The origin is on the floor.
/// </summary>
public partial class HealPickup : Node3D
{
    [Signal] public delegate void TakenEventHandler();

    /// <summary>Every healing jar is in this group, dropped ones too.</summary>
    public static readonly StringName Group = "heal_pickups";

    [Export(PropertyHint.Range, "1,8,1")] public int Heals { get; set; } = 1;
    /// <summary>Seconds until it is back after he takes it. 0 means it is there once.</summary>
    [Export(PropertyHint.Range, "0,120,1")] public float ReturnTime { get; set; } = 15f;
    /// <summary>Metres from the middle of the jar to the middle line of his body.</summary>
    [Export(PropertyHint.Range, "0.3,3,0.05")] public float Reach { get; set; } = 1f;
    [ExportGroup("Look")]
    [Export(PropertyHint.Range, "0,0.5,0.01")] public float BobHeight { get; set; } = 0.1f;
    [Export(PropertyHint.Range, "0.5,10,0.1")] public float BobPeriod { get; set; } = 2.6f;
    [Export(PropertyHint.Range, "0.05,1,0.01")] public float PopTime { get; set; } = 0.22f;
    [ExportGroup("Dropped By A Robot")]
    /// <summary>Seconds a dropped one stays, blinking included.</summary>
    [Export(PropertyHint.Range, "1,60,0.5")] public float LifeTime { get; set; } = 10f;
    /// <summary>The warning: it blinks for this long before it goes.</summary>
    [Export(PropertyHint.Range, "0,10,0.5")] public float BlinkTime { get; set; } = 3f;
    /// <summary>It flies to him from this far, when he is hurt and nothing is in between.</summary>
    [Export(PropertyHint.Range, "0,10,0.5")] public float PullRadius { get; set; } = 3f;
    /// <summary>He runs at 10.</summary>
    [Export(PropertyHint.Range, "1,40,1")] public float PullSpeed { get; set; } = 18f;
    /// <summary>The hop out of the robot. It can't be taken until it is over, so he sees where it came from.</summary>
    [Export(PropertyHint.Range, "0.05,2,0.05")] public float HopTime { get; set; } = 0.4f;

    private const float Middle = 0.9f; // The jar over the floor, and his chest over his feet.
    private const float BlinksPerSecond = 2.5f; // Under three, which is the limit for flashing.
    private const float FadeTime = 0.3f;
    private const float LoseTime = 1f;
    private const uint WorldLayer = 1;

    private enum Phase { Ready, Hopping, Flying, Away, Fading }

    private Phase _phase = Phase.Ready;
    private PlayerController _player;
    private Node3D _jar;
    private CpuParticles3D _pop;
    private Vector3 _from, _landing;
    private float _phaseTime, _age, _clock;
    private bool _on = true;

    public bool IsDrop { get; private set; }
    /// <summary>There for him to take right now.</summary>
    public bool IsReady => _on && _phase is Phase.Ready or Phase.Flying;
    /// <summary>About to go.</summary>
    public bool IsBlinking => IsDrop && _phase == Phase.Ready && _age > LifeTime - BlinkTime;
    /// <summary>Where a dropped one comes to rest.</summary>
    public Vector3 Landing => _landing;

    /// <summary>Off hides it and nobody can take it, for comparing the ways to heal.</summary>
    public bool On
    {
        get => _on;
        set => Visible = _on = value;
    }

    public override void _EnterTree() => AddToGroup(Group);

    public override void _Ready()
    {
        _jar = GetNode<Node3D>("Jar");
        _pop = GetNode<CpuParticles3D>("Pop");
        _clock = GD.Hash(GetPath().ToString()) % 1000 * 0.001f * BobPeriod;
        Pose();
    }

    /// <summary>Makes this a dropped one: it hops from a robot to a place on the floor. Call once it is in the level.</summary>
    public void DropFrom(Vector3 from, Vector3 landing)
    {
        IsDrop = true;
        _landing = landing;
        Hop(from);
    }

    private void Hop(Vector3 from)
    {
        GlobalPosition = _from = from;
        Enter(Phase.Hopping);
    }

    private void Enter(Phase phase)
    {
        _phase = phase;
        _phaseTime = 0f;
    }

    public override void _Process(double delta)
    {
        _clock += (float)delta;
        Pose();
    }

    private void Pose()
    {
        float size = _phase switch
        {
            // Swells, then it is gone.
            Phase.Away when _phaseTime < PopTime => PopSize(_phaseTime / PopTime),
            Phase.Away => 0f,
            Phase.Fading => 1f - _phaseTime / FadeTime,
            Phase.Hopping => Mathf.Lerp(0.4f, 1f, _phaseTime / HopTime),
            // Springs back when it returns.
            _ => _age < PopTime && !IsDrop ? _age / PopTime : 1f,
        };
        bool blinkedOff = IsBlinking && Mathf.PosMod(_age * BlinksPerSecond, 1f) > 0.6f;
        _jar.Visible = size > 0.02f && !blinkedOff;
        if (!_jar.Visible)
            return;
        _jar.Scale = Vector3.One * size;
        _jar.Position = Vector3.Up * (Middle + Mathf.Sin(_clock * Mathf.Tau / BobPeriod) * BobHeight);
        _jar.Rotation = new Vector3(0f, _clock * 0.9f, 0.12f);
    }

    private static float PopSize(float part) => part < 0.4f ? 1f + part : 1.4f * (1f - part) / 0.6f;

    public override void _PhysicsProcess(double delta)
    {
        float step = (float)delta;
        _phaseTime += step;
        _age += step;
        switch (_phase)
        {
            case Phase.Hopping:
                float part = Mathf.Min(1f, _phaseTime / HopTime);
                GlobalPosition = _from.Lerp(_landing, part) + Vector3.Up * (Mathf.Sin(part * Mathf.Pi) * 1.2f);
                if (part >= 1f)
                    Enter(Phase.Ready);
                break;
            case Phase.Ready:
                if (IsDrop && _age >= LifeTime)
                    Enter(Phase.Fading);
                else if (Wanted() && !TryTake() && IsDrop && InPull())
                    Enter(Phase.Flying);
                break;
            case Phase.Flying:
                if (!Wanted() || _phaseTime > LoseTime)
                    Hop(GlobalPosition); // Never left hanging in the air.
                else
                {
                    GlobalPosition = GlobalPosition.MoveToward(_player.GlobalPosition, PullSpeed * step);
                    TryTake();
                }
                break;
            case Phase.Away:
                if (IsDrop ? _phaseTime > 1f : _phaseTime >= ReturnTime && ReturnTime > 0f)
                    ComeBack();
                break;
            case Phase.Fading when _phaseTime >= FadeTime:
                QueueFree();
                break;
        }
    }

    private void ComeBack()
    {
        if (IsDrop)
        {
            QueueFree();
            return;
        }
        _age = 0f;
        Enter(Phase.Ready);
    }

    private bool Wanted()
    {
        if (!_on)
            return false;
        if (!IsInstanceValid(_player))
            _player = GetTree().GetFirstNodeInGroup("player") as PlayerController;
        return _player is { CanHeal: true, Visible: true };
    }

    private bool TryTake()
    {
        Vector3 feet = _player.GlobalPosition, jar = GlobalPosition + Vector3.Up * Middle;
        Vector3 nearest = Geometry3D.GetClosestPointToSegment(jar, feet + Vector3.Up * 0.3f, feet + Vector3.Up * 1.5f);
        if (nearest.DistanceTo(jar) > Reach || !_player.Heal(Heals))
            return false;
        _pop.Restart();
        Enter(Phase.Away);
        EmitSignal(SignalName.Taken);
        return true;
    }

    private bool InPull()
    {
        if (GlobalPosition.DistanceTo(_player.GlobalPosition) > PullRadius)
            return false;
        using var query = PhysicsRayQueryParameters3D.Create(GlobalPosition + Vector3.Up * Middle,
            _player.GlobalPosition + Vector3.Up * Middle, WorldLayer, [_player.GetRid()]);
        return GetWorld3D().DirectSpaceState.IntersectRay(query).Count == 0;
    }
}
