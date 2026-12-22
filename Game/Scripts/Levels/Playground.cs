using Godot;

/// <summary>Scene-local checkpoints and the same fall/R reset as the original course.</summary>
public partial class Playground : Node3D
{
    /// <summary>Below this height he goes back to the checkpoint. Water levels set it just under the surface.</summary>
    [Export] public float FallHeight { get; set; } = -6f;

    /// <summary>Seconds the camera stays on the splash before he is back at the checkpoint. 0 is a plain fall with no splash.</summary>
    [Export(PropertyHint.Range, "0,2,0.05")] public float SplashTime { get; set; }

    private double _splashRemaining;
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
        if (_splashRemaining > 0)
        {
            _splashRemaining -= delta;
            if (_splashRemaining <= 0)
                ResetPlayer();
        }
        else if (_player.GlobalPosition.Y < FallHeight)
        {
            if (SplashTime > 0f)
                FallInWater();
            else
                ResetPlayer();
        }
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

    private void FallInWater()
    {
        AddChild(new Splash { Position = _player.GlobalPosition with { Y = FallHeight + 0.4f } });
        _player.ResetTongueGrapple();
        _player.Velocity = Vector3.Zero;
        _player.Visible = false;
        _player.SetPhysicsProcess(false);
        _splashRemaining = SplashTime;
    }

    private void ResetPlayer()
    {
        _splashRemaining = 0;
        _player.Visible = true;
        _player.SetPhysicsProcess(true);
        _player.ResetTongueGrapple();
        _player.GlobalPosition = _spawnPosition;
        _player.Velocity = Vector3.Zero;
    }
}
