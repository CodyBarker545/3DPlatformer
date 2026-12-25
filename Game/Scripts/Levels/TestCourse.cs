using Godot;

public partial class TestCourse : Node3D
{
    private PlayerController _player;
    private Vector3 _spawnPosition;

    public override void _Ready()
    {
        _player = GetNode<PlayerController>("Player");
        _player.Defeated += ReturnToCheckpoint;
        _spawnPosition = _player.GlobalPosition + Vector3.Up * 0.05f;
    }

    public override void _PhysicsProcess(double delta)
    {
        if (_player.GlobalPosition.Y < -6f)
        {
            _player.TakeFall();
            ReturnToCheckpoint();
        }
    }

    public override void _UnhandledInput(InputEvent @event)
    {
        if (@event is InputEventKey key && key.Pressed && !key.Echo
            && key.PhysicalKeycode == Key.R)
            ReturnToCheckpoint();
    }

    public void ReturnToCheckpoint()
    {
        if (_player.IsDefeated)
            _player.Revive();
        _player.ResetTongueGrapple();
        _player.GlobalPosition = _spawnPosition;
        _player.Velocity = Vector3.Zero;
    }
}
