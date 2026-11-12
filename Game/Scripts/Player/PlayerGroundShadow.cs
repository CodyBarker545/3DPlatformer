using Godot;

/// <summary>Vertical ground-location cue for platforming; no movement or light dependence.</summary>
public partial class PlayerGroundShadow : Node3D
{
    [Export] public bool Enabled { get; set; } = true;
    [Export(PropertyHint.Range, "0.2,1.5,0.05")] public float Radius { get; set; } = .5f;
    [Export(PropertyHint.Range, "0,1,0.05")] public float Opacity { get; set; } = .65f;
    [Export(PropertyHint.Range, "1,60,1")] public float ProjectionDistance { get; set; } = 25;
    [Export(PropertyHint.Layers3DPhysics)] public uint GroundMask { get; set; } = 1;
    [Export(PropertyHint.Layers3DRender)] public uint ReceiverMask { get; set; } = 1;
    public bool HasGround { get; private set; }
    public Vector3 GroundPoint { get; private set; }
    public Vector3 GroundNormal { get; private set; } = Vector3.Up;
    public float HeightAboveGround { get; private set; }
    private Node3D _player;
    private Decal _projector;
    private readonly PhysicsRayQueryParameters3D _ray = new();
    private static GradientTexture2D _blobTexture;

    public override void _Ready()
    {
        ProcessPhysicsPriority = 20; // Follow the player's completed MoveAndSlide.
        _player = (Node3D)GetParent();
        var excluded = new Godot.Collections.Array<Rid>();
        ExcludePlayer(_player, excluded);
        _ray.Exclude = excluded;
        _ray.CollideWithAreas = false;
        _ray.CollideWithBodies = true;
        _blobTexture ??= CreateBlobTexture();
        _projector = new Decal
        {
            Name = "Projection", TopLevel = true, TextureAlbedo = _blobTexture,
            AlbedoMix = 1, UpperFade = 0, LowerFade = 0, NormalFade = .8f,
            DistanceFadeEnabled = false, Visible = false
        };
        AddChild(_projector);
    }

    public override void _PhysicsProcess(double delta)
    {
        HasGround = false;
        _projector.Visible = false;
        if (!Enabled) return;
        Vector3 feet = _player.GlobalPosition;
        _ray.From = feet + Vector3.Up * .25f;
        _ray.To = feet + Vector3.Down * Mathf.Max(1, ProjectionDistance);
        _ray.CollisionMask = GroundMask;
        var hit = GetWorld3D().DirectSpaceState.IntersectRay(_ray);
        if (hit.Count == 0) return;
        Vector3 normal = hit["normal"].AsVector3().Normalized();
        if (normal.Dot(Vector3.Up) < .35f) return;
        GroundPoint = hit["position"].AsVector3();
        GroundNormal = normal;
        HeightAboveGround = Mathf.Max(0, feet.Y - GroundPoint.Y);
        Vector3 tangent = (Vector3.Right - normal * normal.X).Normalized();
        Vector3 bitangent = tangent.Cross(normal).Normalized();
        _projector.GlobalTransform = new Transform3D(new Basis(tangent, normal, bitangent), GroundPoint + normal * .005f);
        float heightBlend = Mathf.Clamp(HeightAboveGround / 8, 0, 1);
        float diameter = Mathf.Max(.1f, Radius) * 2 * Mathf.Lerp(1, 1.25f, heightBlend);
        _projector.Size = new Vector3(diameter, .1f, diameter * .9f);
        _projector.Modulate = new Color(1, 1, 1, Mathf.Clamp(Opacity, 0, 1) * Mathf.Lerp(1, .7f, heightBlend));
        _projector.CullMask = ReceiverMask;
        _projector.Visible = HasGround = true;
    }

    private static void ExcludePlayer(Node node, Godot.Collections.Array<Rid> excluded)
    {
        if (node is CollisionObject3D collision) excluded.Add(collision.GetRid());
        foreach (Node child in node.GetChildren()) ExcludePlayer(child, excluded);
    }

    private static GradientTexture2D CreateBlobTexture() => new()
    {
        Width = 128, Height = 128, Fill = GradientTexture2D.FillEnum.Radial,
        FillFrom = new Vector2(.5f, .5f), FillTo = new Vector2(.5f, 1),
        Gradient = new Gradient
        {
            Offsets = new float[] { 0, .35f, .7f, 1 },
            Colors = new Color[] { new(0,0,0,1), new(0,0,0,.85f), new(0,0,0,.35f), new(0,0,0,0) }
        }
    };
}
