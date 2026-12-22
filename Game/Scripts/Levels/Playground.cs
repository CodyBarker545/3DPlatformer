using Godot;

/// <summary>Scene-local checkpoints and the same fall/R reset as the original course.</summary>
public partial class Playground : Node3D
{
    /// <summary>Below this height he goes back to the checkpoint. Water levels set it just under the surface.</summary>
    [Export] public float FallHeight { get; set; } = -6f;

    private PlayerController _player;
    private Vector3 _spawnPosition;
    private Label _status;
    private Label _rewards;
    public int CollectedMarkers { get; private set; }
    public int TotalMarkers { get; private set; }
    public string ActiveCheckpoint { get; private set; } = "Hub";

    public override void _Ready()
    {
        _player = GetNode<PlayerController>("Player");
        _spawnPosition = _player.GlobalPosition + Vector3.Up * 0.05f;
        _status = GetNode<Label>("HUD/Status");
        _rewards = GetNodeOrNull<Label>("HUD/Rewards");
        foreach (Node marker in GetTree().GetNodesInGroup("playground_rewards"))
            if (IsAncestorOf(marker)) TotalMarkers++;
        UpdateRewards();

        // Only this playground opts into obstruction handling. Orbit controls stay unchanged.
        var arm = _player.GetNode<SpringArm3D>("CameraPivot/SpringArm3D");
        arm.CollisionMask = 1;
        arm.Shape = new SphereShape3D { Radius = 0.25f };
        arm.AddExcludedObject(_player.GetRid());

        foreach (Node node in GetTree().GetNodesInGroup("playground_checkpoints"))
        {
            if (node is not Area3D area || !IsAncestorOf(area))
                continue;
            area.BodyEntered += body =>
            {
                if (body != _player)
                    return;
                _spawnPosition = area.GetNode<Marker3D>("Spawn").GlobalPosition;
                ActiveCheckpoint = area.Name.ToString();
                _status.Text = $"Checkpoint: {ActiveCheckpoint}   |   R / falls return here";
            };
        }
    }

    public override void _PhysicsProcess(double delta)
    {
        if (_player.GlobalPosition.Y < FallHeight)
            ResetPlayer();
    }

    public override void _UnhandledInput(InputEvent @event)
    {
        if (@event is InputEventKey key && key.Pressed && !key.Echo
            && key.PhysicalKeycode == Key.R)
            ResetPlayer();
    }

    public void RecordMarker(ExplorationMarker marker)
    {
        if (!IsAncestorOf(marker)) return;
        CollectedMarkers++;
        UpdateRewards();
    }

    private void UpdateRewards()
    {
        if (_rewards != null) _rewards.Text = $"Dream motes: {CollectedMarkers} / {TotalMarkers}";
    }

    private void ResetPlayer()
    {
        _player.ResetTongueGrapple();
        _player.GlobalPosition = _spawnPosition;
        _player.Velocity = Vector3.Zero;
    }
}
