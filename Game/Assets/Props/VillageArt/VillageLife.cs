using System.Collections.Generic;
using Godot;

/// <summary>
/// What moves in the village besides him: washing, chimney smoke and boats on the swell, all in the wind that bends the grass.
/// Only to look at. A boat's solid part stays still, so nothing he stands on moves.
/// </summary>
public partial class VillageLife : Node3D
{
    [Export] public Material Cloth { get; set; }
    /// <summary>The look of the land across the bay, the child called Far.</summary>
    [Export] public Material FarLook { get; set; }
    /// <summary>Tops of chimneys, in the village's own metres.</summary>
    [Export] public Vector3[] Chimneys { get; set; } = [];
    [Export] public NodePath[] Boats { get; set; } = [];
    [Export] public Vector2 Wind { get; set; } = new(1f, 0.45f);
    [Export] public Color SmokeColor { get; set; } = new(0.86f, 0.87f, 0.9f, 0.24f);
    /// <summary>The same share of the full waves as in VillageSea.tres.</summary>
    [Export] public float Swell { get; set; } = 0.55f;

    private static readonly Color[] Colors = [new("ddd6c6"), new("b5523f"), new("4f7f8c"), new("e6dfcf"), new("c79a45")];
    // The four waves of RegularWater.gdshader: direction x and z, height, length.
    private static readonly Vector4[] Waves = [new(1f, 0.3f, 0.34f, 21f), new(0.4f, 1f, 0.2f, 12f), new(-0.7f, 0.6f, 0.08f, 7f), new(0.9f, -0.5f, 0.05f, 4.6f)];
    private readonly List<(Node3D Hull, Transform3D Still, Vector3 Middle)> _afloat = [];
    private double _time;

    public override void _Ready()
    {
        foreach (Vector3 top in Chimneys) AddSmoke(top);
        HangWashing();
        foreach (Node node in GetNode("Far").FindChildren("*", "MeshInstance3D", true, false))
        {
            var land = (MeshInstance3D)node;
            land.MaterialOverride = FarLook;
            land.CastShadow = GeometryInstance3D.ShadowCastingSetting.Off;
        }
        foreach (NodePath path in Boats)
            foreach (Node node in GetNode(path).FindChildren("*", "MeshInstance3D", true, false))
            {
                var hull = (MeshInstance3D)node;
                _afloat.Add((hull, hull.GlobalTransform, hull.GlobalTransform * hull.GetAabb().GetCenter()));
            }
    }

    public override void _Process(double delta)
    {
        _time += delta;
        foreach ((Node3D hull, Transform3D rest, Vector3 middle) in _afloat)
        {
            (float height, Vector2 slope) = Sea(new Vector2(middle.X, middle.Z));
            // A hull is longer than the small waves, so it follows them only in part.
            var tilt = new Basis(new Quaternion(Vector3.Up, new Vector3(-slope.X * 0.55f, 1f, -slope.Y * 0.55f).Normalized()));
            hull.GlobalTransform = new Transform3D(tilt * rest.Basis, middle + tilt * (rest.Origin - middle) + Vector3.Up * height * 0.7f);
        }
    }

    private (float, Vector2) Sea(Vector2 at)
    {
        float height = 0f;
        Vector2 slope = Vector2.Zero;
        foreach (Vector4 w in Waves)
        {
            Vector2 way = new Vector2(w.X, w.Y).Normalized();
            float k = Mathf.Tau / w.W;
            float phase = k * way.Dot(at) - Mathf.Sqrt(9.8f * k) * (float)_time * 0.7f;
            height += w.Z * Swell * Mathf.Sin(phase);
            slope += way * k * w.Z * Swell * Mathf.Cos(phase);
        }
        return (height, slope);
    }

    // The greybox's flat cards under the hook chain become cloth on the same lines.
    private void HangWashing()
    {
        int i = 0;
        var sheet = new PlaneMesh { Size = new Vector2(1.15f, 1.5f), SubdivideWidth = 10, SubdivideDepth = 10, Orientation = PlaneMesh.OrientationEnum.Z };
        foreach (Node node in GetNode("../Chain").GetChildren())
        {
            if (node is not CsgBox3D card || !card.Name.ToString().StartsWith("Wash")) continue;
            card.Visible = false;
            var cloth = new MeshInstance3D { Mesh = sheet, MaterialOverride = Cloth, Transform = card.Transform, ExtraCullMargin = 0.5f };
            AddChild(cloth);
            cloth.SetInstanceShaderParameter("cloth", Colors[i % Colors.Length]);
            cloth.SetInstanceShaderParameter("cut", new[] { 0, 1, 3, 2, 1, 0, 3 }[i % 7]);
            i++;
        }
    }

    private void AddSmoke(Vector3 top)
    {
        var fade = new Gradient { Offsets = [0f, 0.15f, 0.55f, 1f], Colors = [new(1, 1, 1, 0), new(1, 1, 1, 1), new(1, 1, 1, 0.5f), new(1, 1, 1, 0)] };
        var grow = new Curve { MaxValue = 1f };
        grow.AddPoint(new Vector2(0f, 0.34f));
        grow.AddPoint(new Vector2(1f, 1f));
        var puff = new GradientTexture2D
        {
            Width = 64, Height = 64, Fill = GradientTexture2D.FillEnum.Radial, FillFrom = new Vector2(0.5f, 0.5f), FillTo = new Vector2(0.98f, 0.5f),
            Gradient = new Gradient { Offsets = [0f, 0.55f, 1f], Colors = [Godot.Colors.White, new(1, 1, 1, 0.45f), new(1, 1, 1, 0)] },
        };
        var look = new StandardMaterial3D
        {
            Transparency = BaseMaterial3D.TransparencyEnum.Alpha, BillboardMode = BaseMaterial3D.BillboardModeEnum.Particles, BillboardKeepScale = true, ShadingMode = BaseMaterial3D.ShadingModeEnum.Unshaded,
            VertexColorUseAsAlbedo = true, AlbedoColor = SmokeColor, AlbedoTexture = puff, ProximityFadeEnabled = false,
        };
        Vector3 wind = new Vector3(Wind.X, 0f, Wind.Y).Normalized();
        AddChild(new GpuParticles3D
        {
            Position = top, Amount = 34, Lifetime = 6.0, Preprocess = 6.0, DrawPass1 = new QuadMesh { Size = Vector2.One * 2.3f, Material = look }, CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
            VisibilityAabb = new Aabb(new Vector3(-3, -1, -3), new Vector3(14, 10, 12)),
            ProcessMaterial = new ParticleProcessMaterial
            {
                Direction = Vector3.Up + wind * 0.25f, Spread = 7f, InitialVelocityMin = 0.7f, InitialVelocityMax = 1.0f, Gravity = wind * 0.32f, ScaleMin = 0.7f, ScaleMax = 1.1f,
                ScaleCurve = new CurveTexture { Curve = grow }, ColorRamp = new GradientTexture1D { Gradient = fade }, AngleMin = 0f, AngleMax = 360f,
            },
        });
    }
}
