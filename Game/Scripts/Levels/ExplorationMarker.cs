using Godot;

/// <summary>Temporary session-local exploration reward, with no inventory or new ability.</summary>
public partial class ExplorationMarker : Area3D
{
    [Signal] public delegate void CollectedEventHandler();
    public bool IsCollected { get; private set; }
    private MeshInstance3D _mesh;
    private double _time;
    public override void _Ready()
    {
        AddToGroup("playground_rewards");
        _mesh = GetNode<MeshInstance3D>("Mesh");
        BodyEntered += OnBodyEntered;
    }
    public override void _Process(double delta)
    {
        if (IsCollected) return;
        _time += delta;
        _mesh.Rotation += new Vector3(0,(float)delta * 1.5f,0);
        _mesh.Position = new Vector3(0,Mathf.Sin((float)_time * 2) * .1f,0);
    }
    private void OnBodyEntered(Node3D body)
    {
        if (body is not PlayerController || IsCollected) return;
        IsCollected = true;
        Hide();
        EmitSignal(SignalName.Collected);
        SetDeferred("monitoring", false);
        Node parent = GetParent();
        while (parent != null && parent is not Playground) parent = parent.GetParent();
        if (parent is Playground level) level.RecordMarker(this);
    }
}
