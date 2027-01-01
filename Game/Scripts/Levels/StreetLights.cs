using System.Collections.Generic;
using Godot;

/// <summary>
/// Swing hooks with a lamp each. A lamp lights when he swings on its hook, and all go out when he touches the ground.
/// Lamps before a house he kicks off are kept once he swings on past it. With every lamp lit they stay on. Children: hooks "LightN", each with its "Bulb" inside.
/// </summary>
public partial class StreetLights : Challenge
{
    [Export] public Color LitColor { get; set; } = new(1f, 0.8f, 0.35f);
    [Export(PropertyHint.Range, "0,8,0.1")] public float Glow { get; set; } = 2.5f;
    [Export(PropertyHint.Range, "0,20,0.5")] public float LightEnergy { get; set; } = 4f;

    /// <summary>The numbers of the lights that begin a new stretch. Catching one keeps all lamps before it, if they are lit. Only the 1 = any fall puts all out.</summary>
    [Export] public int[] Sections { get; set; } = [1];

    /// <summary>Lamps that a fall does not put out any more.</summary>
    public int Kept { get; private set; }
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
            var bulb = hook.GetNode<GeometryInstance3D>("Bulb");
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
            Keep(hook);
            if (Lit == Total)
                Finish("The whole street is lit!");
            else
                Say($"Lamps lit: {Lit} / {Total}   Stay off the ground");
        }
        else if (Lit > Kept && Player.IsOnFloor())
        {
            Say(Kept > 0 ? $"He touched the ground. The first {Kept} lamps stay lit" : $"He touched the ground. {Lit} / {Total} lamps go out", 3);
            foreach (SwingHook lit in _lit)
                if (Number(lit) > Kept)
                    Show(lit, false);
            _lit.RemoveWhere(lit => Number(lit) > Kept);
        }
    }

    private void Keep(SwingHook hook)
    {
        int before = Number(hook) - 1;
        if (before <= Kept || System.Array.IndexOf(Sections, before + 1) < 0)
            return;
        int lit = 0;
        foreach (SwingHook one in _lit)
            if (Number(one) <= before)
                lit++;
        if (lit == before)
            Kept = before;
    }

    private static int Number(SwingHook hook) => hook.Name.ToString().Replace("Light", "").ToInt();

    private void Show(SwingHook hook, bool on)
    {
        _lamps[hook].Bulb.MaterialOverride = on ? _bright : null;
        _lamps[hook].Light.Visible = on;
    }
}
