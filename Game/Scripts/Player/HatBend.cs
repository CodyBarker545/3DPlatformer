using Godot;

/// <summary>
/// How his rubber hat bends: four parts of the brim that flap, and a crown that squashes. The bends are added to the hat's
/// mesh as blend shapes when he first appears, so its outline, edge light, hit flash and shadow all bend with it.
/// The same rules move the ends of the chin strap. Everything is in the rest pose of the model.
/// </summary>
public readonly record struct HatBend(float Back, float Front, float Left, float Right, float Squash)
{
    public const int Count = 5;
    private static readonly string[] Names = ["FlapBack", "FlapFront", "FlapLeft", "FlapRight", "Squash"];
    private const string Made = "bending_hat";
    private const float FullFlap = 1.15f; // Radians the edge of the brim turns up at 1.
    private const float Stretch = 1.12f;  // Rubber gives a little at the edge.
    private const float CrownFoot = 1.02f, CrownTop = 1.2f;

    public bool IsFlat => this == default;

    private float Part(int shape) => shape switch { 0 => Back, 1 => Front, 2 => Left, 3 => Right, _ => Squash };

    /// <summary>Where a point of the hat ends up.</summary>
    public Vector3 Move(Vector3 point)
    {
        Vector3 moved = point;
        for (int shape = 0; shape < Count; shape++)
            if (Part(shape) is var amount and not 0f)
                moved += (Shape(shape, point) - point) * amount;
        return moved;
    }

    public void Show(MeshInstance3D hat)
    {
        for (int shape = 0; shape < Count; shape++)
            hat.SetBlendShapeValue(shape, Part(shape));
    }

    /// <summary>Gives the hat a mesh that can bend. At rest it is the same hat.</summary>
    public static void Prepare(MeshInstance3D hat)
    {
        if (hat.Mesh is ArrayMesh { BlendShapeMode: Mesh.BlendShapeMode.Normalized } mesh && mesh.GetBlendShapeCount() == Count)
            return;
        // Kept with the mesh it was made from, so the next frog doesn't build it again.
        if (!hat.Mesh.HasMeta(Made))
            hat.Mesh.SetMeta(Made, Bending(hat.Mesh));
        hat.Mesh = (ArrayMesh)hat.Mesh.GetMeta(Made);
    }

    private static ArrayMesh Bending(Mesh from)
    {
        var mesh = new ArrayMesh { BlendShapeMode = Mesh.BlendShapeMode.Normalized, ResourceName = "Bending hat" };
        foreach (string name in Names)
            mesh.AddBlendShape(name);
        for (int surface = 0; surface < from.GetSurfaceCount(); surface++)
        {
            Godot.Collections.Array data = from.SurfaceGetArrays(surface);
            Vector3[] points = data[(int)Mesh.ArrayType.Vertex].AsVector3Array(), normals = data[(int)Mesh.ArrayType.Normal].AsVector3Array();
            float[] tangents = data[(int)Mesh.ArrayType.Tangent].AsFloat32Array();
            var shapes = new Godot.Collections.Array<Godot.Collections.Array>();
            for (int shape = 0; shape < Count; shape++)
                shapes.Add(Bent(shape, points, normals, tangents));
            mesh.AddSurfaceFromArrays(Mesh.PrimitiveType.Triangles, data, shapes);
            mesh.SurfaceSetMaterial(surface, from.SurfaceGetMaterial(surface));
        }
        return mesh;
    }

    private static Godot.Collections.Array Bent(int shape, Vector3[] points, Vector3[] normals, float[] tangents)
    {
        var at = new Vector3[points.Length];
        var facing = new Vector3[points.Length];
        var along = (float[])tangents.Clone();
        for (int i = 0; i < points.Length; i++)
        {
            at[i] = Shape(shape, points[i]);
            // Two short steps along the surface, bent, still span it.
            Vector3 normal = normals[i], one = normal.Cross(Mathf.Abs(normal.Y) < 0.9f ? Vector3.Up : Vector3.Right).Normalized(), two = normal.Cross(one);
            facing[i] = Step(points[i], one).Cross(Step(points[i], two)).Normalized();
            if (tangents.Length != points.Length * 4)
                continue;
            Vector3 bent = Step(points[i], new Vector3(tangents[i * 4], tangents[i * 4 + 1], tangents[i * 4 + 2])).Normalized();
            (along[i * 4], along[i * 4 + 1], along[i * 4 + 2]) = (bent.X, bent.Y, bent.Z);
        }
        var data = new Godot.Collections.Array();
        data.Resize((int)Mesh.ArrayType.Max);
        data[(int)Mesh.ArrayType.Vertex] = at;
        data[(int)Mesh.ArrayType.Normal] = facing;
        if (tangents.Length == points.Length * 4)
            data[(int)Mesh.ArrayType.Tangent] = along;
        return data;

        Vector3 Step(Vector3 point, Vector3 way) => Shape(shape, point + way * 0.002f) - Shape(shape, point - way * 0.002f);
    }

    // One bend at its full strength.
    private static Vector3 Shape(int shape, Vector3 point)
    {
        float out_ = new Vector2(point.X, point.Z).Length();
        if (out_ < 0.001f)
            return shape == 4 ? Pressed(point) : point;
        float ahead = point.Z / out_, aside = point.X / out_;
        if (shape == 4)
            return Pressed(point);
        // Its share of the brim. All four together turn up the whole brim evenly.
        float share = shape switch { 0 => Lobe(-ahead), 1 => Lobe(ahead), 2 => Lobe(aside), _ => Lobe(-aside) };
        if (share <= 0f)
            return point;
        // Where the brim leaves the crown, and its edge: narrow in front, long behind.
        float front = Lobe(ahead), back = Lobe(-ahead), side = 1f - front - back;
        float foot = 0.15f * front + 0.19f * back + 0.18f * side, edge = 0.22f * front + 0.285f * back + 0.27f * side;
        float seam = 1.08f * front + 1.0f * back + 1.04f * side;
        if (out_ <= foot)
            return point;
        float far = Mathf.SmoothStep(foot, edge, out_), turn = FullFlap * share * far, stretch = Mathf.Lerp(1f, Stretch, share * far);
        float along = (out_ - foot) * stretch, high = point.Y - seam;
        // Only the brim turns. The foot of the crown above it stays.
        float brim = 1f - Mathf.SmoothStep(seam + 0.02f, seam + 0.07f, point.Y);
        turn *= brim;
        float reach = foot + along * Mathf.Cos(turn) - high * Mathf.Sin(turn), height = seam + along * Mathf.Sin(turn) + high * Mathf.Cos(turn);
        return new Vector3(aside * reach, height, ahead * reach);
    }

    private static float Lobe(float toward) => toward <= 0f ? 0f : toward * toward;

    private static Vector3 Pressed(Vector3 point)
    {
        float up = Mathf.Clamp((point.Y - CrownFoot) / (CrownTop - CrownFoot), 0f, 1f);
        float wide = 1f + 0.22f * Mathf.Sin(up * Mathf.Pi) ;
        return new Vector3(point.X * wide, point.Y - 0.42f * (CrownTop - CrownFoot) * up * up * (3f - 2f * up), point.Z * wide);
    }
}
