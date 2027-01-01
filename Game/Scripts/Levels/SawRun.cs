using Godot;

/// <summary>
/// The sawmill. Standing on this node starts the belt that carries the child "Rider" to the blade. He has to hit the child "Lever"
/// with his tongue before it gets there. On the ground he goes back to the last of the stops he stood on, for one health.
/// The logs and saws on the way are MovingHazards.
/// </summary>
public partial class SawRun : Challenge
{
    /// <summary>How far the rider goes in the whole time.</summary>
    [Export] public Vector3 Ride;
    [Export(PropertyHint.Range, "5,180,1")] public float Seconds { get; set; } = 40f;
    [Export(PropertyHint.Range, "0.5,5,0.1")] public float StartRadius { get; set; } = 1.8f;
    /// <summary>Places in this node's space, in order, that he does not have to climb to again.</summary>
    [Export] public Vector3[] Stops = [];
    [Export(PropertyHint.Range, "1,10,0.5")] public float StopRadius { get; set; } = 4f;

    public bool IsRunning { get; private set; }
    public double Left { get; private set; }
    /// <summary>The last stop he stood on, -1 for none.</summary>
    public int Stop { get; private set; } = -1;

    private const float GroundRoom = 1.2f;
    private static readonly Vector3 Beside = new(-3.5f, 0.1f, 0f);
    private Node3D _rider, _lever;
    private Vector3 _riderHome;
    private bool _armed = true;

    public override void _Ready()
    {
        base._Ready();
        _rider = GetNode<Node3D>("Rider");
        _lever = GetNode<Node3D>("Lever");
        _riderHome = _rider.Position;
        Player.GetNode<TongueGrapple>("TongueGrapple").Struck += (_, _, what, _) =>
        {
            if (what == _lever && IsRunning)
                Save();
        };
        Player.Defeated += () => GiveUp("The belt stops and waits. Step on the pad to try again");
    }

    public override void _PhysicsProcess(double delta)
    {
        if (IsDone)
            return;
        Vector3 at = ToLocal(Player.GlobalPosition);
        bool onFloor = Player.IsOnFloor() && !Player.IsDefeated;
        bool onPad = onFloor && at.Length() < StartRadius;
        if (!onPad)
            _armed = true;
        else if (_armed)
        {
            _armed = false;
            IsRunning = true;
            Left = Seconds;
            Stop = -1;
        }
        if (!IsRunning)
            return;

        Left -= delta;
        _rider.Position = _riderHome + Ride * (float)(1.0 - Left / Seconds);
        if (Left <= 0)
        {
            GiveUp("Too late! The belt starts over. Step on the pad to try again");
            Level.ReturnToCheckpoint();
            return;
        }
        Say($"Save the beaver! Hit the pink lever   {Left:0.0} s", 1);
        if (!onFloor)
            return;
        for (int i = Stop + 1; i < Stops.Length; i++)
            if (Mathf.Abs(at.Y - Stops[i].Y) < 1f && ((at - Stops[i]) with { Y = 0f }).Length() < StopRadius)
            {
                Stop = i;
                Vector3 next = i + 1 < Stops.Length ? Stops[i + 1] : _lever.Position;
                Level.ReturnTo(ToGlobal(Stops[i]) + Vector3.Up * 0.1f, GlobalBasis * (next - Stops[i]), "Sawmill");
            }
        if (Stop < 0 || at.Y > GroundRoom)
            return;
        Player.TakeFall();
        if (!Player.IsDefeated)
            Level.ReturnToCheckpoint();
    }

    private void Save()
    {
        IsRunning = false;
        CreateTween().TweenProperty(_lever, "rotation_degrees:z", 50f, 0.2);
        foreach (Node child in GetChildren())
            if (child is MovingHazard hazard)
                hazard.SetPhysicsProcess(false);
        // Two hops for joy.
        Tween joy = CreateTween().SetLoops(2);
        joy.TweenProperty(_rider, "position:y", _riderHome.Y + 1.2f, 0.25).SetEase(Tween.EaseType.Out);
        joy.TweenProperty(_rider, "position:y", _riderHome.Y, 0.25).SetEase(Tween.EaseType.In);
        Finish($"The saw stops! The beaver is safe, with {Left:0.0} s to go");
    }

    private void GiveUp(string why)
    {
        if (!IsRunning)
            return;
        IsRunning = false;
        Stop = -1;
        _rider.Position = _riderHome;
        Level.ReturnTo(ToGlobal(Beside), GlobalBasis.X, "Sawmill");
        Say(why, 5);
    }
}
