using Godot;

/// <summary>
/// Lets destroyed robots leave a healing jar now and then. Off unless something turns it on, and a level without this node has none.
/// The jar goes to floor he can reach: under the robot, beside it, or else the last solid ground he stood on.
/// </summary>
public partial class HealDrops : Node3D
{
    [Export] public PackedScene Drop { get; set; }
    [Export] public bool Enabled { get; set; }
    [Export(PropertyHint.Range, "0,1,0.05")] public float Chance { get; set; } = 0.25f;
    /// <summary>This many robots in a row never go by without one. 0 leaves it to luck.</summary>
    [Export(PropertyHint.Range, "0,20,1")] public int SureAfter { get; set; } = 4;
    /// <summary>Floor farther below the robot than this counts as a pit.</summary>
    [Export(PropertyHint.Range, "1,30,0.5")] public float DeepestFloor { get; set; } = 6f;

    private const float RobotMiddle = 0.8f;
    private const float FrogRadius = 0.45f, FrogHeight = 1.8f;
    private const float Apart = 1.1f;
    private const int GroundCheckTicks = 6;

    private readonly DropLuck _luck = new();
    private Node _level;
    private PlayerController _player;
    private LevelFloor _floor;
    private Vector3? _safeGround;
    private int _ticks;

    public override void _EnterTree() => RobotTally.RobotDestroyed += OnRobotDestroyed;

    public override void _ExitTree() => RobotTally.RobotDestroyed -= OnRobotDestroyed;

    /// <summary>Call when the level is ready.</summary>
    public void Setup(Node level, PlayerController player)
    {
        _level = level;
        _player = player;
        _floor = new LevelFloor(level, player);
    }

    public override void _PhysicsProcess(double delta)
    {
        if (!Enabled || _ticks++ % GroundCheckTicks != 0 || !IsInstanceValid(_player) || !_player.IsOnFloor())
            return;
        Vector3 feet = _player.GlobalPosition;
        if (_floor.Under(feet + Vector3.Up * 0.5f, 1f, still: true) is { } ground && _floor.HasRoom(ground, FrogRadius, FrogHeight))
            _safeGround = ground;
    }

    /// <summary>Takes away every jar lying about.</summary>
    public void Clear()
    {
        foreach (Node jar in GetChildren())
            jar.QueueFree();
    }

    private void OnRobotDestroyed(Node3D robot)
    {
        if (!Enabled || !IsInstanceValid(_player) || !_level.IsAncestorOf(robot))
            return;
        if (!_luck.Next(GD.Randf(), Chance, SureAfter))
            return;
        Vector3 from = robot.GlobalPosition + Vector3.Up * RobotMiddle;
        if ((Nearby(from) ?? _safeGround) is not { } landing)
            return;
        var jar = Drop.Instantiate<HealPickup>();
        AddChild(jar);
        jar.DropFrom(robot.GlobalPosition, landing);
    }

    private Vector3? Nearby(Vector3 from)
    {
        foreach (Vector3 offset in HexSpread.Offsets(2, Apart))
        {
            Vector3 over = from + offset;
            if ((offset == Vector3.Zero || _floor.IsClear(from, over)) && _floor.Under(over, DeepestFloor + RobotMiddle, still: true) is { } ground
                && _floor.HasRoom(ground, FrogRadius, FrogHeight) && !IsTaken(ground))
                return ground;
        }
        return null;
    }

    private bool IsTaken(Vector3 ground)
    {
        foreach (Node child in GetChildren())
            if (child is HealPickup jar && !jar.IsQueuedForDeletion() && jar.Landing.DistanceTo(ground) < Apart * 0.7f)
                return true;
        return false;
    }
}
