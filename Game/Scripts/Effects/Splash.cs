using Godot;

/// <summary>Spray and a spreading ring where something drops into the water. Frees itself.</summary>
public partial class Splash : Node3D
{
    private const float Life = 1.1f;

    public override void _Ready()
    {
        var spray = new CpuParticles3D
        {
            Amount = 48, OneShot = true, Explosiveness = 0.95f, Lifetime = Life, Direction = Vector3.Up, Spread = 28f,
            InitialVelocityMin = 4f, InitialVelocityMax = 9.5f, Gravity = Vector3.Down * 16f,
            ScaleAmountMin = 0.5f, ScaleAmountMax = 1.5f, EmissionShape = CpuParticles3D.EmissionShapeEnum.Sphere, EmissionSphereRadius = 0.5f,
            Mesh = new SphereMesh { Radius = 0.11f, Height = 0.22f, RadialSegments = 6, Rings = 3, Material = Foam() }
        };
        var shrink = new Curve();
        shrink.AddPoint(new Vector2(0f, 1f));
        shrink.AddPoint(new Vector2(1f, 0f));
        spray.ScaleAmountCurve = shrink;
        AddChild(spray);
        spray.Emitting = true;

        for (int i = 0; i < 2; i++)
        {
            StandardMaterial3D foam = Foam();
            var ring = new MeshInstance3D { Mesh = new TorusMesh { InnerRadius = 0.82f, OuterRadius = 1f, Rings = 28, RingSegments = 5, Material = foam } };
            ring.Scale = new Vector3(0.3f, 0.2f, 0.3f);
            AddChild(ring);
            Tween tween = ring.CreateTween().SetParallel().SetTrans(Tween.TransitionType.Quad).SetEase(Tween.EaseType.Out);
            tween.TweenProperty(ring, "scale", new Vector3(3.4f, 0.1f, 3.4f), Life * 0.85f).SetDelay(i * 0.18f);
            tween.TweenProperty(foam, "albedo_color:a", 0f, Life * 0.85f).SetDelay(i * 0.18f);
        }
        GetTree().CreateTimer(Life + 0.2f).Timeout += QueueFree;
    }

    private static StandardMaterial3D Foam() => new()
    {
        AlbedoColor = new Color(0.88f, 0.96f, 1f, 0.9f), Transparency = BaseMaterial3D.TransparencyEnum.Alpha,
        ShadingMode = BaseMaterial3D.ShadingModeEnum.Unshaded
    };
}
