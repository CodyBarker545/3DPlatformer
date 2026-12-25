using Godot;

/// <summary>
/// The big reward: a squeezebox (it began as a lantern, hence the name). It hangs shut and dark with flies circling it.
/// When he touches it they fly in, the bellows light up and it opens wide, then keeps breathing.
/// </summary>
public partial class LanternReward : ExplorationMarker
{
    [Export(PropertyHint.Range, "0.1,3,0.05")] public float LightTime { get; set; } = 0.9f;
    [Export(PropertyHint.Range, "0,10,0.1")] public float GlowStrength { get; set; } = 1.5f;
    [Export(PropertyHint.Range, "0,20,0.1")] public float LightEnergy { get; set; } = 5f;
    [Export(PropertyHint.Range, "0,3,0.05")] public float CircleRadius { get; set; } = 1.35f;

    [Export(PropertyHint.Range, "0.2,1,0.01")] public float ShutOpen { get; set; } = 0.42f;
    [Export(PropertyHint.Range, "0.5,1.5,0.01")] public float WideOpen { get; set; } = 1.35f;

    private const float UnlitGlow = 0.0f;
    private static readonly StringName OpenParameter = "open";
    private static readonly StringName Strength = "strength";

    /// <summary>0 while dark, 1 once fully lit.</summary>
    public float Lit { get; private set; }

    /// <summary>How far the bellows are pulled apart. 1 is as modelled.</summary>
    public float Open { get; private set; }

    private ShaderMaterial _paint;
    private ShaderMaterial _ink;
    private OmniLight3D _light;
    private Node3D _lamp;
    private Node3D _flies;
    private double _time;

    public override void _Ready()
    {
        base._Ready();
        _lamp = GetNode<Node3D>("Mesh");
        _light = GetNode<OmniLight3D>("Light");
        _flies = GetNode<Node3D>("Flies");
        // Its own copy, so lighting this one leaves the others alone.
        _paint = (ShaderMaterial)GD.Load<ShaderMaterial>("res://Assets/Materials/Accordion.tres").Duplicate();
        _ink = (ShaderMaterial)_paint.NextPass.Duplicate();
        _paint.NextPass = _ink;
        foreach (Node node in _lamp.FindChildren("*", "MeshInstance3D", true, false))
        {
            var mesh = (MeshInstance3D)node;
            mesh.MaterialOverride = _paint;
            mesh.ExtraCullMargin = 0.5f; // It opens wider than its modelled shape.
        }
        Show(0f);
    }

    public override void _Process(double delta)
    {
        _time += delta;
        if (IsCollected && Lit < 1f)
            Show(Mathf.Min(1f, Lit + (float)delta / LightTime));

        // They spiral in as it catches light.
        float radius = CircleRadius * (1f - Mathf.SmoothStep(0f, 0.6f, Lit));
        for (int i = 0; i < _flies.GetChildCount(); i++)
        {
            float angle = (float)_time * (1.4f + Lit * 9f) + Mathf.Tau * i / _flies.GetChildCount();
            _flies.GetChild<Node3D>(i).Position =
                new Vector3(Mathf.Cos(angle) * radius, Mathf.Sin(angle * 2f + i) * 0.25f * (1f - Lit), Mathf.Sin(angle) * radius);
        }
        _flies.Visible = Lit < 0.6f;
        // Asleep it barely breathes. Waking, it opens wide with one happy bounce, then plays on slowly.
        float breath = Mathf.Sin((float)_time * Mathf.Lerp(1.2f, 2.6f, Lit));
        float wake = Mathf.SmoothStep(0.35f, 0.8f, Lit);
        Squeeze(Mathf.Lerp(ShutOpen + 0.03f * breath, Mathf.Lerp(WideOpen, 1f + 0.22f * breath, Mathf.SmoothStep(0.85f, 1f, Lit)), wake));
        _lamp.Scale = Vector3.One * (1f + 0.25f * Mathf.Sin(Mathf.Pi * Mathf.Clamp((Lit - 0.4f) / 0.6f, 0f, 1f)));

        // Its front keeps toward the player, swinging gently, so it never hangs edge on.
        float yaw = Mathf.Sin((float)_time * 0.8f) * 0.45f;
        if (GetViewport().GetCamera3D() is { } camera)
        {
            Vector3 away = camera.GlobalPosition - GlobalPosition;
            yaw += Mathf.Atan2(away.X, away.Z) - GlobalRotation.Y;
        }
        _lamp.Rotation = new Vector3(0f, yaw, Mathf.Sin((float)_time * 1.6f) * 0.06f);
    }

    protected override void PutAway() => SetPhysicsProcess(false);

    private void Squeeze(float open)
    {
        Open = open;
        _paint.SetShaderParameter(OpenParameter, open);
        _ink.SetShaderParameter(OpenParameter, open);
    }

    private void Show(float lit)
    {
        Lit = lit;
        float glow = Mathf.SmoothStep(0.4f, 0.8f, lit);
        _paint.SetShaderParameter(Strength, Mathf.Lerp(UnlitGlow, GlowStrength, glow));
        _light.LightEnergy = LightEnergy * glow;
    }
}
