using System.Collections.Generic;
using Godot;

/// <summary>
/// Grass clumps and flowers on the village's land, always the same ones for the same seed. Where they grow and how high the ground is there
/// comes from Village_Grow, made by Tools/art/village_ground.py: red is grass, green is flowers, blue and alpha are the height.
/// The land is split into squares. Distant squares draw only the plants still visible after VillagePlant.gdshader fades them.
/// </summary>
public partial class VillageGrowth : Node3D
{
    [Export] public Image Grow { get; set; }
    /// <summary>The picture's north-west corner in the world and the metres it covers.</summary>
    [Export] public Vector2 MapCorner { get; set; } = new(-74f, -72f);
    [Export] public Vector2 MapSize { get; set; } = new(172f, 142f);
    [Export] public int Seed { get; set; } = 1949;
    /// <summary>Clumps on a square metre where it grows thickest.</summary>
    [Export(PropertyHint.Range, "0,20,0.5")] public float GrassDensity { get; set; } = 14f;
    /// <summary>Groups of flowers in all.</summary>
    [Export(PropertyHint.Range, "0,1000,1")] public int FlowerGroups { get; set; } = 330;
    [Export(PropertyHint.Range, "1,20,1")] public int FlowersInGroup { get; set; } = 7;
    [Export] public float GroupSize { get; set; } = 0.75f;
    /// <summary>From this far from the camera on, there are fewer and fewer.</summary>
    [Export] public float ThinFrom { get; set; } = 32f;
    [Export] public float ThinTo { get; set; } = 56f;
    [Export] public float Square { get; set; } = 12f;
    [Export] public PackedScene[] Clumps { get; set; } = [];
    /// <summary>The same clumps with fewer triangles, in the same order. Used beyond FarFrom metres.</summary>
    [Export] public PackedScene[] FarClumps { get; set; } = [];
    [Export] public float FarFrom { get; set; } = 13f;
    [Export] public Material GrassLook { get; set; }
    [Export] public PackedScene[] Flowers { get; set; } = [];
    /// <summary>In the same order as Flowers.</summary>
    [Export] public Material[] FlowerLooks { get; set; } = [];

    /// <summary>How many plants there are, for checks.</summary>
    public int Count { get; private set; }
    /// <summary>Every plant's place in the world, for checks.</summary>
    public Vector3[] Places => [.. _places];

    private readonly record struct Plant(Transform3D Stand, float Last, float Tone);
    private readonly List<Vector3> _places = [];
    private readonly List<(MultiMeshInstance3D Thing, Aabb Room, float[] Last, Mesh Near, Mesh Far)> _squares = [];
    private readonly RandomNumberGenerator _random = new();

    public override void _EnterTree()
    {
        if (Count > 0)
            return;
        _random.Seed = (ulong)Seed;
        var plants = new Dictionary<(int Kind, int X, int Z), List<Plant>>();
        void Add(int kind, Vector2 at, float height)
        {
            var key = (kind, Mathf.FloorToInt(at.X / Square), Mathf.FloorToInt(at.Y / Square));
            if (!plants.TryGetValue(key, out List<Plant> list))
                plants[key] = list = [];
            Basis turned = new Basis(Vector3.Up, _random.Randf() * Mathf.Tau).Scaled(Vector3.One * _random.RandfRange(0.8f, 1.2f));
            list.Add(new Plant(new Transform3D(turned, new Vector3(at.X, height, at.Y)), _random.Randf(), _random.Randf()));
        }

        int tries = Mathf.RoundToInt(GrassDensity * MapSize.X * MapSize.Y);
        for (int i = 0; i < tries; i++)
        {
            Vector2 at = MapCorner + new Vector2(_random.Randf(), _random.Randf()) * MapSize;
            float chance = _random.Randf();
            Color here = Look(at);
            // The tall kind only where it grows thick: by walls and stones, not where he runs.
            if (chance < here.R)
                Add(here.R > 0.7f && chance < 0.3f ? 2 : i % 2, at, Height(here));
        }
        int made = 0;
        for (int i = 0; i < 400000 && made < FlowerGroups; i++)
        {
            Vector2 middle = MapCorner + new Vector2(_random.Randf(), _random.Randf()) * MapSize;
            if (_random.Randf() > Look(middle).G)
                continue;
            int kind = made++ % Flowers.Length; // One kind to a group, so that it reads as one patch of colour.
            for (int k = 0; k < FlowersInGroup; k++)
            {
                Vector2 at = middle + Vector2.FromAngle(_random.Randf() * Mathf.Tau) * Mathf.Sqrt(_random.Randf()) * GroupSize;
                Color here = Look(at);
                if (here.G > 0.1f)
                    Add(Clumps.Length + kind, at, Height(here));
            }
        }
        var shapes = new Mesh[Clumps.Length + Flowers.Length];
        for (int kind = 0; kind < shapes.Length; kind++)
        {
            shapes[kind] = ShapeOf(kind < Clumps.Length ? Clumps[kind] : Flowers[kind - Clumps.Length]);
        }
        foreach (var (key, list) in plants)
            Fill(key.Kind, shapes[key.Kind], key.Kind < FarClumps.Length ? ShapeOf(FarClumps[key.Kind]) : shapes[key.Kind], list);
    }

