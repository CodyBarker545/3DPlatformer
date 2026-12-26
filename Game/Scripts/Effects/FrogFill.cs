using Godot;

/// <summary>
/// The frog's own light: soft, from beside the camera, and only on him. In the sun it is nearly off. In shade it comes up, so his
/// yellow hat and red sweater stay yellow and red. It casts no shadow and lights nothing else.
/// Give it the sun; it finds the player beside its parent, or take Player from another place.
/// </summary>
public partial class FrogFill : OmniLight3D
{
    /// <summary>The drawing layer only he is on, besides the usual one.</summary>
    public const uint FrogLayer = 1u << 19;

    [Export] public NodePath Player { get; set; } = "../../Player";
    [Export] public NodePath Sun { get; set; } = "../../Sun";
    /// <summary>Solid but unseen, so they throw no shade: the walls at the edge of the level.</summary>
    [Export] public NodePath[] Unseen { get; set; } = [];
    [Export(PropertyHint.Range, "0,3,0.05")] public float InSun { get; set; } = 0.15f;
    [Export(PropertyHint.Range, "0,5,0.05")] public float InShade { get; set; } = 1.3f;
    /// <summary>Seconds from one to the other.</summary>
    [Export(PropertyHint.Range, "0.05,2,0.05")] public float Fade { get; set; } = 0.35f;
    [Export] public float Beside { get; set; } = 2.6f;
    [Export] public float Above { get; set; } = 1.9f;

    /// <summary>0 in the sun, 1 in shade.</summary>
    public float Shade { get; private set; }

    private CharacterBody3D _player;
    private DirectionalLight3D _sun;
    private PhysicsRayQueryParameters3D _query;
    private float _want;

    public override void _Ready()
    {
        _player = GetNode<CharacterBody3D>(Player);
        _sun = GetNode<DirectionalLight3D>(Sun);
        LightCullMask = FrogLayer;
        ShadowEnabled = false;
        TopLevel = true;
        foreach (Node node in _player.FindChildren("*", "MeshInstance3D", true, false)) ((MeshInstance3D)node).Layers |= FrogLayer;
        _query = new PhysicsRayQueryParameters3D { CollisionMask = 1 };
        var skip = new Godot.Collections.Array<Rid> { _player.GetRid() };
        foreach (NodePath path in Unseen) skip.Add(GetNode<CollisionObject3D>(path).GetRid());
        _query.Exclude = skip;
    }

    public override void _PhysicsProcess(double delta)
    {
        // Two places on him, so that he does not flash on and off along an edge.
        _want = 0.5f * (Shaded(0.5f) + Shaded(1.3f));
    }

    private float Shaded(float up)
    {
        _query.From = _player.GlobalPosition + Vector3.Up * up;
        _query.To = _query.From + _sun.GlobalBasis.Z * 90f;
        using Godot.Collections.Dictionary hit = _player.GetWorld3D().DirectSpaceState.IntersectRay(_query);
        return hit.Count > 0 ? 1f : 0f;
    }

    public override void _Process(double delta)
    {
        Shade = Mathf.MoveToward(Shade, _want, (float)delta / Fade);
        LightEnergy = Mathf.Lerp(InSun, InShade, Mathf.SmoothStep(0f, 1f, Shade));
        if (GetViewport().GetCamera3D() is not { } camera) return;
        Vector3 middle = _player.GlobalPosition + Vector3.Up * 0.9f;
        Vector3 toCamera = camera.GlobalPosition - middle;
        toCamera.Y = 0f;
        GlobalPosition = middle + (toCamera.LengthSquared() > 0.01f ? toCamera.Normalized() * Beside : Vector3.Zero) + Vector3.Up * Above;
    }
}
