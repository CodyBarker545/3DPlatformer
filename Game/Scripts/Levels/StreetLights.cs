using System.Collections.Generic;
using Godot;

/// <summary>
/// Swing hooks with a lamp each. A lamp lights when he swings on its hook, and all go out when he touches the ground.
/// With every lamp lit at once they stay on. Children: hooks, and a bulb "BulbN" for each hook "LightN".
/// </summary>
public partial class StreetLights : Challenge
{
    [Export] public Color LitColor { get; set; } = new(1f, 0.8f, 0.35f);
    [Export(PropertyHint.Range, "0,8,0.1")] public float Glow { get; set; } = 2.5f;
    [Export(PropertyHint.Range, "0,20,0.5")] public float LightEnergy { get; set; } = 4f;

    public int Lit => _lit.Count;
    public int Total => _lamps.Count;

    private readonly Dictionary<SwingHook, (GeometryInstance3D Bulb, OmniLight3D Light)> _lamps = [];
    private readonly HashSet<SwingHook> _lit = [];
    private StandardMaterial3D _bright;
    private TongueGrapple _tongue;

    public override void _Ready()
    {
        base._Ready();
        _tongue = Player.GetNode<TongueGrapple>("TongueGrapple");
        _bright = new StandardMaterial3D { AlbedoColor = LitColor, EmissionEnabled = true, Emission = LitColor, EmissionEnergyMultiplier = Glow };
        foreach (Node child in GetChildren())
        {
            if (child is not SwingHook hook)
                continue;
            var bulb = GetNode<GeometryInstance3D>(hook.Name.ToString().Replace("Light", "Bulb"));
            var light = new OmniLight3D { LightColor = LitColor, LightEnergy = LightEnergy, OmniRange = 11f, Visible = false };
            bulb.AddChild(light);
            _lamps[hook] = (bulb, light);
        }
    }

    public override void _PhysicsProcess(double delta)
    {
        if (IsDone)
            return;
        if (Player.IsSwinging && _tongue.Hook is { } hook && _lamps.ContainsKey(hook))
        {
            if (!_lit.Add(hook))
                return;
            Show(hook, true);
            if (Lit == Total)
                Finish("The whole street is lit!");
            else
                Say($"Lamps lit: {Lit} / {Total}   Stay off the ground");
        }
        else if (Lit > 0 && Player.IsOnFloor())
        {
            Say($"He touched the ground. {Lit} / {Total} lamps go out", 3);
            foreach (SwingHook lit in _lit)
                Show(lit, false);
            _lit.Clear();
        }
    }

    private void Show(SwingHook hook, bool on)
    {
        _lamps[hook].Bulb.MaterialOverride = on ? _bright : null;
        _lamps[hook].Light.Visible = on;
    }
}
