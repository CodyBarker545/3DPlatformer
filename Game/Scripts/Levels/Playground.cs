using System.Collections.Generic;
using Godot;

/// <summary>Scene-local checkpoints and the same fall/R reset as the original course.</summary>
public partial class Playground : Node3D
{
    /// <summary>Below this height he goes back to the checkpoint. Water levels set it just under the surface.</summary>
    [Export] public float FallHeight { get; set; } = -6f;

    /// <summary>Seconds the camera stays on the splash before he is back at the checkpoint. 0 is a plain fall with no splash.</summary>
    [Export(PropertyHint.Range, "0,2,0.05")] public float SplashTime { get; set; }

    private RobotReset _robots;
    private double _splashRemaining;
    private PlayerController _player;
    private Vector3 _spawnPosition;
    private ThirdPersonCamera _view;
    private Vector3 _wayOn;
    private readonly List<Area3D> _checkpoints = [];
    private Label _status;
    private Label _rewards;
    private int _lanterns;
    private int _lit;
    public int CollectedMarkers { get; private set; }
    public int TotalMarkers { get; private set; }
    public string ActiveCheckpoint { get; private set; } = "Hub";

    public override void _EnterTree() => _robots = new RobotReset(this);

    public override void _ExitTree() => _robots.Free();

    public override void _Ready()
    {
        _player = GetNode<PlayerController>("Player");
        _player.Defeated += ReturnToCheckpoint;
        _spawnPosition = _player.GlobalPosition + Vector3.Up * 0.05f;
        _status = GetNode<Label>("HUD/Status");
        _rewards = GetNodeOrNull<Label>("HUD/Rewards");
        foreach (Node marker in GetTree().GetNodesInGroup("playground_rewards"))
            if (IsAncestorOf(marker))
            {
                if (marker is LanternReward) _lanterns++;
                else TotalMarkers++;
            }
        UpdateRewards();

        // Only this playground opts into obstruction handling. Orbit controls stay unchanged.
        var arm = _player.GetNode<ThirdPersonCamera>("CameraPivot/SpringArm3D");
        _view = arm;
        _wayOn = -arm.GlobalBasis.Z; // Until he reaches a checkpoint, the way the level starts.
        arm.CollisionMask = 1;
        arm.Shape = new SphereShape3D { Radius = 0.25f };
        arm.AddExcludedObject(_player.GetRid());

        foreach (Node node in GetTree().GetNodesInGroup("playground_checkpoints"))
        {
            if (node is not Area3D area || !IsAncestorOf(area))
                continue;
            _checkpoints.Add(area);
            area.BodyEntered += body =>
            {
                if (body != _player)
                    return;
                _spawnPosition = area.GetNode<Marker3D>("Spawn").GlobalPosition;
                _wayOn = WayOn(area);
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
                ReturnToCheckpoint();
        }
        else if (_player.GlobalPosition.Y < FallHeight)
        {
            _player.TakeFall();
            if (SplashTime > 0f)
                FallInWater();
            else
                ReturnToCheckpoint();
        }
    }

    public override void _UnhandledInput(InputEvent @event)
    {
        if (@event is InputEventKey key && key.Pressed && !key.Echo
            && key.PhysicalKeycode == Key.R)
            ReturnToCheckpoint();
    }

    /// <summary>Falls and R come back here until he touches a checkpoint.</summary>
    public void ReturnTo(Vector3 place, Vector3 way, string name)
    {
        _spawnPosition = place;
        _wayOn = way;
        ActiveCheckpoint = name;
        _status.Text = $"Checkpoint: {ActiveCheckpoint}   |   R / falls return here";
    }

    public void RecordMarker(ExplorationMarker marker)
    {
        if (!IsAncestorOf(marker) || !marker.IsInGroup("playground_rewards")) return;
        if (marker is LanternReward) _lit++;
        else CollectedMarkers++;
        UpdateRewards();
    }

    private void UpdateRewards()
    {
        if (_rewards == null) return;
        _rewards.Text = $"Coins: {CollectedMarkers} / {TotalMarkers}";
        if (_lanterns > 1) _rewards.Text += $"   |   Squeezeboxes: {_lit} / {_lanterns}";
        else if (_lanterns > 0) _rewards.Text += _lit < _lanterns ? "   |   Squeezebox: asleep" : "   |   Squeezebox: awake!";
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

    // Toward the checkpoint's own marker named WayOn, if it has one. Else toward the next checkpoint, and at the last one straight on.
    private Vector3 WayOn(Area3D checkpoint)
    {
        if (checkpoint.GetNodeOrNull<Node3D>("WayOn") is { } marker)
            return marker.GlobalPosition - checkpoint.GlobalPosition;
        int index = _checkpoints.IndexOf(checkpoint);
        if (index + 1 < _checkpoints.Count)
            return _checkpoints[index + 1].GlobalPosition - checkpoint.GlobalPosition;
        return index > 0 ? checkpoint.GlobalPosition - _checkpoints[index - 1].GlobalPosition : _wayOn;
    }

    /// <summary>Back to the last checkpoint, with full health if he was defeated.</summary>
    public void ReturnToCheckpoint()
    {
        _splashRemaining = 0;
        if (_player.IsDefeated)
        {
            _player.Revive();
            _robots.PutBack();
        }
        _player.Visible = true;
        _player.SetPhysicsProcess(true);
        _player.ResetTongueGrapple();
        _player.GlobalPosition = _spawnPosition;
        _view.LookAlong(_wayOn);
        _player.Velocity = Vector3.Zero;
    }
}
