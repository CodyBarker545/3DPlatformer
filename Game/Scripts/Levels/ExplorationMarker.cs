using Godot;

/// <summary>The small pickup: a company coin, worth nothing yet beyond the count. A trail of them shows the way without a word.
/// He gets it by touching it or by snapping it up with his tongue.</summary>
public partial class ExplorationMarker : Area3D
{
    [Signal] public delegate void CollectedEventHandler();

    /// <summary>How near the tongue must pass to take it. 0 means only touching it counts.</summary>
    [Export(PropertyHint.Range, "0,2,0.05")] public float TongueReach { get; set; } = 0.6f;

    public bool IsCollected { get; private set; }

    private Node3D _look;
    private TongueGrapple _tongue;
    private Vector3 _lastTip;
    private bool _wasOut;

    public override void _Ready()
    {
        AddToGroup("playground_rewards");
        _look = GetNode<Node3D>("Mesh");
        BodyEntered += body =>
        {
            if (body is PlayerController)
                Collect(false);
        };
    }

    public override void _PhysicsProcess(double delta)
    {
        if (_tongue == null)
        {
            _tongue = GetTree().GetFirstNodeInGroup("player")?.GetNodeOrNull<TongueGrapple>("TongueGrapple");
            if (_tongue == null)
                return;
        }

        if (IsCollected)
        {
            // Stuck to the tongue until he swallows it.
            if (_tongue.CanFire)
                PutAway();
            else
                _look.GlobalPosition = _tongue.Tip;
            return;
        }

        bool isOut = _tongue.IsExtending || _tongue.IsAttached;
        if (TongueReach > 0f && (isOut || _wasOut))
        {
            // The tip covers over a metre a tick, so test the whole stretch it crossed.
            Vector3 tip = _tongue.Tip;
            Vector3 nearest = Geometry3D.GetClosestPointToSegment(GlobalPosition, _wasOut ? _lastTip : tip, tip);
            if (nearest.DistanceSquaredTo(GlobalPosition) < TongueReach * TongueReach)
                Collect(true);
            _lastTip = tip;
        }
        _wasOut = isOut;
    }

    private void Collect(bool byTongue)
    {
        if (IsCollected)
            return;
        IsCollected = true;
        SetDeferred(Area3D.PropertyName.Monitoring, false);
        if (!byTongue)
            PutAway();
        EmitSignal(SignalName.Collected);
        Node parent = GetParent();
        while (parent != null && parent is not Playground)
            parent = parent.GetParent();
        (parent as Playground)?.RecordMarker(this);
    }

    /// <summary>What is left once it has been taken: nothing, for a coin.</summary>
    protected virtual void PutAway()
    {
        SetPhysicsProcess(false);
        Hide();
    }
}
