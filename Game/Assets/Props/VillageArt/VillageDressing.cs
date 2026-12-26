using System.Collections.Generic;
using Godot;

/// <summary>
/// Houses and props laid over the greybox, in Village.tscn. Made by Tools/art/build_dressing.py.
/// Each thing wears the material in its "look". "box" gives a prop a plain solid box and "solid" its own shape, for models that have none.
/// "shade" lays a soft dark patch on the level floor under a prop, as wide as the prop itself.
/// A greybox part in Hides goes away altogether. One in HidesLook can no longer be seen, but he still stands on it.
/// </summary>
public partial class VillageDressing : Node3D
{
    [Export] public string[] Hides { get; set; } = [];
    [Export] public string[] HidesLook { get; set; } = [];

    /// <summary>The soft dark ground round the foot of each house, so that none looks pasted on. Null leaves it out.</summary>
    [Export] public Material FootShade { get; set; }
    [Export] public float FootReach { get; set; } = 1.3f;

    /// <summary>The same for a prop with "shade", on a level floor. Null leaves it out.</summary>
    [Export] public ShaderMaterial PropShade { get; set; }

    private const float FarFrom = 45f;
    private static readonly string[] Others = ["Metal", "Copy"];
    private readonly HashSet<ShaderMaterial> _looks = [];
    private bool _natural;

    public override void _Ready()
    {
        Node village = GetNode("..");
        foreach (string path in Hides) Hide(village.GetNode(path), true);
        foreach (string path in HidesLook) Hide(village.GetNode(path), false);
        foreach (Node node in GetChildren())
        {
            var thing = (Node3D)node;
            if (thing.HasMeta("look")) Wear(thing, thing.GetMeta("look").As<Material>(), thing);
            if (thing.HasMeta("shade") && PropShade != null) ShadeUnder(thing);
            if (thing.HasMeta("firm"))
            {
                MakeFirm(thing);
                _houses.Add(thing);
            }
            if (thing.HasMeta("solid")) MakeSolidAsSeen(thing);
            if (thing.HasMeta("box")) MakeSolid(thing, thing.GetMeta("box").AsAabb());
        }
    }

    private readonly List<Node3D> _houses = [];
    private bool _shaded;

    // After the first step, when the ground can be asked how high it is.
    public override void _PhysicsProcess(double delta)
    {
        if (_shaded) return;
        _shaded = true;
        if (FootShade == null) return;
        foreach (Node3D house in _houses) ShadeFoot(house);
    }

    private float? Land(Vector2 at)
    {
        var query = PhysicsRayQueryParameters3D.Create(new Vector3(at.X, 60f, at.Y), new Vector3(at.X, -3f, at.Y), 1);
        var past = new Godot.Collections.Array<Rid>();
        for (int i = 0; i < 12; i++)
        {
            query.Exclude = past;
            using Godot.Collections.Dictionary hit = GetWorld3D().DirectSpaceState.IntersectRay(query);
            if (hit.Count == 0) return null;
            string parent = hit["collider"].As<Node>().GetParent().Name;
            if (parent is "Land" or "Lanes") return ((Vector3)hit["normal"]).Y > 0.7f ? ((Vector3)hit["position"]).Y : null;
            past.Add((Rid)hit["rid"]);
        }
        return null;
    }

