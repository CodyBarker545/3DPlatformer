using System.Collections.Generic;
using Godot;

/// <summary>
/// Houses and props laid over the greybox, in Village.tscn. Made by Tools/art/build_dressing.py.
/// Each thing wears the material in its "look". "box" gives a prop a plain solid box and "solid" its own shape, for models that have none.
/// A greybox part in Hides goes away altogether. One in HidesLook can no longer be seen, but he still stands on it.
/// </summary>
public partial class VillageDressing : Node3D
{
    [Export] public string[] Hides { get; set; } = [];
    [Export] public string[] HidesLook { get; set; } = [];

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
            if (thing.HasMeta("firm")) MakeFirm(thing);
            if (thing.HasMeta("solid")) MakeSolidAsSeen(thing);
            if (thing.HasMeta("box")) MakeSolid(thing, thing.GetMeta("box").AsAabb());
        }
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

    // The model's own triangles, at their true size.
    private void MakeSolidAsSeen(Node3D thing)
    {
        var body = new StaticBody3D();
        AddChild(body);
        foreach (Node node in thing.FindChildren("*", "MeshInstance3D", true, false))
        {
            var mesh = (MeshInstance3D)node;
            Vector3[] faces = mesh.Mesh.GetFaces();
            for (int i = 0; i < faces.Length; i++) faces[i] = ToLocal(mesh.GlobalTransform * faces[i]);
            body.AddChild(new CollisionShape3D { Shape = new ConcavePolygonShape3D { Data = faces } });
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
