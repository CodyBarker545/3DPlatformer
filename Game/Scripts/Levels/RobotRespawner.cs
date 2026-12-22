using Godot;

/// <summary>For test areas: puts each robot under this node back a moment after he is destroyed.</summary>
public partial class RobotRespawner : Node3D
{
    [Export] public PackedScene Robot { get; set; }
    [Export(PropertyHint.Range, "0.5,20,0.5")] public float Delay { get; set; } = 3f;

    public override void _Ready()
    {
        foreach (Node child in GetChildren())
            if (child is Node3D robot && robot.HasSignal(Clocker.SignalName.Destroyed))
                Watch(robot);
    }

    private void Watch(Node3D robot)
    {
        Transform3D start = robot.Transform;
        robot.Connect(Clocker.SignalName.Destroyed, Callable.From(() =>
        {
            var wait = new Timer { OneShot = true, WaitTime = Delay, Autostart = true };
            wait.Timeout += () =>
            {
                wait.QueueFree();
                var next = Robot.Instantiate<Node3D>();
                next.Transform = start;
                AddChild(next);
                Watch(next);
            };
            AddChild(wait);
        }));
    }
}
