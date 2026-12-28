using Godot;

/// <summary>
/// A door to a challenge room far above the level. In the room there are no checkpoints: a fall goes back to its start.
/// Children: the areas "Door", "Exit" and "WayOut", and the markers "Inside" and "Outside". Each marker looks along its -Z.
/// </summary>
public partial class SecretDoor : Node3D
{
    /// <summary>Below this height, in the level's own, a fall in the room counts.</summary>
    [Export] public float RoomFall = 500f;

    /// <summary>What is only drawn while he is in there.</summary>
    [Export] public Node3D Room;

    public bool IsInside { get; private set; }

    private Playground _level;
    private PlayerController _player;

    public override void _Ready()
    {
        Node parent = GetParent();
        while (parent is not Playground)
            parent = parent.GetParent();
        _level = (Playground)parent;
        _player = _level.GetNode<PlayerController>("Player");
        Room.Visible = false;
        Watch("Door", true);
        Watch("Exit", false);
        Watch("WayOut", false);
    }

    public override void _PhysicsProcess(double delta)
    {
        if (!IsInside || _player.GlobalPosition.Y > RoomFall)
            return;
        _player.TakeFall();
        _level.ReturnToCheckpoint();
    }

    private void Watch(string name, bool goesIn) => GetNode<Area3D>(name).BodyEntered += body =>
    {
        if (body == _player && IsInside != goesIn)
            Callable.From(() => Go(goesIn)).CallDeferred();
    };

    private void Go(bool inside)
    {
        IsInside = Room.Visible = inside;
        var to = GetNode<Node3D>(inside ? "Inside" : "Outside");
        _level.ReturnTo(to.GlobalPosition, -to.GlobalBasis.Z, inside ? "Secret room" : "Arch");
        _level.ReturnToCheckpoint();
    }
}
