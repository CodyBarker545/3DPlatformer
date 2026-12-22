using Godot;

/// <summary>Step on it to go back to a marker, such as the start of the level.</summary>
public partial class ReturnPad : Area3D
{
    [Export] public NodePath Destination;

    public override void _Ready() => BodyEntered += body =>
    {
        if (body is PlayerController player)
            Callable.From(() => Send(player)).CallDeferred();
    };

    private void Send(PlayerController player)
    {
        player.ResetTongueGrapple();
        player.GlobalPosition = GetNode<Node3D>(Destination).GlobalPosition;
        player.Velocity = Vector3.Zero;
    }
}
