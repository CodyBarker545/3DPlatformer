using Godot;

/// <summary>
/// A pink ring overhead. His tongue sticks to it and he swings under it. Move it, or anything it is a child of,
/// and he comes along. It sits on physics layer 2 so he never bumps into it.
/// </summary>
public partial class SwingHook : StaticBody3D
{
    private Vector3 _last;

    /// <summary>How fast it is being moved.</summary>
    public Vector3 Velocity { get; private set; }

    public override void _Ready() => _last = GlobalPosition;

    public override void _PhysicsProcess(double delta)
    {
        Velocity = (GlobalPosition - _last) / (float)delta;
        _last = GlobalPosition;
    }
}
