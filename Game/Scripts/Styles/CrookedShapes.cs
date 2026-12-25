using System;
using System.Collections.Generic;
using Godot;

/// <summary>
/// Bends the wharf's buildings and props as the level loads; the editor shows them straight. 0 puts them back. In the style
/// test the art menu (F2) changes how far.
/// Every flat top he lands on stays where it was. Models he can touch directly get their solid shape bent the same way.
/// </summary>
public partial class CrookedShapes : Node
{
    /// <summary>How far the level is bent as it loads. The developer picked 1.</summary>
    [Export(PropertyHint.Range, "0,1.5,0.05")] public float StartAmount { get; set; } = 1f;
    /// <summary>The menu's ready-made steps. 1 is about as far as the storybook games go.</summary>
    [Export] public float[] Amounts { get; set; } = [0.5f, 1f];
    [Export] public string[] Titles { get; set; } = ["a little crooked", "very crooked"];

    [ExportGroup("Buildings")]
    /// <summary>Metres the top of the big shed leans over.</summary>
    [Export] public float ShedLean { get; set; } = 2f;
    /// <summary>Metres its lower floor bows out between the posts and the loft.</summary>
    [Export] public float ShedBow { get; set; } = 0.4f;
    /// <summary>Small, because the model is pinched already. 1.1 was too much for the developer.</summary>
    [Export] public float WheelhouseLean { get; set; } = 0.25f;
    /// <summary>How much of the wheelhouse model's own splayed walls is taken out. Its roof keeps its place.</summary>
    [Export(PropertyHint.Range, "0,1,0.05")] public float WheelhouseUpright { get; set; } = 0.75f;
    /// <summary>Lean of the far sheds, as a part of their height.</summary>
    [Export] public float FarLean { get; set; } = 0.2f;
    /// <summary>How much wider the far sheds are at the top than at the bottom.</summary>
    [Export] public float FarTopHeavy { get; set; } = 0.3f;

    [ExportGroup("Props")]
    /// <summary>How much narrower crates and tubs are at the foot.</summary>
    [Export] public float Taper { get; set; } = 0.16f;
    [Export] public float TwistDegrees { get; set; } = 5f;

    // The big shed's floors, in metres: top of the posts, and the loft he runs through.
    private const float Posts = 13f, Loft = 27f, Ridge = 42f;

    private readonly List<(MeshInstance3D Shape, Mesh Before)> _meshes = [];
    private readonly List<(CollisionShape3D Shape, Shape3D Before)> _solids = [];
    private readonly List<Resource> _made = [];
    private Node3D _level;

    /// <summary>0 is straight.</summary>
    public float Amount { get; private set; }

    public override void _Ready()
    {
        _level = GetParent<Node3D>();
        Bend(StartAmount);
    }

    public override void _ExitTree() => Straighten();

    public void Show(int index) => Bend(index == 0 ? 0f : Amounts[index - 1]);

    public void Bend(float amount)
    {
        Straighten();
        Amount = amount;
        if (amount <= 0f)
            return;
        BendBigShed(amount);
        BendWheelhouse(amount);
        BendFarSheds(amount);
        BendProps(amount);
    }

    private void Straighten()
    {
        foreach (var (shape, before) in _meshes)
            if (IsInstanceValid(shape))
                shape.Mesh = before;
        foreach (var (shape, before) in _solids)
            if (IsInstanceValid(shape))
                shape.Shape = before;
        foreach (Resource made in _made)
            made.Dispose();
        _meshes.Clear();
        _solids.Clear();
        _made.Clear();
    }

