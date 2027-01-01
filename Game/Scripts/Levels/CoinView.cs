using Godot;

/// <summary>Looks only: the company's coin, turning slowly and bobbing a little.</summary>
public partial class CoinView : Node3D
{
    [Export(PropertyHint.Range, "0.5,10,0.1")] public float SecondsPerTurn { get; set; } = 2.6f;
    [Export(PropertyHint.Range, "0,0.5,0.01")] public float Bob { get; set; } = 0.06f;

    /// <summary>Nearer to the camera than this it shrinks away, so a missed one never covers the view.</summary>
    [Export(PropertyHint.Range, "0,8,0.1")] public float ClearOfCamera { get; set; } = 3.2f;

    /// <summary>Another color for the whole coin, for a kind that has no model of its own yet.</summary>
    [Export] public Material Paint { get; set; }

    private Node3D _body;

    public override void _Ready()
    {
        _body = GetNode<Node3D>("Body");
        if (Paint == null)
            return;
        foreach (Node part in _body.FindChildren("*", "MeshInstance3D", owned: false))
            ((MeshInstance3D)part).MaterialOverride = Paint;
    }

    public override void _Process(double delta)
    {
        // By the clock, not by its own age, so coins in a row turn as one wave.
        float t = Time.GetTicksMsec() / 1000f;
        float place = (GlobalPosition.X + GlobalPosition.Z) * 0.12f;
        _body.Rotation = new Vector3(0f, t * Mathf.Tau / SecondsPerTurn + place, 0f);
        _body.Position = new Vector3(0f, Mathf.Sin(t * 2.2f + place * 2f) * Bob, 0f);
        if (GetViewport().GetCamera3D() is not { } camera || ClearOfCamera <= 0f)
            return;
        float size = Mathf.SmoothStep(ClearOfCamera * 0.6f, ClearOfCamera, camera.GlobalPosition.DistanceTo(GlobalPosition));
        _body.Visible = size > 0.01f;
        _body.Scale = Vector3.One * Mathf.Max(size, 0.01f);
    }
}
