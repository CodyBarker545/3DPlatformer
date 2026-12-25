using System.Collections.Generic;
using Godot;

/// <summary>
/// How his sweater hangs away from him: four sides of the hem that swing out, a billow, a hem that rides up or sags, a
/// twist, a belly that squashes, and four sides of slack in each sleeve. They are added to the sweater's own blend shapes
/// when he first appears, so its outline, edge light, hit flash and shadow follow whatever material it wears.
/// Everything is in the rest pose of the model, before the bones move it.
/// </summary>
public static class SweaterBend
{
    public enum Shape
    {
        HemBack, HemFront, HemLeft, HemRight, Billow, Ride, Twist, Belly,
        LeftUnder, LeftOver, LeftBack, LeftFront, RightUnder, RightOver, RightBack, RightFront,
    }

    public const int Count = 16;
    private const string Made = "swinging_sweater";
    private const float Middle = -0.025f; // Z of the middle of the hem.
    private const float HemTop = 0.63f, HemEnd = 0.36f; // The knit is snug above the first and hangs free at the second.

    private const int LiningPoints = 24;
    private const float LiningHeight = 0.44f;

    // Shoulder, elbow and wrist of his left sleeve. The right one is its mirror.
    private static readonly Vector3 Shoulder = new(0.171f, 0.682f, -0.0445f), Elbow = new(0.2707f, 0.567f, -0.0152f), Wrist = new(0.31f, 0.46f, 0.02f);

    /// <summary>Gives the sweater a mesh that can swing. Returns the number of its first new shape.</summary>
    public static int Prepare(MeshInstance3D sweater)
    {
        if (sweater.FindBlendShapeByName(nameof(Shape.HemBack)) is var there and >= 0)
            return there;
        if (!sweater.Mesh.HasMeta(Made))
            sweater.Mesh.SetMeta(Made, Swinging((ArrayMesh)sweater.Mesh, sweater.Skin));
        sweater.Mesh = (ArrayMesh)sweater.Mesh.GetMeta(Made);
        return sweater.FindBlendShapeByName(nameof(Shape.HemBack));
    }

    private static ArrayMesh Swinging(ArrayMesh from, Skin skin)
    {
        // The shapes it came with stay, with their own numbers.
        var mesh = new ArrayMesh { BlendShapeMode = Mesh.BlendShapeMode.Normalized, ResourceName = "Swinging sweater" };
        for (int shape = 0; shape < from.GetBlendShapeCount(); shape++)
            mesh.AddBlendShape(from.GetBlendShapeName(shape));
        for (int shape = 0; shape < Count; shape++)
            mesh.AddBlendShape(((Shape)shape).ToString());
        for (int surface = 0; surface < from.GetSurfaceCount(); surface++)
        {
            Godot.Collections.Array data = from.SurfaceGetArrays(surface);
            Godot.Collections.Array<Godot.Collections.Array> shapes = from.SurfaceGetBlendShapeArrays(surface);
            Line(data, shapes, Sleeves(data, skin));
            float[] sleeves = Sleeves(data, skin);
            for (int shape = 0; shape < Count; shape++)
                shapes.Add(Bent((Shape)shape, data, sleeves));
            mesh.AddSurfaceFromArrays(Mesh.PrimitiveType.Triangles, data, shapes);
            mesh.SurfaceSetMaterial(surface, from.SurfaceGetMaterial(surface));
        }
        return mesh;
    }

