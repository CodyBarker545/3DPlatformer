using Godot;

/// <summary>
/// A door to a challenge room far above the level. In the room there are no checkpoints: a fall goes back to its start.
/// Children: the areas "Door", "Exit" and "WayOut", and the markers "Inside" and "Outside". Each marker looks along its -Z.
/// With a marker "Outlet", he comes out there when he leaves by "Exit", at the end of the room.
/// </summary>
public partial class SecretDoor : Node3D
{
    /// <summary>Below this height, in the level's own, a fall in the room counts.</summary>
    [Export] public float RoomFall = 500f;

    /// <summary>A drop of this many metres since he last stood on something counts as a fall too. 0 turns it off.</summary>
    [Export(PropertyHint.Range, "0,60,1")] public float RoomDrop;

    /// <summary>What is only drawn while he is in there.</summary>
    [Export] public Node3D Room;

    /// <summary>What the checkpoint is called in there, and after he comes out.</summary>
    [Export] public string RoomName = "Secret room";
    [Export] public string OutsideName = "Arch";

    public bool IsInside { get; private set; }

    private Playground _level;
    private PlayerController _player;
    private float _stoodAt;

    public override void _Ready()
    {
        Node parent = GetParent();
        while (parent is not Playground)
            parent = parent.GetParent();
        _level = (Playground)parent;
        _player = _level.GetNode<PlayerController>("Player");
        Room.Visible = false;
        Watch("Door", "Inside");
        Watch("Exit", HasNode("Outlet") ? "Outlet" : "Outside");
        Watch("WayOut", "Outside");
    }

    public override void _PhysicsProcess(double delta)
    {
        if (!IsInside)
            return;
        float high = _player.GlobalPosition.Y;
        if (_player.IsOnFloor())
            _stoodAt = high;
        if (high > RoomFall && (RoomDrop <= 0 || high > _stoodAt - RoomDrop))
            return;
        _stoodAt = GetNode<Node3D>("Inside").GlobalPosition.Y;
        _player.TakeFall();
        _level.ReturnToCheckpoint();
    }

    private void Watch(string area, string to) => GetNode<Area3D>(area).BodyEntered += body =>
    {
        if (body == _player && IsInside != (to == "Inside"))
            Callable.From(() => Go(GetNode<Node3D>(to))).CallDeferred();
    };

    private void Go(Node3D to)
    {
        IsInside = Room.Visible = to.Name == "Inside";
        _stoodAt = to.GlobalPosition.Y;
        _level.ReturnTo(to.GlobalPosition, -to.GlobalBasis.Z, IsInside ? RoomName : OutsideName);
        _level.ReturnToCheckpoint();
    }
}
