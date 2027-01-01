using System.Collections.Generic;
using Godot;

/// <summary>
/// A guarded yard. Circles of light move over the ground; standing in one brings robots, but does not end anything.
/// Reaching the child area "Office" does it. Up in the air, on a hook or in a jump, no light sees him.
/// </summary>
public partial class Searchlights : Challenge
{
    /// <summary>Each light goes to and fro between two places on the ground, in this node's space. The same place twice stands still.</summary>
    [Export] public Vector3[] From = [];
    [Export] public Vector3[] To = [];
    [Export] public float[] Seconds = [];
    [Export] public float[] Radius = [];
    /// <summary>Where each one shines from.</summary>
    [Export] public Vector3[] Lamps = [];
    /// <summary>Where robots turn up: the two nearest to him.</summary>
    [Export] public Vector3[] Guards = [];
    [Export] public PackedScene Robot;
    [Export(PropertyHint.Range, "0,2,0.05")] public float NoticeTime { get; set; } = 0.2f;
    /// <summary>Seconds before the light can bring more.</summary>
    [Export(PropertyHint.Range, "0,20,0.5")] public float AlarmTime { get; set; } = 6f;
    [Export(PropertyHint.Range, "1,12,1")] public int MostRobots { get; set; } = 4;
    [Export] public Color Calm = new(1f, 0.92f, 0.5f, 0.38f);
    [Export] public Color Alarm = new(1f, 0.25f, 0.15f, 0.5f);

    public int Alarms { get; private set; }
    public int RobotCount => _robots.Count;

    private readonly List<Node3D> _robots = [];
    private Node3D[] _discs;
    private MeshInstance3D[] _beams;
    private StandardMaterial3D _light;
    private double _time;
    private double _seen, _alarmLeft;

    public override void _Ready()
    {
        base._Ready();
        _light = new StandardMaterial3D { ShadingMode = BaseMaterial3D.ShadingModeEnum.Unshaded, Transparency = BaseMaterial3D.TransparencyEnum.Alpha, AlbedoColor = Calm };
        var beam = (StandardMaterial3D)_light.Duplicate();
        beam.AlbedoColor = Calm with { A = 0.09f };
        beam.CullMode = BaseMaterial3D.CullModeEnum.Disabled;
        _discs = new Node3D[From.Length];
        _beams = new MeshInstance3D[From.Length];
        for (int i = 0; i < From.Length; i++)
        {
            _discs[i] = new MeshInstance3D { Mesh = new CylinderMesh { TopRadius = Radius[i], BottomRadius = Radius[i], Height = 0.03f, Material = _light }, CastShadow = GeometryInstance3D.ShadowCastingSetting.Off };
            _beams[i] = new MeshInstance3D { Mesh = new CylinderMesh { TopRadius = 0.3f, BottomRadius = Radius[i], Height = 1f, Material = beam }, CastShadow = GeometryInstance3D.ShadowCastingSetting.Off };
            AddChild(_discs[i]);
            AddChild(_beams[i]);
        }
        GetNode<Area3D>("Office").BodyEntered += body =>
        {
            if (body != Player || IsDone)
                return;
            Clear();
            for (int i = 0; i < _discs.Length; i++)
                _discs[i].Visible = _beams[i].Visible = false; // Lights out.
            Finish(Alarms == 0 ? "In, and nobody saw a thing" : "In! But the company knows somebody was here");
        };
        Player.Defeated += Clear;
        Move();
    }

    public Vector3 Spot(int i)
    {
        float t = Seconds[i] <= 0f ? 0f : (float)(1.0 - Mathf.Cos(_time / Seconds[i] * Mathf.Pi)) * 0.5f;
        return From[i].Lerp(To[i], t);
    }

    public override void _PhysicsProcess(double delta)
    {
        _time += delta;
        Move();
        if (_alarmLeft > 0)
        {
            _alarmLeft -= delta;
            if (_alarmLeft <= 0)
                _light.AlbedoColor = Calm;
        }
        if (IsDone)
            return;
        _seen = InLight() ? _seen + delta : 0;
        if (_seen < NoticeTime || _alarmLeft > 0)
            return;
        Alarms++;
        _alarmLeft = AlarmTime;
        _light.AlbedoColor = Alarm;
        Say("Seen! Robots are coming", 3);
        Send();
    }

    private bool InLight()
    {
        if (!Player.IsOnFloor() || Player.IsDefeated)
            return false;
        Vector3 at = ToLocal(Player.GlobalPosition);
        for (int i = 0; i < From.Length; i++)
        {
            Vector3 away = at - Spot(i);
            if (Mathf.Abs(away.Y) < 1.5f && new Vector2(away.X, away.Z).Length() < Radius[i])
                return true;
        }
        return false;
    }

    private void Move()
    {
        for (int i = 0; i < From.Length; i++)
        {
            Vector3 spot = Spot(i);
            _discs[i].Position = spot + Vector3.Up * 0.05f;
            Vector3 up = Lamps[i] - spot;
            Vector3 side = up.Cross(Vector3.Back).Normalized();
            Vector3 y = up.Normalized();
            _beams[i].Transform = new Transform3D(new Basis(side, up, side.Cross(y)), spot + up * 0.5f);
        }
    }

    private void Send()
    {
        Vector3 at = ToLocal(Player.GlobalPosition);
        var places = new List<Vector3>(Guards);
        places.Sort((a, b) => a.DistanceTo(at).CompareTo(b.DistanceTo(at)));
        for (int i = 0; i < 2 && i < places.Count && _robots.Count < MostRobots; i++)
        {
            var robot = Robot.Instantiate<Node3D>();
            robot.Set("SightRange", 25f);
            robot.Set("LoseRange", 35f);
            robot.Position = places[i];
            AddChild(robot);
            _robots.Add(robot);
            robot.Connect(Clocker.SignalName.Destroyed, Callable.From(() => _robots.Remove(robot)));
        }
    }

    private void Clear()
    {
        foreach (Node3D robot in _robots)
            robot.QueueFree();
        _robots.Clear();
    }
}
