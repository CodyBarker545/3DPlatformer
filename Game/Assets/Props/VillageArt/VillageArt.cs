using System.Collections.Generic;
using Godot;

/// <summary>
/// The finished ground of the village, inside Village.tscn. It gives the frog his rim light, tones the greybox down,
/// and hides the greybox land under the finished one. He still stands on the greybox itself.
/// C swaps the ground between two colour versions. Nothing shared with other levels is changed.
/// The land's models come from Tools/art/village_ground_mesh.py. They hang under a body, because SeeThrough leaves alone whatever does.
/// </summary>
public partial class VillageArt : Node3D
{
    /// <summary>What the finished land replaces: every greybox shape in these. Only its look goes, he still stands on it.</summary>
    [Export] public string[] Covered { get; set; } = ["Land", "Lanes", "Rocks", "Trees", "Island/Shore", "Island/Top"];
    [Export] public Material OldEdge { get; set; }
    [Export] public Material Rim { get; set; }
    [Export] public Material[] Calmer { get; set; } = [];
    /// <summary>In the same order as Calmer.</summary>
    [Export] public Material[] Natural { get; set; } = [];

    /// <summary>The greybox is flat, so this light makes it glare beside the finished ground. This much of its colour stays.</summary>
    [Export(PropertyHint.Range, "0.3,1,0.05")] public float GreyboxStrength { get; set; } = 0.7f;

    /// <summary>Plain greybox colours by name, such as Concrete, and what lies over them instead.</summary>
    [Export] public Godot.Collections.Dictionary<string, Material> Finished { get; set; } = [];

    private readonly List<(GeometryInstance3D Thing, int Surface, int Which)> _worn = [];
    private readonly List<MeshInstance3D> _frog = [];

    /// <summary>How soon the rock gets by with fewer triangles. 1 is Godot's own choice, less is sooner.</summary>
    [Export(PropertyHint.Range, "0.1,2,0.05")] public float RockDetail { get; set; } = 0.45f;

    public bool IsNatural { get; private set; }

    public override void _Ready()
    {
        HideGreybox();
        CalmGreybox();
        foreach (Node node in GetNode("../Player").FindChildren("*", "MeshInstance3D", true, false))
            _frog.Add((MeshInstance3D)node);
        foreach (Node node in GetNode("Land").FindChildren("*", "GeometryInstance3D", true, false))
            Collect((GeometryInstance3D)node);
        LightenShadows();
        Show(false);
    }

    // Rock, lips and stones would be drawn again for every ring of the sun's shadow. A plain wall just behind the rock does that for them.
    private void LightenShadows()
    {
        foreach (string part in new[] { "Lips", "Rock", "Stones", "Shade" })
            foreach (Node node in GetNode("Land/" + part).FindChildren("*", "MeshInstance3D", true, false))
            {
                var mesh = (MeshInstance3D)node;
                mesh.CastShadow = part == "Shade" ? GeometryInstance3D.ShadowCastingSetting.ShadowsOnly : GeometryInstance3D.ShadowCastingSetting.Off;
                if (part == "Rock") mesh.LodBias = RockDetail;
            }
    }

    private void Collect(GeometryInstance3D thing)
    {
        if (thing is MultiMeshInstance3D many && System.Array.IndexOf(Calmer, many.MaterialOverride) is >= 0 and int plant)
            _worn.Add((many, -1, plant));
        if (thing is MeshInstance3D { Mesh: not null } mesh)
            for (int i = 0; i < mesh.Mesh.GetSurfaceCount(); i++)
                if (System.Array.IndexOf(Calmer, mesh.GetActiveMaterial(i)) is >= 0 and int which)
                    _worn.Add((mesh, i, which));
    }

    // The sea lies under Land too: a flat box, which gives way to the finished water.
    private void HideGreybox()
    {
        GetNode<CsgShape3D>("../Land/Sea").Visible = false;
        foreach (string path in Covered)
        {
            Node place = GetNode("../" + path);
            if (place is CsgShape3D whole)
                whole.Visible = false;
            else
                foreach (Node node in place.GetChildren())
                    if (node is CsgPolygon3D or CsgCylinder3D)
                        ((Node3D)node).Visible = false;
        }
    }

    private Color Calm(Color c) => new(c.R * GreyboxStrength, c.G * GreyboxStrength, c.B * GreyboxStrength, c.A);

    // On copies, in this scene only. What glows or is see-through keeps its own look.
    private void CalmGreybox()
    {
        var calmed = new Dictionary<StandardMaterial3D, Material>();
        foreach (Node node in GetNode("..").FindChildren("*", "CSGShape3D", true, false))
        {
            var shape = (CsgShape3D)node;
            if (shape.MaterialOverride != null || shape.Get("material").As<Material>() is not StandardMaterial3D { EmissionEnabled: false, Transparency: BaseMaterial3D.TransparencyEnum.Disabled } flat)
                continue;
            if (Finished.TryGetValue(flat.ResourceName, out Material finished))
            {
                shape.MaterialOverride = finished;
                if (shape is CsgBox3D box) shape.SetInstanceShaderParameter("grain_way", (int)box.Size.MaxAxisIndex());
                continue;
            }
            if (!calmed.TryGetValue(flat, out Material calm))
            {
                var copy = (StandardMaterial3D)flat.Duplicate();
                copy.AlbedoColor = Calm(flat.AlbedoColor);
                calmed[flat] = calm = copy;
            }
            shape.MaterialOverride = calm;
        }
    }

    public override void _UnhandledInput(InputEvent @event)
    {
        if (@event is InputEventKey { Pressed: true, Echo: false, PhysicalKeycode: Key.C })
            Show(!IsNatural);
    }

    public void Show(bool natural)
    {
        IsNatural = natural;
        foreach (var (thing, surface, which) in _worn)
        {
            Material look = natural ? Natural[which] : Calmer[which];
            if (surface < 0) thing.MaterialOverride = look;
            else ((MeshInstance3D)thing).SetSurfaceOverrideMaterial(surface, look);
        }
        GetNode<Label>("HUD/Colors").Text = $"Ground: {(natural ? "Natural" : "Calmer")} colours   (C to switch)";
    }

    public override void _Process(double delta)
    {
        // Every frame, because a hit flash puts back whatever he wore when it began.
        foreach (MeshInstance3D part in _frog)
            if (part.MaterialOverlay == OldEdge)
                part.MaterialOverlay = Rim;
    }
}
