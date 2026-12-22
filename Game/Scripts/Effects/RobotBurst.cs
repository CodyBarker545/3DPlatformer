using Godot;

/// <summary>Bolts and smoke when its robot is destroyed. Stays behind in the level until the last piece fades.</summary>
public partial class RobotBurst : Node3D
{
    public override void _Ready() => GetParent().Connect(Clocker.SignalName.Destroyed, Callable.From(Play));

    private void Play()
    {
        Node level = GetParent().GetParent();
        Vector3 position = GlobalPosition;
        GetParent().RemoveChild(this);
        level.AddChild(this);
        GlobalPosition = position;
        double longest = 0;
        foreach (Node child in GetChildren())
        {
            if (child is not CpuParticles3D particles)
                continue;
            particles.Emitting = true;
            longest = Mathf.Max(longest, particles.Lifetime);
        }
        GetTree().CreateTimer(longest + 0.2).Timeout += QueueFree;
    }
}