    // Closes the inside of the sweater with a sheet of wool a little above the hem. Without it, a hem that swings up shows
    // a black hole where his covered skin was left out. It hangs from a ring of the sweater's own points.
    private static void Line(Godot.Collections.Array data, Godot.Collections.Array<Godot.Collections.Array> fitted, float[] sleeves)
    {
        Vector3[] points = data[(int)Mesh.ArrayType.Vertex].AsVector3Array();
        int[] index = data[(int)Mesh.ArrayType.Index].AsInt32Array();
        var ring = new List<int>();
        for (int step = 0; step < LiningPoints; step++)
        {
            Vector2 way = Vector2.FromAngle(Mathf.Tau * step / LiningPoints);
            int best = -1;
            float least = float.MaxValue;
            for (int i = 0; i < points.Length; i++)
            {
                var out_ = new Vector2(points[i].X, points[i].Z - Middle);
                float off = Mathf.Abs(points[i].Y - LiningHeight) + Mathf.Abs(out_.AngleTo(way)) * 0.3f;
                if (Mathf.Abs(sleeves[i]) < 0.05f && off < least)
                    (best, least) = (i, off);
            }
            ring.Add(best);
        }
        // Which way round a triangle faces out, read from one that is there.
        Vector3 across = (points[index[1]] - points[index[0]]).Cross(points[index[2]] - points[index[0]]);
        bool turn = across.Dot(data[(int)Mesh.ArrayType.Normal].AsVector3Array()[index[0]]) < 0f;
        var faces = new List<int>(index);
        int middle = points.Length + LiningPoints;
        for (int step = 0; step < LiningPoints; step++)
        {
            int one = points.Length + step, two = points.Length + (step + 1) % LiningPoints;
            // As the angle grows from X toward Z, middle, one, two turns to face down.
            faces.AddRange(turn ? [middle, two, one] : [middle, one, two]);
        }
        Hem(data);
        data[(int)Mesh.ArrayType.Index] = faces.ToArray();
        foreach (Godot.Collections.Array shape in fitted)
            Hem(shape);

        // The ring's points again, facing down, and one in the middle of them.
        void Hem(Godot.Collections.Array arrays)
        {
            for (int kind = 0; kind < arrays.Count; kind++)
                switch (arrays[kind].VariantType)
                {
                    case Variant.Type.PackedVector3Array:
                        var places = new List<Vector3>(arrays[kind].AsVector3Array());
                        Vector3 sum = Vector3.Zero;
                        foreach (int i in ring)
                        {
                            places.Add(kind == (int)Mesh.ArrayType.Normal ? Vector3.Down : places[i]);
                            sum += places[^1];
                        }
                        places.Add(kind == (int)Mesh.ArrayType.Normal ? Vector3.Down : sum / ring.Count);
                        arrays[kind] = places.ToArray();
                        break;
                    case Variant.Type.PackedVector2Array:
                        arrays[kind] = More(arrays[kind].AsVector2Array());
                        break;
                    case Variant.Type.PackedColorArray:
                        arrays[kind] = More(arrays[kind].AsColorArray());
                        break;
                    case Variant.Type.PackedFloat32Array:
                        arrays[kind] = More(arrays[kind].AsFloat32Array());
                        break;
                    case Variant.Type.PackedInt32Array when kind != (int)Mesh.ArrayType.Index:
                        arrays[kind] = More(arrays[kind].AsInt32Array());
                        break;
                }
        }

        T[] More<T>(T[] all)
        {
            int per = all.Length / points.Length;
            var more = new List<T>(all);
            foreach (int i in ring)
                more.AddRange(all[(i * per)..((i + 1) * per)]);
            more.AddRange(all[(ring[0] * per)..((ring[0] + 1) * per)]);
            return [.. more];
        }
    }

    /// <summary>How much of each point belongs to a sleeve: 1 for his left, -1 for his right, 0 for the body.</summary>
    public static float[] Sleeves(Godot.Collections.Array data, Skin skin)
    {
        Vector3[] points = data[(int)Mesh.ArrayType.Vertex].AsVector3Array();
        int[] bones = data[(int)Mesh.ArrayType.Bones].AsInt32Array();
        float[] weights = data[(int)Mesh.ArrayType.Weights].AsFloat32Array();
        int per = bones.Length / points.Length;
        var side = new Dictionary<int, float>();
        for (int bind = 0; bind < skin.GetBindCount(); bind++)
        {
            string name = skin.GetBindName(bind).ToString();
            side[bind] = name.EndsWith("LeftArm") || name.EndsWith("LeftForeArm") ? 1f : name.EndsWith("RightArm") || name.EndsWith("RightForeArm") ? -1f : 0f;
        }
        var sleeves = new float[points.Length];
        for (int i = 0; i < points.Length * per; i++)
            sleeves[i / per] += side[bones[i]] * weights[i];
        return sleeves;
    }

    private static Godot.Collections.Array Bent(Shape shape, Godot.Collections.Array from, float[] sleeves)
    {
        Vector3[] points = from[(int)Mesh.ArrayType.Vertex].AsVector3Array(), normals = from[(int)Mesh.ArrayType.Normal].AsVector3Array();
        float[] tangents = from[(int)Mesh.ArrayType.Tangent].AsFloat32Array();
        var at = new Vector3[points.Length];
        var facing = new Vector3[points.Length];
        var along = (float[])tangents.Clone();
        for (int i = 0; i < points.Length; i++)
        {
            float sleeve = sleeves[i];
            at[i] = Move(shape, points[i], sleeve);
            Vector3 normal = normals[i], one = normal.Cross(Mathf.Abs(normal.Y) < 0.9f ? Vector3.Up : Vector3.Right).Normalized(), two = normal.Cross(one);
            facing[i] = Step(points[i], one).Cross(Step(points[i], two)).Normalized();
            if (tangents.Length != points.Length * 4)
                continue;
            Vector3 bent = Step(points[i], new Vector3(tangents[i * 4], tangents[i * 4 + 1], tangents[i * 4 + 2])).Normalized();
            (along[i * 4], along[i * 4 + 1], along[i * 4 + 2]) = (bent.X, bent.Y, bent.Z);

            Vector3 Step(Vector3 point, Vector3 way) => Move(shape, point + way * 0.002f, sleeve) - Move(shape, point - way * 0.002f, sleeve);
        }
        var data = new Godot.Collections.Array();
        data.Resize((int)Mesh.ArrayType.Max);
        data[(int)Mesh.ArrayType.Vertex] = at;
        data[(int)Mesh.ArrayType.Normal] = facing;
        if (tangents.Length == points.Length * 4)
            data[(int)Mesh.ArrayType.Tangent] = along;
        return data;
    }

