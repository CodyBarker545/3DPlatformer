using Godot;

/// <summary>A slow, eased ferry. AnimatableBody3D supplies platform velocity to riders.</summary>
public partial class ShuttlePlatform : AnimatableBody3D
{
    [Export] public Vector3 Travel = new(0, 0, 4.5f);
    [Export] public double OneWaySeconds = 4.0;
    [Export] public double DockPauseSeconds = 1.5;
    private Vector3 _origin;
    private double _elapsed;

    public override void _Ready()
    {
        _origin = Position;
        // Position is updated in physics, so it must not also be deferred to physics.
        SyncToPhysics = false;
    }

    public override void _PhysicsProcess(double delta)
    {
        _elapsed += delta;
        double leg = OneWaySeconds + DockPauseSeconds;
        double phase = _elapsed % (2.0 * leg);
        bool returning = phase >= leg;
        double legTime = returning ? phase - leg : phase;
        float progress = (float)Mathf.Clamp((legTime - DockPauseSeconds) / OneWaySeconds, 0, 1);
        progress = progress * progress * (3f - 2f * progress);
        Position = _origin + Travel * (returning ? 1f - progress : progress);
    }
}
