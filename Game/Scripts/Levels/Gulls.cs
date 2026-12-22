using Godot;

/// <summary>A few gulls gliding round this node, flapping now and then. To look at only.</summary>
public partial class Gulls : Node3D
{
    [Export] public int Count = 7;
    [Export] public float Radius = 34f;
    [Export] public float Spread = 9f;
    [Export] public float Speed = 7f;
    [Export] public float WingSpan = 3.4f;

    private readonly record struct Gull(Node3D Body, Node3D Left, Node3D Right, float Radius, float Height, float Phase, float Way);
    private Gull[] _gulls;
    private double _time;

    public override void _Ready()
    {
        var random = new RandomNumberGenerator { Seed = 11 };
        var white = new StandardMaterial3D { AlbedoColor = new Color(0.9f, 0.92f, 0.95f), CullMode = BaseMaterial3D.CullModeEnum.Disabled };
        var body = new CapsuleMesh { Radius = WingSpan * 0.05f, Height = WingSpan * 0.42f, RadialSegments = 6, Rings = 2, Material = white };
        ArrayMesh wing = WingMesh(white);
        _gulls = new Gull[Count];
        for (int i = 0; i < Count; i++)
        {
            var bird = new Node3D();
            AddChild(bird);
            bird.AddChild(new MeshInstance3D { Mesh = body, Rotation = new Vector3(Mathf.Pi / 2f, 0, 0) });
            var left = new MeshInstance3D { Mesh = wing };
            var right = new MeshInstance3D { Mesh = wing, Scale = new Vector3(-1, 1, 1) };
            var leftHinge = new Node3D();
            var rightHinge = new Node3D();
            leftHinge.AddChild(left);
            rightHinge.AddChild(right);
            bird.AddChild(leftHinge);
            bird.AddChild(rightHinge);
            _gulls[i] = new Gull(bird, leftHinge, rightHinge, Radius + random.RandfRange(-Spread, Spread),
                random.RandfRange(-Spread, Spread) * 0.6f, random.RandfRange(0, Mathf.Tau), random.Randf() < 0.7f ? 1f : -1f);
        }
    }

    public override void _Process(double delta)
    {
        _time += delta;
        foreach (Gull gull in _gulls)
        {
            float angle = gull.Phase + (float)_time * Speed / gull.Radius * gull.Way;
            float bob = Mathf.Sin((float)_time * 0.5f + gull.Phase * 3f);
            gull.Body.Position = new Vector3(Mathf.Cos(angle) * gull.Radius, gull.Height + bob * 1.5f, Mathf.Sin(angle) * gull.Radius);
            gull.Body.Rotation = new Vector3(0, -angle + (gull.Way > 0 ? 0f : Mathf.Pi), 0);
            // Bursts of flapping between long glides, banked into the turn.
            float effort = Mathf.SmoothStep(0.2f, 0.7f, Mathf.Sin((float)_time * 0.8f + gull.Phase * 5f));
            float flap = 0.18f + effort * 0.55f * Mathf.Sin((float)_time * 11f + gull.Phase);
            gull.Left.Rotation = new Vector3(0, 0, -flap - 0.22f * gull.Way);
            gull.Right.Rotation = new Vector3(0, 0, flap - 0.22f * gull.Way);
        }
    }

    // One wing out along -x: broad at the root, swept back to a point.
    private ArrayMesh WingMesh(Material material)
    {
        float s = WingSpan * 0.5f;
        Vector3[] points = [new(0, 0, -0.16f * s), new(0, 0, 0.2f * s), new(-0.5f * s, 0.1f * s, -0.24f * s), new(-0.5f * s, 0.1f * s, 0.08f * s), new(-s, 0, 0.18f * s)];
        var tool = new SurfaceTool();
        tool.Begin(Mesh.PrimitiveType.Triangles);
        tool.SetMaterial(material);
        foreach (int i in new[] { 0, 1, 2, 2, 1, 3, 2, 3, 4 })
            tool.AddVertex(points[i]);
        tool.GenerateNormals();
        return tool.Commit();
    }
}
