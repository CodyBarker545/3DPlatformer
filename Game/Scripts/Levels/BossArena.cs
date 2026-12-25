using Godot;

/// <summary>
/// Rules of a boss arena. A fall costs a third and puts him back at the edge. Losing puts him back on the pier, so the fight starts
/// again when he walks in. The boss resets himself; Playground would swap in a fresh copy of him in the middle of that.
/// </summary>
public partial class BossArena : Node3D
{
    /// <summary>Just under the water.</summary>
    [Export] public float FallHeight { get; set; } = -2.2f;
    /// <summary>Seconds the camera stays on the splash.</summary>
    [Export(PropertyHint.Range, "0,2,0.05")] public float SplashTime { get; set; } = 0.7f;
    /// <summary>Where a fall returns him.</summary>
    [Export] public NodePath Edge { get; set; }

    private PlayerController _player;
    private Vector3 _pier;
    private double _splashRemaining;

    public override void _Ready()
    {
        _player = GetNode<PlayerController>("Player");
        _pier = _player.GlobalPosition;
        _player.Defeated += StartOver;

        var arm = _player.GetNode<SpringArm3D>("CameraPivot/SpringArm3D");
        arm.CollisionMask = 1;
        arm.Shape = new SphereShape3D { Radius = 0.25f };
        arm.AddExcludedObject(_player.GetRid());
    }

    public override void _PhysicsProcess(double delta)
    {
        if (_splashRemaining > 0)
        {
            _splashRemaining -= delta;
            if (_splashRemaining <= 0 && !_player.IsDefeated)
            {
                PutAt(GetNode<Node3D>(Edge).GlobalPosition);
                _player.StaySafe();
            }
            else if (_splashRemaining <= 0)
                LoseInWater();
        }
        else if (_player.GlobalPosition.Y < FallHeight)
        {
            _player.TakeFall();
            AddChild(new Splash { Position = _player.GlobalPosition with { Y = FallHeight + 0.4f } });
            _player.ResetTongueGrapple();
            _player.Velocity = Vector3.Zero;
            _player.Visible = false;
            _player.SetPhysicsProcess(false);
            _splashRemaining = Mathf.Max(SplashTime, 0.02f);
        }
    }

    public override void _UnhandledInput(InputEvent @event)
    {
        if (@event is InputEventKey { Pressed: true, Echo: false, PhysicalKeycode: Key.R } && !_player.IsDefeated)
            PutAt(GetNode<Node3D>(Edge).GlobalPosition);
    }

    // He is held still under the water, so his own defeat timer is not running. This tells the boss as well.
    private void LoseInWater() => _player.EmitSignal(PlayerController.SignalName.Defeated);

    private void StartOver()
    {
        _player.Revive();
        PutAt(_pier);
    }

    private void PutAt(Vector3 place)
    {
        _splashRemaining = 0;
        _player.Visible = true;
        _player.SetPhysicsProcess(true);
        _player.ResetTongueGrapple();
        _player.GlobalPosition = place;
        _player.Velocity = Vector3.Zero;
    }
}
