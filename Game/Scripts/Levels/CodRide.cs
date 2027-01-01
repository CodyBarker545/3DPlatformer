using Godot;

/// <summary>
/// The big one. He stands on the child "Raft" and tongues the child "Cod", which drags it along a way over the water. Left and right steer it.
/// Buoys have to be steered round and logs jumped. Each costs him a hit; with no health left, the cod gets away.
/// He holds on tight: however he runs and jumps, he stays over the raft.
/// The buoys and logs are only drawn: what counts is where they lie along the way.
/// </summary>
public partial class CodRide : Challenge
{
    /// <summary>The way, in this node's space, and how far to either side the raft may drift at each point.</summary>
    [Export] public Vector3[] Way = [];
    [Export] public float[] Drift = [];
    /// <summary>Metres a second in each third of the way.</summary>
    [Export] public float[] Speeds = [8f, 9.5f, 11f];
    [Export(PropertyHint.Range, "0,15,0.5")] public float SteerSpeed { get; set; } = 6f;
    [Export] public float RaftRadius = 2.1f;
    /// <summary>Metres along the way and to the right of it.</summary>
    [Export] public Vector2[] Buoys = [];
    [Export] public float BuoyRadius = 1f;
    /// <summary>Metres along the way of the logs that lie right across it.</summary>
    [Export] public float[] Logs = [];
    [Export] public float CodAhead = 6.5f;

    /// <summary>How far from the middle of the raft he can get while it is pulled.</summary>
    [Export(PropertyHint.Range, "0.2,2,0.1")] public float LeanRoom { get; set; } = 1f;

    public bool IsRiding { get; private set; }
    public float Along { get; private set; }
    public float Side { get; private set; }
    public float Length => _way.GetBakedLength();

    private readonly Curve3D _way = new();
    private AnimatableBody3D _raft;
    private Node3D _cod, _line;
    private bool[] _passedBuoy, _passedLog;
    private float _speed, _steer;
    private ThirdPersonCamera _camera;

    public override void _Ready()
    {
        base._Ready();
        for (int i = 0; i < Way.Length; i++)
        {
            Vector3 lean = (Way[Mathf.Min(i + 1, Way.Length - 1)] - Way[Mathf.Max(i - 1, 0)]) / 6f;
            _way.AddPoint(Way[i], -lean, lean);
        }
        _raft = GetNode<AnimatableBody3D>("Raft");
        _raft.SyncToPhysics = false;
        _cod = GetNode<Node3D>("Cod");
        _line = GetNode<Node3D>("Line");
        _camera = Player.GetNode<ThirdPersonCamera>("CameraPivot/SpringArm3D");
        DrawObstacles();
        Moor();
        Player.GetNode<TongueGrapple>("TongueGrapple").Struck += (_, _, what, _) =>
        {
            if (what == _cod && !IsRiding && !IsDone && OnRaft())
                Hook();
        };
        Player.Defeated += () =>
        {
            if (IsRiding)
                GetAway("It got away. Tongue it from the raft to try again");
        };
    }

    /// <summary>The place on the way, and the direction to the right of it.</summary>
    public Vector3 Point(float along) => _way.SampleBaked(Mathf.Clamp(along, 0f, Length), true);

    public Vector3 Right(float along)
    {
        Vector3 ahead = Point(Mathf.Min(along + 0.5f, Length)) - Point(Mathf.Max(along - 0.5f, 0f));
        return (ahead with { Y = 0f }).Normalized().Cross(Vector3.Up);
    }

    public override void _PhysicsProcess(double delta)
    {
        if (!IsRiding)
            return;
        Vector3 off = Player.GlobalPosition - _raft.GlobalPosition;
        if (off.Y < -1.2f || off.Length() > 8f)
        {
            GetAway("He fell off, and it got away. Tongue it from the raft to try again");
            return;
        }

        float step = (float)delta;
        float third = Mathf.Clamp(Along / Length * Speeds.Length, 0f, Speeds.Length - 1);
        _speed = Mathf.MoveToward(_speed, Speeds[(int)third], step * 6f);
        Along += _speed * step;
        _steer = Mathf.MoveToward(_steer, OnRaft() ? Wish().Dot(Right(Along)) : 0f, step * 5f);
        Side += _steer * SteerSpeed * step;
        float room = RoomAt(Along);
        Side = Mathf.Clamp(Side, -room, room);
        Vector3 before = _raft.Position;
        _raft.Position = Point(Along) + Right(Along) * Side;
        PlaceCod();
        HoldOn();
        _camera.Follow(Point(Along + 8f) - Point(Along), 3f, step);
        Bump((_raft.Position - before) / step);
        if (IsRiding)
            Say($"Hold on!   {Mathf.Clamp(Along / Length * 100f, 0f, 100f):0}%", 1);
        if (Along < Length)
            return;
        IsRiding = false;
        Finish("Worn out! He landed the big one");
    }

