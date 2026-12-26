using Godot;

/// <summary>
/// The lighthouse lamp. It is dark until the reward it watches is taken, then it glows and its beam sweeps round.
/// The beam only shows the light; it is not solid and lights nothing by itself.
/// </summary>
public partial class LampLight : Node3D
{
    /// <summary>Taking this lights the lamp.</summary>
    [Export] public ExplorationMarker Trigger;
    [Export(PropertyHint.Range, "0.1,5,0.1")] public float LightTime { get; set; } = 1.5f;
    [Export(PropertyHint.Range, "0,10,0.1")] public float Glow { get; set; } = 1f;
    [Export] public Color GlowColor { get; set; } = new(1f, 0.6f, 0.12f);
    [Export(PropertyHint.Range, "0,40,0.5")] public float LightEnergy { get; set; } = 8f;
    [Export(PropertyHint.Range, "2,60,0.5")] public float SecondsPerTurn { get; set; } = 9f;

    /// <summary>0 while dark, 1 once fully lit.</summary>
    public float Lit { get; private set; }

    private Node3D _beam;
    private OmniLight3D _light;
    private StandardMaterial3D _glass;

    public override void _Ready()
    {
        _beam = GetNode<Node3D>("Beam");
        _light = GetNode<OmniLight3D>("Light");
        var glass = GetNode<MeshInstance3D>("Glass");
        // Its own copy, so lighting it leaves everything else made of this glass alone.
        _glass = (StandardMaterial3D)glass.Mesh.SurfaceGetMaterial(0).Duplicate();
        _glass.EmissionEnabled = true;
        _glass.Emission = GlowColor;
        glass.MaterialOverride = _glass;
        Show(0f);
    }

    public override void _Process(double delta)
    {
        if (Trigger is not { IsCollected: true })
            return;
        if (Lit < 1f)
            Show(Mathf.Min(1f, Lit + (float)delta / LightTime));
        _beam.RotateY(Mathf.Tau / SecondsPerTurn * (float)delta);
    }

    private void Show(float lit)
    {
        Lit = lit;
        float smooth = Mathf.SmoothStep(0f, 1f, lit);
        _glass.EmissionEnergyMultiplier = Glow * smooth;
        _light.LightEnergy = LightEnergy * smooth;
        _beam.Visible = lit > 0f;
        _beam.Scale = new Vector3(Mathf.Max(smooth, 0.01f), 1f, Mathf.Max(smooth, 0.01f)); // It reaches out as it lights.
    }
}
