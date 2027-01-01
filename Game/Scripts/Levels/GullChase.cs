using Godot;

/// <summary>
/// A thieving gull, the child "Gull", that leads him over the roofs from perch to perch. It leaves when he gets close,
/// but at the end of each stretch it sits and laughs: snatch at it there. The last snatch gets the hat back.
/// </summary>
public partial class GullChase : Challenge
{
    public enum Phase { Waiting, Flying, Perched, Laughing }

    /// <summary>Where it sits, in this node's space. The first is where it waits for him.</summary>
    [Export] public Vector3[] Perches = [];
    /// <summary>The perches where it laughs, one for each snatch.</summary>
    [Export] public int[] Ends = [];
    [Export(PropertyHint.Range, "2,20,0.5")] public float StartRange { get; set; } = 5f;
    /// <summary>It leaves when he is this close. His tongue reaches 8.5.</summary>
    [Export(PropertyHint.Range, "2,20,0.5")] public float FleeRange { get; set; } = 9.5f;
    [Export(PropertyHint.Range, "2,40,0.5")] public float Speed { get; set; } = 15f;
    [Export(PropertyHint.Range, "0,8,0.5")] public float Arc { get; set; } = 3f;
    /// <summary>How long it laughs once he is close.</summary>
    [Export(PropertyHint.Range, "1,20,0.5")] public float LaughTime { get; set; } = 7f;
    /// <summary>Below this, in the level's own height, he is not on the roofs. That long down there and it goes back to the start of the stretch.</summary>
    [Export] public float RoofHeight = 9.5f;
    [Export(PropertyHint.Range, "1,20,0.5")] public float GroundTime { get; set; } = 5f;

    public Phase Now { get; private set; }
    public int At { get; private set; }
    public int Snatches { get; private set; }

    private Node3D _gull, _look;
    private Vector3 _from;
    private double _flown, _close, _low;

    public override void _Ready()
    {
        base._Ready();
        _gull = GetNode<Node3D>("Gull");
        _look = GetNode<Node3D>("Gull/Look");
        _gull.Position = Perches[0];
        Player.GetNode<TongueGrapple>("TongueGrapple").Struck += (_, _, what, _) =>
        {
            if (what == _gull && !IsDone)
                Struck();
        };
    }

    private int StretchStart => Snatches == 0 ? 1 : Ends[Snatches - 1] + 1;

    public override void _PhysicsProcess(double delta)
    {
        if (IsDone)
            return;
        Vector3 to = Player.GlobalPosition - _gull.GlobalPosition;
        if (Now != Phase.Flying && (to with { Y = 0f }).LengthSquared() > 0.1f)
            _gull.Rotation = new Vector3(0f, Mathf.Atan2(to.X, to.Z), 0f);
        float near = to.Length();
        if (Now != Phase.Waiting)
            WatchGround(delta);
        switch (Now)
        {
            case Phase.Waiting when near < StartRange:
                Say("Thief! He took a hat. After him, over the roofs", 4);
                FlyTo(1);
                break;
            case Phase.Flying:
                Fly(delta);
                break;
            case Phase.Perched when near < FleeRange && Player.GlobalPosition.Y > RoofHeight:
                FlyTo(At + 1);
                break;
            case Phase.Laughing:
                _look.Scale = Vector3.One * (1f + 0.12f * Mathf.Abs(Mathf.Sin(Time.GetTicksMsec() * 0.012f)));
                if (near < FleeRange + 2f)
                    _close += delta;
                if (_close > LaughTime)
                {
                    Say("Too slow! Back he goes", 3);
                    FlyTo(StretchStart);
                }
                break;
        }
    }

    // Down in the street he lost the trail.
    private void WatchGround(double delta)
    {
        _low = Player.IsOnFloor() && Player.GlobalPosition.Y < RoofHeight ? _low + delta : Player.IsOnFloor() ? 0 : _low;
        if (_low < GroundTime || At == StretchStart || Now == Phase.Flying)
            return;
        _low = 0;
        Say("Up on the roofs! The gull waits for him there", 3);
        FlyTo(StretchStart);
    }

    private void FlyTo(int perch)
    {
        At = perch;
        _from = _gull.Position;
        _flown = _close = 0;
        _look.Scale = Vector3.One;
        Now = Phase.Flying;
    }

    private void Fly(double delta)
    {
        _flown += delta * Speed;
        Vector3 way = Perches[At] - _from;
        float t = Mathf.Min(1f, (float)_flown / Mathf.Max(way.Length(), 0.1f));
        _gull.Position = _from + way * t + Vector3.Up * Mathf.Sin(t * Mathf.Pi) * Arc;
        if ((way with { Y = 0f }).LengthSquared() > 0.1f)
            _gull.Rotation = new Vector3(0f, Mathf.Atan2(way.X, way.Z), 0f);
        if (t < 1f)
            return;
        Now = System.Array.IndexOf(Ends, At) >= 0 ? Phase.Laughing : Phase.Perched;
    }

    private void Struck()
    {
        if (Now != Phase.Laughing)
            return;
        Snatches++;
        if (Snatches == Ends.Length)
        {
            Finish("Got it! The hat goes home");
            CreateTween().TweenProperty(_gull, "position", _gull.Position + new Vector3(30f, 25f, -60f), 5.0);
            return;
        }
        Say($"Nearly! Snatch {Snatches} of {Ends.Length}. He still has the hat", 3);
        FlyTo(At + 1);
    }
}