    private void BendBigShed(float amount)
    {
        Node shed = _level.GetNode("Shed");
        Aabb box = Bounds(shed.GetNode("Model"));
        // Bows between floors and leans above the loft, so both floors and the door stay where they are.
        Vector3 Bend(Vector3 at)
        {
            float x = at.Y < Posts ? -0.5f * ShedBow * Mathf.Sin(Mathf.Pi * Mathf.Clamp(at.Y / Posts, 0f, 1f))
                : at.Y < Loft ? ShedBow * Mathf.Sin(Mathf.Pi * (at.Y - Posts) / (Loft - Posts))
                : -ShedLean * Mathf.Pow((at.Y - Loft) / (Ridge - Loft), 1.5f);
            return at + new Vector3(x * amount, 0f, 0f);
        }
        foreach (string part in new[] { "Model", "Panes", "Skin", "CodModel", "PulleyModel" })
            BendAll(shed.GetNode(part), Bend);
        // Ropes, nets and flags tied to the shed go with it, and let go of the bend with distance.
        foreach (string part in new[] { "Ropes", "Nets", "Flags" })
            BendAll(_level.GetNode("Wharf/" + part), at =>
            {
                Vector3 near = at.Clamp(box.Position, box.End);
                return at.Lerp(Bend(at), 1f - Mathf.SmoothStep(0.5f, 14f, near.DistanceTo(at)));
            });
    }

    private void BendWheelhouse(float amount)
    {
        Node house = _level.GetNode("Boat/Model/Wheelhouse");
        Aabb box = Bounds(house);
        Vector3 Bend(Vector3 at)
        {
            Vector3 own = at - box.Position;
            float up = Mathf.Clamp(own.Y / box.Size.Y, 0f, 1.2f);
            // The walls are 9.1 m apart at the foot and 0.4 m more for every metre up. The roof slopes up to the right.
            float narrow = 9.1f / (9.1f + 0.4f * Mathf.Max(own.Y - 1.4f, 0f));
            float roof = Mathf.SmoothStep(-0.15f, 0.25f, own.Y - 6.75f - 0.17f * own.X);
            at.X += (box.Position.X + 6.4f - at.X) * (1f - narrow) * WheelhouseUpright * (1f - roof) * Mathf.Min(amount, 1f);
            return at + new Vector3(-WheelhouseLean * Mathf.Pow(up, 1.4f) * amount, 0f, 0f);
        }
        BendAll(house, Bend);
        BendAll(_level.GetNode("Boat/Panes"), Bend);
    }

    private void BendFarSheds(float amount)
    {
        Node shore = _level.GetNode("Shore");
        for (int number = 1; shore.HasNode($"FarShed{number}"); number++)
        {
            Aabb box = Bounds(shore.GetNode($"FarShed{number}"));
            Vector3 middle = box.GetCenter();
            float side = number % 2 == 0 ? 1f : -1f;
            Vector3 Bend(Vector3 at)
            {
                float up = Mathf.Clamp((at.Y - box.Position.Y) / box.Size.Y, 0f, 1f);
                float wide = 1f + FarTopHeavy * (up - 0.35f) * amount;
                float over = side * box.Size.Y * (FarLean * Mathf.Pow(up, 1.6f) - 0.05f * Mathf.Sin(Mathf.Pi * up)) * amount;
                float tilt = -side * (at.X - middle.X) * 0.12f * up * amount; // Window rows and roof lines run downhill.
                return new Vector3(middle.X + (at.X - middle.X) * wide + over, at.Y + tilt, middle.Z + (at.Z - middle.Z) * wide);
            }
            foreach (string part in new[] { "", "Skin", "Panes" })
                if (shore.HasNode($"FarShed{number}{part}"))
                    BendAll(shore.GetNode($"FarShed{number}{part}"), Bend);
        }
    }

    private void BendProps(float amount)
    {
        int count = 0;
        foreach (Node node in _level.FindChildren("*Model*", "Node3D", true, false))
        {
            string file = node.SceneFilePath.GetFile().GetBaseName();
            if (file is not ("FishBox" or "LobsterPot" or "Tub" or "Barrel" or "Boot" or "RopeCoil" or "MooringPost" or "Anchor"))
                continue;
            Aabb box = Bounds(node);
            Vector3 middle = box.GetCenter();
            float side = count++ % 2 == 0 ? 1f : -1f;
            // The boot's narrow leg and the coil are already far from straight.
            float taper = file switch { "Barrel" or "Boot" or "Anchor" => 0f, "RopeCoil" => -0.06f, "MooringPost" => 0.08f, _ => Taper };
            BendAll(node, at =>
            {
                float down = Mathf.Clamp((box.End.Y - at.Y) / box.Size.Y, 0f, 1f); // 0 at the top he lands on.
                float wide = 1f - taper * down * amount;
                float turn = Mathf.DegToRad(TwistDegrees) * side * down * amount;
                Vector3 out_ = (at - middle) * new Vector3(wide, 1f, wide);
                out_ = out_.Rotated(Vector3.Up, turn);
                float bow = side * 0.05f * Mathf.Min(box.Size.X, box.Size.Z) * Mathf.Sin(Mathf.Pi * down) * amount;
                return middle + out_ + new Vector3(bow, 0f, 0f);
            });
        }
        foreach (Node node in _level.GetNode("Lights").GetChildren())
            if (node is not Light3D && node.SceneFilePath != "")
            {
                Aabb box = Bounds(node);
                BendAll(node, at => at + new Vector3(0.16f * (at.Y - box.Position.Y) * amount, 0f, 0f));
            }
    }

