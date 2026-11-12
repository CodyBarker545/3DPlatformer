using Godot;

public partial class TestCourse : Node3D
{
    private CharacterBody3D _player;
    private Vector3 _spawnPosition;

    public override void _Ready()
    {
        _player = GetNode<CharacterBody3D>("Player");
        _spawnPosition = _player.GlobalPosition + Vector3.Up * 0.05f;
    }

    public override void _PhysicsProcess(double delta)
    {
        if (_player.GlobalPosition.Y < -6f)
            ResetPlayer();
    }

    public override void _UnhandledInput(InputEvent @event)
    {
        if (@event is InputEventKey key && key.Pressed && !key.Echo
            && key.PhysicalKeycode == Key.R)
            ResetPlayer();
    }

    private void ResetPlayer()
    {
        _player.GlobalPosition = _spawnPosition;
        _player.Velocity = Vector3.Zero;
    }
}
