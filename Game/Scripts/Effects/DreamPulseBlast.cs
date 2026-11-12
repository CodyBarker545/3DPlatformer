using Godot;

/// <summary>One source-anchored dream pulse following character facing. Local -Z is forward.</summary>
public partial class DreamPulseBlast : Node3D
{
    [Export(PropertyHint.Range, "1,12,0.1")] public float Range { get; set; } = 5f;
    [Export(PropertyHint.Range, "5,45,1")] public float ConeHalfAngle { get; set; } = 25f;
    [Export(PropertyHint.Range, "0.1,0.5,0.01")] public float ExpansionDuration { get; set; } = .25f;
    [Export(PropertyHint.Range, "0.1,0.6,0.01")] public float FadeDuration { get; set; } = .25f;
    [Export] public Color EnergyColor { get; set; } = new(.08f, 1f, .3f);
    [Export] public Color CoreColor { get; set; } = new(.25f, 1f, .18f);
    [Export(PropertyHint.Range, "0,1,0.01")] public float Opacity { get; set; } = .5f;
    [Export(PropertyHint.Range, "0,32,1")] public int SparkCount { get; set; } = 12;
    public float CurrentReach { get; private set; }
    public double Age { get; private set; }
    public Transform3D ShotTransform { get; private set; }
    private MeshInstance3D _outer;
    private MeshInstance3D _core;
    private ShaderMaterial _outerMaterial;
    private ShaderMaterial _coreMaterial;
    private static ArrayMesh _volume;
    private Node3D _source;
    private Node3D _facing;
    private Skeleton3D _skeleton;
    private Basis _launchFacing;
    private DreamPulseHitbox _hitbox;
    private bool _launched;

    public override void _Ready()
    {
        AddToGroup("dream_pulse_blasts");
        _volume ??= CreateVolume();
        _outer = GetNode<MeshInstance3D>("Outer");
        _core = GetNode<MeshInstance3D>("Core");
        _hitbox = GetNode<DreamPulseHitbox>("Hitbox");
        _outer.Mesh = _core.Mesh = _volume;
        _outerMaterial = (ShaderMaterial)_outer.MaterialOverride.Duplicate();
        _coreMaterial = (ShaderMaterial)_core.MaterialOverride.Duplicate();
        _outer.MaterialOverride = _outerMaterial;
        _core.MaterialOverride = _coreMaterial;
        _outerMaterial.SetShaderParameter("energy_color", EnergyColor);
        _coreMaterial.SetShaderParameter("energy_color", CoreColor);
        _outerMaterial.SetShaderParameter("opacity", Opacity);
        _coreMaterial.SetShaderParameter("opacity", Mathf.Min(Opacity + .15f, .8f));
        UpdateVolume();
    }

    public void Launch(Transform3D origin, Node3D source = null, Node3D facing = null, Skeleton3D skeleton = null, Node shooter = null)
    {
        TopLevel = true;
        GlobalTransform = new Transform3D(origin.Basis.Orthonormalized(), origin.Origin);
        ShotTransform = GlobalTransform;
        _launched = true;
        _hitbox.Begin(shooter);
        _source = source;
        _facing = facing;
        _skeleton = skeleton;
        _launchFacing = GodotObject.IsInstanceValid(facing) ? facing.GlobalBasis.Orthonormalized() : Basis.Identity;
        if (GodotObject.IsInstanceValid(_skeleton)) _skeleton.SkeletonUpdated += FollowSource;
        GetNode<GpuParticles3D>("Sparks").Amount = Mathf.Clamp(SparkCount, 1, 32);
        GetNode<GpuParticles3D>("Sparks").Emitting = SparkCount > 0;
        GetNode<GpuParticles3D>("Wisps").Emitting = SparkCount > 0;
    }

    public override void _Process(double delta)
    {
        FollowSource();
    }

    public override void _PhysicsProcess(double delta)
    {
        if (!_launched) return;
        FollowSource();
        Age += delta;
        if (Age >= ExpansionDuration + FadeDuration + .15f)
        {
            QueueFree();
            return;
        }
        UpdateVolume();
        _hitbox.Evaluate(this);
    }

    private void FollowSource()
    {
        if (!GodotObject.IsInstanceValid(_source)) return;
        // Follow the emission source and character turns, retaining launch pitch.
        // Recovery poses must not redirect the active pulse into the ground.
        Basis rotation = GodotObject.IsInstanceValid(_facing)
            ? _facing.GlobalBasis.Orthonormalized() * _launchFacing.Inverse() * ShotTransform.Basis
            : ShotTransform.Basis;
        GlobalTransform = new Transform3D(rotation, _source.GlobalPosition);
    }

    public override void _ExitTree()
    {
        if (GodotObject.IsInstanceValid(_skeleton)) _skeleton.SkeletonUpdated -= FollowSource;
    }

    private void UpdateVolume()
    {
        CurrentReach = DreamPulseCone.Reach(Range, Age, ExpansionDuration);
        float radius = CurrentReach * Mathf.Tan(Mathf.DegToRad(ConeHalfAngle));
        _outer.Scale = new Vector3(radius, radius, CurrentReach);
        _core.Scale = new Vector3(radius * .5f, radius * .5f, CurrentReach * .97f);
        float fade = Mathf.Clamp(((float)Age - ExpansionDuration) / Mathf.Max(FadeDuration, .01f), 0, 1);
        foreach (var material in new[] { _outerMaterial, _coreMaterial })
        {
            material.SetShaderParameter("pulse_age", (float)Age);
            material.SetShaderParameter("fade", fade);
        }
    }

    private static ArrayMesh CreateVolume()
    {
        const int rings = 18, sides = 32;
        var surface = new SurfaceTool();
        surface.Begin(Mesh.PrimitiveType.Triangles);
        for (int ring = 0; ring < rings; ring++)
        for (int side = 0; side < sides; side++)
        {
            // Godot front faces use clockwise winding. Draw only the outside
            // of each shell to avoid unsorted front/back transparency artifacts.
            Add(ring, side); Add(ring + 1, side + 1); Add(ring + 1, side);
            Add(ring, side); Add(ring, side + 1); Add(ring + 1, side + 1);
        }
        return surface.Commit();

        void Add(int ring, int side)
        {
            float t = (float)ring / rings;
            float u = (float)side / sides;
            float angle = u * Mathf.Tau;
            // Rounded end cap; the widening body follows tan(half-angle).
            float radius = Profile(t);
            float slope = (Profile(Mathf.Min(t + .001f, 1)) - Profile(Mathf.Max(t - .001f, 0))) / .002f;
            // Analytic surface-of-revolution normals stay smooth across UV seams
            // and duplicated triangle vertices, including the rounded front cap.
            surface.SetNormal(new Vector3(Mathf.Cos(angle), Mathf.Sin(angle), slope).Normalized());
            surface.SetUV(new Vector2(u, t));
            surface.AddVertex(new Vector3(Mathf.Cos(angle) * radius, Mathf.Sin(angle) * radius, -t));
        }

        static float Profile(float t)
        {
            float cap = Mathf.SmoothStep(.82f, 1f, t);
            return Mathf.Max(.008f, t * Mathf.Sqrt(Mathf.Max(0, 1 - cap * cap)));
        }
    }
}