    private static Mesh ShapeOf(PackedScene model)
    {
        Node scene = model.Instantiate();
        Mesh shape = ((MeshInstance3D)scene.FindChildren("*", "MeshInstance3D", true, false)[0]).Mesh;
        scene.Free();
        return shape;
    }

    private Color Look(Vector2 at)
    {
        Vector2 spot = (at - MapCorner) / MapSize;
        return spot.X < 0f || spot.Y < 0f || spot.X >= 1f || spot.Y >= 1f ? new Color(0f, 0f, 0f, 0f)
            : Grow.GetPixel((int)(spot.X * Grow.GetWidth()), (int)(spot.Y * Grow.GetHeight()));
    }

    private static float Height(Color here) => (here.B * 65280f + here.A * 255f) / 65535f * 40f - 4f;

    private void Fill(int kind, Mesh shape, Mesh far, List<Plant> list)
    {
        list.Sort((a, b) => a.Last.CompareTo(b.Last)); // The first ones stay longest, so a far square draws only the start of its list.
        var many = new MultiMesh { TransformFormat = MultiMesh.TransformFormatEnum.Transform3D, UseCustomData = true, Mesh = shape, InstanceCount = list.Count };
        var last = new float[list.Count];
        Aabb room = new(list[0].Stand.Origin, Vector3.Zero);
        for (int i = 0; i < list.Count; i++)
        {
            many.SetInstanceTransform(i, list[i].Stand);
            many.SetInstanceCustomData(i, new Color(list[i].Last, list[i].Tone, ThinFrom, ThinTo));
            last[i] = list[i].Last;
            room = room.Expand(list[i].Stand.Origin);
            _places.Add(list[i].Stand.Origin);
        }
        var thing = new MultiMeshInstance3D
        {
            Name = $"{(kind < Clumps.Length ? "Grass" : "Flowers")}{kind + 1}_{_squares.Count}", Multimesh = many,
            MaterialOverride = kind < Clumps.Length ? GrassLook : FlowerLooks[kind - Clumps.Length], CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
        };
        AddChild(thing);
        _squares.Add((thing, room, last, shape, far));
        Count += list.Count;
    }

    // Changing the terrain must also move the original near and distant plants.
    // Recompute from the unmodified growth map so repeated O toggles never drift.
    public void FitBanks(float[] heights)
    {
        int width = Grow.GetWidth(), depth = Grow.GetHeight();
        int index = 0;
        for (int batch = 0; batch < _squares.Count; batch++)
        {
            var (thing, _, last, near, far) = _squares[batch];
            MultiMesh mesh = thing.Multimesh;
            Aabb room = default;
            for (int i = 0; i < last.Length; i++, index++)
            {
                Vector3 p = _places[index];
                Vector2 at = new(p.X, p.Z);
                Vector2 pixel = (at - MapCorner) / MapSize * new Vector2(width, depth);
                p.Y = Height(Look(at));
                if (heights.Length > 0)
                {
                    pixel -= new Vector2(.5f, .5f);
                    int x = Mathf.Clamp((int)pixel.X, 0, width - 2);
                    int z = Mathf.Clamp((int)pixel.Y, 0, depth - 2);
                    int k = z * width + x;
                    p.Y += Mathf.Lerp(Mathf.Lerp(heights[k], heights[k + 1], pixel.X - x),
                        Mathf.Lerp(heights[k + width], heights[k + width + 1], pixel.X - x), pixel.Y - z);
                }
                var transform = mesh.GetInstanceTransform(i);
                transform.Origin = p;
                mesh.SetInstanceTransform(i, transform);
                room = i == 0 ? new Aabb(p, Vector3.Zero) : room.Expand(p);
                _places[index] = p;
            }
            _squares[batch] = (thing, room, last, near, far);
        }
    }

    public override void _Process(double delta)
    {
        if (GetViewport().GetCamera3D() is not Camera3D camera)
            return;
        Vector3 eye = camera.GlobalPosition;
        foreach (var (thing, room, last, near, far) in _squares)
        {
            float away = eye.DistanceTo(eye.Clamp(room.Position, room.End));
            // The same sum as in the shader: a plant is gone once this falls under its number.
            float left = (1f - Mathf.SmoothStep(ThinFrom, ThinTo, away)) * 1.30f;
            bool any = left > 0f && last[0] < left;
            thing.Visible = any;
            if (!any)
                continue;
            Mesh shape = away > FarFrom ? far : near;
            if (thing.Multimesh.Mesh != shape)
                thing.Multimesh.Mesh = shape;
            int count = System.Array.BinarySearch(last, left);
            count = count < 0 ? ~count : count;
            if (thing.Multimesh.VisibleInstanceCount != count)
                thing.Multimesh.VisibleInstanceCount = count;
        }
    }
}