    /// <summary>Where one shape at full strength puts a point.</summary>
    /// <param name="sleeve">How much of it is sleeve, from <see cref="Sleeves"/>.</param>
    public static Vector3 Move(Shape shape, Vector3 point, float sleeve) => shape >= Shape.LeftUnder
        ? Slack(shape, point, sleeve)
        : point + (Body(shape, point) - point) * (1f - Mathf.SmoothStep(0.1f, 0.6f, Mathf.Abs(sleeve)));

    private static Vector3 Body(Shape shape, Vector3 point)
    {
        var way = new Vector3(point.X, 0f, point.Z - Middle);
        float far = way.Length();
        if (far < 0.01f)
            return point;
        way /= far;
        float down = Mathf.Clamp((HemTop - point.Y) / (HemTop - HemEnd), 0f, 1.1f);
        float free = down * down * (3f - 2f * Mathf.Min(1f, down)); // Snug at the ribs, loose at the hem.
        switch (shape)
        {
            case Shape.Billow:
                // Full like a parachute in the middle, with the hem drawn in again so it never opens like a bell.
                return point + way * (0.1f * Mathf.Sin(Mathf.Pi * Mathf.Min(1.08f, down * 1.04f))) + Vector3.Up * (0.012f * free);
            case Shape.Ride:
                return point + Vector3.Up * (0.07f * free) + way * (0.02f * free);
            case Shape.Twist:
                return new Basis(Vector3.Up, 0.45f * free) * (point - Vector3.Back * Middle) + Vector3.Back * Middle;
            case Shape.Belly:
                float round = Mathf.Sin(Mathf.Pi * Mathf.Clamp((0.71f - point.Y) / 0.3f, 0f, 1f));
                return point + way * (0.035f * round) + Vector3.Down * (0.025f * round);
        }
        float toward = shape switch { Shape.HemBack => -way.Z, Shape.HemFront => way.Z, Shape.HemLeft => way.X, _ => -way.X };
        if (toward <= 0f)
            return point;
        // It turns up as it swings out, like a skirt.
        float share = toward * toward * free;
        return point + way * (0.12f * share) + Vector3.Up * (0.045f * share);
    }

    private static Vector3 Slack(Shape shape, Vector3 point, float sleeve)
    {
        bool left = shape < Shape.RightUnder;
        float own = Mathf.SmoothStep(0.35f, 0.95f, left ? sleeve : -sleeve);
        if (own <= 0f)
            return point;
        Vector3 at = left ? point : point with { X = -point.X };
        // Along the sleeve: 0 at the shoulder, 1 at the elbow, 2 at the wrist.
        float upper = Along(Shoulder, Elbow, at), lower = Along(Elbow, Wrist, at);
        bool below = lower > 0f;
        Vector3 axis = (below ? Wrist - Elbow : Elbow - Shoulder).Normalized();
        Vector3 on = below ? Elbow + (Wrist - Elbow) * lower : Shoulder + (Elbow - Shoulder) * upper;
        float place = below ? 1f + lower : upper;
        // The bag of the sleeve hangs from the elbow and the cuff has a little left.
        float loose = Mathf.SmoothStep(0.15f, 0.9f, place) * (1f - 0.35f * Mathf.SmoothStep(1.3f, 2f, place));
        Vector3 out_ = at - on, over = (Vector3.Up - axis * axis.Y).Normalized(), ahead = over.Cross(axis);
        if (ahead.Z < 0f)
            ahead = -ahead;
        out_ -= axis * out_.Dot(axis);
        if (out_.LengthSquared() < 0.00001f)
            return point;
        out_ = out_.Normalized();
        Vector3 way = ((int)shape - (int)(left ? Shape.LeftUnder : Shape.RightUnder)) switch { 0 => -over, 1 => over, 2 => -ahead, _ => ahead };
        float share = Mathf.Max(0f, out_.Dot(way));
        Vector3 moved = (way * 0.7f + out_ * 0.3f) * (0.055f * share * share * loose * own);
        return point + (left ? moved : moved with { X = -moved.X });
    }

    private static float Along(Vector3 from, Vector3 to, Vector3 at) =>
        Mathf.Clamp((at - from).Dot(to - from) / (to - from).LengthSquared(), 0f, 1f);

    /// <summary>His left arm's own directions in the rest pose, for turning a push into sleeve shapes. Under, over, back, front.</summary>
    public static (Vector3 Over, Vector3 Ahead) ArmWays(bool left)
    {
        Vector3 axis = (Wrist - Elbow).Normalized(), over = (Vector3.Up - axis * axis.Y).Normalized(), ahead = over.Cross(axis);
        if (ahead.Z < 0f)
            ahead = -ahead;
        return left ? (over, ahead) : (over with { X = -over.X }, ahead with { X = -ahead.X });
    }
}