    private static IEnumerable<MeshInstance3D> Shapes(Node node)
    {
        if (node is MeshInstance3D self)
            yield return self;
        foreach (Node child in node.FindChildren("*", "MeshInstance3D", true, false))
            yield return (MeshInstance3D)child;
    }

    private static Aabb Bounds(Node node)
    {
        Aabb? box = null;
        foreach (MeshInstance3D shape in Shapes(node))
        {
            Aabb own = shape.GlobalTransform * shape.GetAabb();
            box = box?.Merge(own) ?? own;
        }
        return box ?? default;
    }

    private void BendAll(Node node, Func<Vector3, Vector3> bend)
    {
        foreach (MeshInstance3D shape in Shapes(node))
        {
            if (shape.Mesh is not ArrayMesh from)
                continue;
            ArrayMesh bent = Bent(from, shape.GlobalTransform, bend);
            _made.Add(bent);
            _meshes.Add((shape, from));
            shape.Mesh = bent;
        }
        foreach (Node child in node.FindChildren("*", "CollisionShape3D", true, false))
        {
            var solid = (CollisionShape3D)child;
            if (solid.Shape is not ConcavePolygonShape3D from)
                continue;
            Transform3D world = solid.GlobalTransform, back = world.AffineInverse();
            Vector3[] faces = from.GetFaces();
            for (int i = 0; i < faces.Length; i++)
                faces[i] = back * bend(world * faces[i]);
            var bent = new ConcavePolygonShape3D { BackfaceCollision = from.BackfaceCollision };
            bent.SetFaces(faces);
            _made.Add(bent);
            _solids.Add((solid, from));
            solid.Shape = bent;
        }
    }

    private static ArrayMesh Bent(ArrayMesh from, Transform3D world, Func<Vector3, Vector3> bend)
    {
        const float step = 0.01f;
        Transform3D back = world.AffineInverse();
        Basis facing = world.Basis.Inverse().Transposed(), facingBack = world.Basis.Transposed();
        var made = new ArrayMesh();
        for (int s = 0; s < from.GetSurfaceCount(); s++)
        {
            using Godot.Collections.Array arrays = from.SurfaceGetArrays(s);
            Vector3[] points = arrays[(int)Mesh.ArrayType.Vertex].AsVector3Array();
            Vector3[] ways = arrays[(int)Mesh.ArrayType.Normal].AsVector3Array();
            for (int i = 0; i < points.Length; i++)
            {
                Vector3 at = world * points[i], to = bend(at);
                if (ways.Length > 0)
                {
                    // How the bend turns a tiny cube here says how it turns the light.
                    var turn = new Basis((bend(at + Vector3.Right * step) - to) / step, (bend(at + Vector3.Up * step) - to) / step, (bend(at + Vector3.Back * step) - to) / step);
                    ways[i] = (facingBack * (turn.Inverse().Transposed() * (facing * ways[i]))).Normalized();
                }
                points[i] = back * to;
            }
            arrays[(int)Mesh.ArrayType.Vertex] = points;
            if (ways.Length > 0)
                arrays[(int)Mesh.ArrayType.Normal] = ways;
            made.AddSurfaceFromArrays(from.SurfaceGetPrimitiveType(s), arrays);
            made.SurfaceSetMaterial(s, from.SurfaceGetMaterial(s));
            made.SurfaceSetName(s, from.SurfaceGetName(s));
        }
        return made;
    }
}
