using System.Collections.Generic;
using Godot;

/// <summary>
/// A bell that brings robots. He rings the child "Bell" with his tongue; then come the waves "Wave1", "Wave2" and on, each once the last is beaten.
/// A wave holds markers named after the robot that turns up there, such as "Clocker2". Losing all his health or leaving quiets it, ready to ring again.
/// </summary>
public partial class BellWaves : Challenge
{
    [Export] public PackedScene Clocker;
    [Export] public PackedScene Lookout;
    [Export] public PackedScene Stamper;

    /// <summary>Farther than this from the bell he has run away.</summary>
    [Export(PropertyHint.Range, "10,100,1")] public float YardRadius { get; set; } = 32f;
    [Export(PropertyHint.Range, "0,5,0.1")] public float Pause { get; set; } = 1.5f;

    /// <summary>They come for him from anywhere in the yard.</summary>
    [Export(PropertyHint.Range, "5,60,1")] public float Sight { get; set; } = 28f;

    public int Wave { get; private set; }
    public int WaveCount { get; private set; }
    public int RobotsLeft => _robots.Count;
    public bool IsRinging { get; private set; }

    private readonly List<Node3D> _robots = [];
    private Node3D _bell;
    private double _wait;

    public override void _Ready()
    {
        base._Ready();
        _bell = GetNode<Node3D>("Bell");
        while (HasNode($"Wave{WaveCount + 1}"))
            WaveCount++;
        Player.GetNode<TongueGrapple>("TongueGrapple").Struck += (_, _, what, _) =>
        {
            if (what == _bell && !IsRinging && !IsDone)
                Ring();
        };
        Player.Defeated += () =>
        {
            if (IsRinging)
                Quiet("They got him. Ring the bell to try again");
        };
    }

    public override void _PhysicsProcess(double delta)
    {
        if (!IsRinging)
            return;
        if (Player.GlobalPosition.DistanceTo(_bell.GlobalPosition) > YardRadius)
        {
            Quiet("He ran off. Ring the bell to try again");
            return;
        }
        if (_wait > 0)
        {
            _wait -= delta;
            if (_wait <= 0)
                Send();
        }
        else if (_robots.Count == 0)
        {
            if (Wave < WaveCount)
            {
                _wait = Pause;
                return;
            }
            IsRinging = false;
            Finish("School's out! Every wave is beaten");
        }
    }

    private void Ring()
    {
        IsRinging = true;
        Wave = 0;
        _wait = Pause;
        Say("DING! Here they come", 3);
        Tween swing = CreateTween();
        foreach (float degrees in (float[])[28f, -22f, 14f, -8f, 0f])
            swing.TweenProperty(_bell, "rotation_degrees:x", degrees, 0.25).SetTrans(Tween.TransitionType.Sine);
    }

    private void Send()
    {
        Node wave = GetNode($"Wave{++Wave}");
        foreach (Node child in wave.GetChildren())
        {
            string kind = child.Name.ToString().TrimEnd('0', '1', '2', '3', '4', '5', '6', '7', '8', '9');
            PackedScene scene = kind switch { "Clocker" => Clocker, "Lookout" => Lookout, _ => Stamper };
            var robot = scene.Instantiate<Node3D>();
            robot.Set("SightRange", Sight);
            robot.Set("LoseRange", Sight + 8f);
            robot.Position = ToLocal(((Node3D)child).GlobalPosition);
            AddChild(robot);
            _robots.Add(robot);
            robot.Connect(global::Clocker.SignalName.Destroyed, Callable.From(() =>
            {
                _robots.Remove(robot);
                if (IsRinging && _robots.Count > 0)
                    Say($"Wave {Wave} of {WaveCount}   {_robots.Count} left");
            }));
        }
        Say($"Wave {Wave} of {WaveCount}   {_robots.Count} left");
    }

    private void Quiet(string why)
    {
        IsRinging = false;
        foreach (Node3D robot in _robots)
            robot.QueueFree();
        _robots.Clear();
        Say(why, 5);
    }
}