    // The way he is steered, seen from the camera as for running.
    private Vector3 Wish()
    {
        Vector2 keys = Input.GetVector("move_left", "move_right", "move_forward", "move_backward");
        return new Vector3(keys.X, 0f, keys.Y).Rotated(Vector3.Up, _camera.GlobalRotation.Y);
    }

    // No running or jumping off the edge while the cod pulls.
    private void HoldOn()
    {
        Vector3 off = Player.GlobalPosition - _raft.GlobalPosition;
        Vector3 flat = off with { Y = 0f };
        if (flat.Length() > LeanRoom)
            Player.GlobalPosition = _raft.GlobalPosition + flat.LimitLength(LeanRoom) + Vector3.Up * off.Y;
    }

    private bool OnRaft()
    {
        Vector3 off = Player.GlobalPosition - _raft.GlobalPosition;
        return Player.IsOnFloor() && off.Y > -0.3f && new Vector2(off.X, off.Z).Length() < RaftRadius + 0.6f;
    }

    private float RoomAt(float along)
    {
        for (int i = 1; i < Way.Length; i++)
        {
            float end = _way.GetClosestOffset(Way[i]);
            float start = _way.GetClosestOffset(Way[i - 1]);
            if (along <= end)
                return Mathf.Lerp(Drift[i - 1], Drift[i], Mathf.InverseLerp(start, end, along));
        }
        return Drift[^1];
    }

    private void Bump(Vector3 speed)
    {
        for (int i = 0; i < Buoys.Length; i++)
        {
            if (_passedBuoy[i] || Along < Buoys[i].X - BuoyRadius)
                continue;
            if (Mathf.Abs(Side - Buoys[i].Y) < BuoyRadius + RaftRadius)
            {
                _passedBuoy[i] = true;
                Knock(speed);
            }
            else if (Along > Buoys[i].X + BuoyRadius)
                _passedBuoy[i] = true;
        }
        for (int i = 0; i < Logs.Length; i++)
        {
            // It sweeps over the raft; only his own place on it counts.
            float his = Along + (Player.GlobalPosition - _raft.GlobalPosition).Dot(speed.Normalized());
            if (_passedLog[i] || his < Logs[i])
                continue;
            _passedLog[i] = true;
            if (Player.GlobalPosition.Y < _raft.GlobalPosition.Y + 0.75f)
                Knock(speed);
        }
    }

    // Straight up, at the raft's own speed, so that he comes down on it again.
    private void Knock(Vector3 speed)
    {
        if (Player.KnockBack(speed with { Y = 5.5f }))
            Say("Ow! Round the buoys, over the logs", 2);
    }

    private void Hook()
    {
        IsRiding = true;
        _speed = 0f;
        Level.ReturnTo(GetNode<Node3D>("Dock").GlobalPosition, Point(4f) - Point(0f), "The big one");
        Say("Hooked! Lean left and right to steer", 3);
    }

    private void GetAway(string why)
    {
        Moor();
        Say(why, 5);
    }

    private void Moor()
    {
        IsRiding = false;
        Along = Side = _speed = _steer = 0f;
        _passedBuoy = new bool[Buoys.Length];
        _passedLog = new bool[Logs.Length];
        _raft.Position = Point(0f);
        PlaceCod();
    }

    private void PlaceCod()
    {
        Vector3 right = Right(Along);
        Vector3 ahead = Vector3.Up.Cross(right);
        float wag = Mathf.Sin(Along * 0.9f) * 0.5f;
        _cod.Position = _raft.Position + ahead * CodAhead + right * wag;
        _cod.Basis = Basis.LookingAt(-ahead + right * wag * 0.3f, Vector3.Up);
        Vector3 bow = _raft.Position + ahead * RaftRadius;
        _line.Visible = IsRiding;
        _line.Position = (bow + _cod.Position) * 0.5f + Vector3.Up * 0.3f;
        _line.Basis = Basis.LookingAt(ahead, Vector3.Up);
    }

    private void DrawObstacles()
    {
        var red = new StandardMaterial3D { AlbedoColor = new Color(0.9f, 0.25f, 0.15f) };
        var wood = new StandardMaterial3D { AlbedoColor = new Color(0.45f, 0.3f, 0.18f) };
        foreach (Vector2 buoy in Buoys)
            AddChild(new MeshInstance3D
            {
                Mesh = new CylinderMesh { TopRadius = 0.5f, BottomRadius = BuoyRadius, Height = 3.4f, Material = red },
                Position = Point(buoy.X) + Right(buoy.X) * buoy.Y + Vector3.Up * 0.6f,
            });
        foreach (float log in Logs)
        {
            Vector3 right = Right(log);
            AddChild(new MeshInstance3D
            {
                Mesh = new CylinderMesh { TopRadius = 0.35f, BottomRadius = 0.35f, Height = 2f * RoomAt(log) + 7f, Material = wood },
                Transform = new Transform3D(new Basis(Vector3.Up, right, Vector3.Up.Cross(right)), Point(log) + Vector3.Up * 0.35f),
            });
        }
    }
}
