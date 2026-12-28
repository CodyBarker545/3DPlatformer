using Godot;

/// <summary>Looks only: a fat glowing fly, as they circle a sleeping squeezebox. It beats its wings and bobs about lazily.</summary>
public partial class FlyView : Node3D
{
    [Export(PropertyHint.Range, "0,1,0.01")] public float Wander { get; set; } = 0.12f;
    [Export(PropertyHint.Range, "1,60,1")] public float WingBeats { get; set; } = 14f;

    /// <summary>Nearer to the camera than this it shrinks away, so a missed one never covers the view.</summary>
    [Export(PropertyHint.Range, "0,8,0.1")] public float ClearOfCamera { get; set; } = 3.2f;

    private Node3D _body;
    private Node3D _leftWing;
    private Node3D _rightWing;
    private double _time;

    public override void _Ready()
    {
        _body = GetNode<Node3D>("Body");
        _leftWing = GetNode<Node3D>("Body/LeftWing");
        _rightWing = GetNode<Node3D>("Body/RightWing");
        // Out of step with each other, and the same on every run.
        _time = Mathf.PosMod(GlobalPosition.X * 1.7f + GlobalPosition.Z * 2.3f, 20f);
    }

    public override void _Process(double delta)
    {
        _time += delta;
        float t = (float)_time;
        _body.Position = new Vector3(Mathf.Sin(t * 1.3f), Mathf.Sin(t * 2.1f), Mathf.Cos(t * 1.1f)) * Wander;
        _body.Rotation = new Vector3(0f, t * 0.8f, Mathf.Sin(t * 1.7f) * 0.2f);
        Camera3D camera = GetViewport().GetCamera3D();
        if (camera != null && ClearOfCamera > 0f)
        {
            float size = Mathf.SmoothStep(ClearOfCamera * 0.6f, ClearOfCamera, camera.GlobalPosition.DistanceTo(GlobalPosition));
            _body.Visible = size > 0.01f;
            _body.Scale = Vector3.One * Mathf.Max(size, 0.01f);
        }
        float flap = Mathf.Sin(t * WingBeats * Mathf.Tau) * 0.7f;
        _leftWing.Rotation = new Vector3(0f, 0f, -0.45f - flap);
        _rightWing.Rotation = new Vector3(0f, 0f, 0.45f + flap);
    }
}
