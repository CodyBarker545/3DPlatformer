using Godot;

/// <summary>A fish that a wave rolls up on the sand and takes back again. It flops there meanwhile. CaplinRun makes them and keeps the score.</summary>
public partial class RollingFish : StaticBody3D
{
    public enum Kind { Silver, Gold, Sculpin }

    public const float SwimTime = 1.8f;
    public const float RollTime = 0.8f;
    private const float SwimWay = 13f;
    private const float Afloat = 0.15f;
    private const float Lying = 0.45f;

    public Kind Is { get; private set; }
    public bool IsCaught { get; private set; }
    /// <summary>It lies on the sand.</summary>
    public bool IsAshore => !IsCaught && _age > SwimTime + RollTime && _age < SwimTime + RollTime + _stay;

    private Vector3 _edge, _inland;
    private float _deep, _stay, _sea, _age;
    private Node3D _look;
    private TongueGrapple _tongue;

    /// <summary>edge = where it crosses the water's edge. inland = the way up the sand, one long. deep = how far up it goes.</summary>
    public static RollingFish Make(Kind kind, Vector3 edge, Vector3 inland, float deep, float stay, float sea)
    {
        RollingFish fish = kind == Kind.Sculpin ? new RollingFish() : new Caplin();
        fish.Is = kind;
        fish._edge = edge;
        fish._inland = inland;
        fish._deep = deep;
        fish._stay = stay;
        fish._sea = sea;
        fish.CollisionLayer = 2;
        fish.CollisionMask = 0;
        fish.AddToGroup(TongueGrapple.SlickGroup);
        fish.AddChild(new CollisionShape3D { Shape = new SphereShape3D { Radius = 0.65f } });
        fish.AddChild(fish._look = Look(kind));
        fish._look.Rotation = new Vector3(0f, Mathf.Atan2(inland.X, inland.Z) + edge.X * 1.7f % 0.8f, 0f);
        fish.Position = fish.Way(0f);
        return fish;
    }

    public override void _PhysicsProcess(double delta)
    {
        if (IsCaught)
        {
            // Home with the tongue, into his mouth.
            GlobalPosition = _tongue.Tip;
            Scale = Vector3.One * Mathf.Max(0.3f, Scale.X - (float)delta * 5f);
            return;
        }
        _age += (float)delta;
        if (_age > SwimTime + RollTime * 2f + _stay)
        {
            QueueFree();
            return;
        }
        Position = Way(_age);
        bool rolls = _age > SwimTime && !IsAshore;
        _look.RotateObjectLocal(Vector3.Right, rolls ? (float)delta * 12f : 0f);
        if (IsAshore)
            _look.Rotation = _look.Rotation with { X = 0f, Z = Mathf.Sin(_age * 16f) * 0.22f };
    }

    public void Take(TongueGrapple tongue)
    {
        IsCaught = true;
        _tongue = tongue;
        CollisionLayer = 0;
        tongue.Connect(TongueGrapple.SignalName.Returned, Callable.From(QueueFree), (uint)ConnectFlags.OneShot);
    }

    private Vector3 Way(float age)
    {
        Vector3 afloat = _edge + Vector3.Up * (_sea + Afloat), ashore = _edge + _inland * _deep + Vector3.Up * Lying;
        if (age < SwimTime)
            return afloat - _inland * (1f + (SwimWay - 1f) * (1f - age / SwimTime));
        float t = (age - SwimTime) / RollTime;
        if (t > 1f && t < 1f + _stay / RollTime)
            return ashore + Vector3.Up * Mathf.Abs(Mathf.Sin(age * 8f)) * 0.25f;
        if (t > 1f)
            t = 1f - (t - 1f - _stay / RollTime);
        t = Mathf.Clamp(t, 0f, 1f);
        return (afloat - _inland).Lerp(ashore, t) + Vector3.Up * Mathf.Sin(t * Mathf.Pi) * 1.4f;
    }

    /// <summary>What a kind looks like, in simple shapes for now. The board with the rules shows the same ones.</summary>
    public static Node3D Look(Kind kind)
    {
        var look = new Node3D { Name = "Look" };
        Color color = kind switch { Kind.Silver => new Color("7fd0c8"), Kind.Gold => new Color("ffc928"), _ => new Color("8c2f1c") };
        var paint = new StandardMaterial3D { AlbedoColor = color, Roughness = 0.4f, EmissionEnabled = kind == Kind.Gold, Emission = color, EmissionEnergyMultiplier = 0.5f };
        var dark = new StandardMaterial3D { AlbedoColor = new Color("16131f") };
        void Add(Mesh mesh, Vector3 at, Vector3 turn, Material material) =>
            look.AddChild(new MeshInstance3D { Mesh = mesh, Position = at, Rotation = turn, MaterialOverride = material });
        if (kind == Kind.Sculpin)
        {
            Add(new SphereMesh { Radius = 0.5f, Height = 1f, RadialSegments = 10, Rings = 5 }, Vector3.Zero, Vector3.Zero, paint);
            for (int i = 0; i < 7; i++)
            {
                float a = i * Mathf.Tau / 7f;
                Add(new CylinderMesh { TopRadius = 0f, BottomRadius = 0.13f, Height = 0.5f, RadialSegments = 5 }, new Vector3(Mathf.Sin(a), Mathf.Cos(a), 0f) * 0.65f, new Vector3(0f, 0f, -a), paint);
            }
        }
        else
        {
            Add(new CapsuleMesh { Radius = 0.24f, Height = 1.3f, RadialSegments = 8, Rings = 3 }, Vector3.Zero, new Vector3(0f, 0f, Mathf.Pi / 2f), paint);
            Add(new PrismMesh { Size = new Vector3(0.6f, 0.45f, 0.1f) }, new Vector3(-0.8f, 0f, 0f), new Vector3(0f, 0f, -Mathf.Pi / 2f), paint);
        }
        foreach (float side in new[] { -1f, 1f })
            Add(new SphereMesh { Radius = 0.08f, Height = 0.16f, RadialSegments = 6, Rings = 3 }, new Vector3(0.42f, 0.12f, side * (kind == Kind.Sculpin ? 0.28f : 0.19f)), Vector3.Zero, dark);
        return look;
    }
}