    // A thin sheet that lies on the ground: dark under the house, gone FootReach metres outside its foot.
    private void ShadeFoot(Node3D house)
    {
        var points = new List<Vector3>();
        foreach (Node node in house.FindChildren("*", "MeshInstance3D", true, false))
            if (node is MeshInstance3D mesh && !mesh.Name.ToString().EndsWith("Far"))
                foreach (Vector3 corner in mesh.Mesh.GetFaces()) points.Add(mesh.GlobalTransform * corner);
        if (points.Count == 0) return;
        if (Land(new Vector2(house.GlobalPosition.X, house.GlobalPosition.Z)) is not { } ground) return;
        var low = new List<Vector2>();
        foreach (Vector3 p in points)
            if (p.Y > ground - 0.6f && p.Y < ground + 0.5f) low.Add(new Vector2(p.X, p.Z));
        if (low.Count < 3) return;
        Vector2[] foot = Geometry2D.ConvexHull([.. low]);
        var room = new Rect2(foot[0], Vector2.Zero);
        foreach (Vector2 p in foot) room = room.Expand(p);
        room = room.Grow(FootReach);
        const float Cell = 0.45f;
        int across = Mathf.CeilToInt(room.Size.X / Cell), along = Mathf.CeilToInt(room.Size.Y / Cell);
        var heights = new float?[across + 1, along + 1];
        var dark = new float[across + 1, along + 1];
        Vector2 Spot(int i, int j) => room.Position + new Vector2(i, j) * Cell;
        for (int i = 0; i <= across; i++)
            for (int j = 0; j <= along; j++)
            {
                dark[i, j] = 1f - Mathf.SmoothStep(0f, FootReach, Outside(foot, Spot(i, j)));
                if (dark[i, j] > 0f || i > 0) heights[i, j] = Land(Spot(i, j));
            }
        var sheet = new SurfaceTool();
        sheet.Begin(Mesh.PrimitiveType.Triangles);
        int laid = 0;
        for (int i = 0; i < across; i++)
            for (int j = 0; j < along; j++)
            {
                (int, int)[] corners = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j), (i + 1, j + 1), (i, j + 1)];
                float least = float.MaxValue, most = float.MinValue, shade = 0f;
                bool open = false;
                foreach ((int a, int b) in corners)
                {
                    if (heights[a, b] is not { } h) { open = true; break; }
                    least = Mathf.Min(least, h);
                    most = Mathf.Max(most, h);
                    shade = Mathf.Max(shade, dark[a, b]);
                }
                if (open || most - least > 0.35f || shade <= 0f) continue; // Over a drop, or past the edge.
                foreach ((int a, int b) in corners)
                {
                    Vector2 at = Spot(a, b);
                    sheet.SetColor(new Color(1f, 1f, 1f, dark[a, b]));
                    sheet.SetNormal(Vector3.Up);
                    sheet.AddVertex(ToLocal(new Vector3(at.X, heights[a, b]!.Value + 0.05f, at.Y)));
                }
                laid++;
            }
        if (laid == 0) return;
        AddChild(new MeshInstance3D { Name = house.Name + "Foot", Mesh = sheet.Commit(), MaterialOverride = FootShade, CastShadow = GeometryInstance3D.ShadowCastingSetting.Off });
    }

    // One flat sheet under a prop. Its shader wants the prop's own size in metres.
    private void ShadeUnder(Node3D thing)
    {
        const float Spread = 0.45f, OffFloor = 0.02f;
        Transform3D own = new Transform3D(thing.Transform.Basis.Orthonormalized(), thing.Position);
        Aabb? room = null;
        foreach (Node node in thing.FindChildren("*", "MeshInstance3D", true, false))
        {
            var mesh = (MeshInstance3D)node;
            Aabb box = own.AffineInverse() * GlobalTransform.AffineInverse() * mesh.GlobalTransform * mesh.GetAabb();
            room = room?.Merge(box) ?? box;
        }
        if (room is not { } size) return;
        var look = (ShaderMaterial)PropShade.Duplicate();
        look.SetShaderParameter("half_size", new Vector2(size.Size.X, size.Size.Z) / 2f);
        var middle = new Vector3(size.GetCenter().X, OffFloor, size.GetCenter().Z);
        AddChild(new MeshInstance3D
        {
            Name = thing.Name + "Foot",
            Mesh = new PlaneMesh { Size = new Vector2(size.Size.X, size.Size.Z) + Vector2.One * 2f * Spread },
            Transform = own * new Transform3D(Basis.Identity, middle),
            MaterialOverride = look,
            CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
        });
    }

    private static float Outside(Vector2[] shape, Vector2 at)
    {
        if (Geometry2D.IsPointInPolygon(at, shape)) return 0f;
        float near = float.MaxValue;
        for (int i = 0; i + 1 < shape.Length; i++) near = Mathf.Min(near, at.DistanceTo(Geometry2D.GetClosestPointToSegment(at, shape[i], shape[i + 1])));
        return near;
    }

    private static void Hide(Node node, bool solidToo)
    {
        if (node is Node3D thing) thing.Visible = false;
        if (!solidToo) return;
        if (node is CsgShape3D shape) shape.UseCollision = false;
        foreach (Node child in node.GetChildren()) Hide(child, true);
    }

    // A part whose name ends in Metal or Copy, such as the company's plates on the yellow house, wears the look of that name.
    private void Wear(Node node, Material look, Node3D thing)
    {
        if (node is MeshInstance3D mesh)
        {
            string name = mesh.Name.ToString();
            Material worn = look;
            foreach (string other in Others)
                if (name.EndsWith(other) && thing.HasMeta(other.ToLower())) worn = thing.GetMeta(other.ToLower()).As<Material>();
            if (worn is ShaderMaterial shader) _looks.Add(shader);
            mesh.MaterialOverride = worn;
            // A light second model with a name ending in Far takes over at a distance.
            if (name.EndsWith("Far")) mesh.VisibilityRangeBegin = FarFrom;
            else if (thing.FindChild(name + "Far", true, false) != null) mesh.VisibilityRangeEnd = FarFrom;
        }
        foreach (Node child in node.GetChildren()) Wear(child, look, thing);
    }

    // A house is a wall, not loose dressing: what hangs under a body is never turned clear in front of the camera (SeeThrough.cs).
    private static void MakeFirm(Node3D thing)
    {
        var body = new StaticBody3D();
        thing.AddChild(body);
        foreach (Node node in thing.FindChildren("*", "MeshInstance3D", true, false)) node.Reparent(body);
    }

    // The model's own triangles, for a thing at its true size: a stretched body has no true shape.
    private void MakeSolidAsSeen(Node3D thing)
    {
        var body = new StaticBody3D();
        thing.AddChild(body);
        foreach (Node node in thing.FindChildren("*", "MeshInstance3D", true, false))
        {
            var mesh = (MeshInstance3D)node;
            Vector3[] faces = mesh.Mesh.GetFaces();
            for (int i = 0; i < faces.Length; i++) faces[i] = thing.ToLocal(mesh.GlobalTransform * faces[i]);
            body.AddChild(new CollisionShape3D { Shape = new ConcavePolygonShape3D { Data = faces, BackfaceCollision = true } });
        }
    }

    // Beside it, not under it: a stretched body has no true shape.
    private void MakeSolid(Node3D thing, Aabb box)
    {
        Vector3 size = thing.Transform.Basis.Scale;
        var body = new StaticBody3D { Transform = new Transform3D(thing.Transform.Basis.Orthonormalized(), thing.Position) };
        body.AddChild(new CollisionShape3D { Shape = new BoxShape3D { Size = box.Size * size }, Position = box.GetCenter() * size });
        AddChild(body);
    }

    public override void _Process(double delta)
    {
        if (GetNodeOrNull("../Ground") is not VillageArt art || art.IsNatural == _natural) return;
        _natural = art.IsNatural;
        foreach (ShaderMaterial look in _looks) look.SetShaderParameter("natural", _natural ? 1f : 0f);
    }
}
