using Godot;
using System.Threading;
using NVector = System.Numerics.Vector3;

/// <summary>Queries only during its owning blast's expansion; owns no timer or input.</summary>
public partial class DreamPulseHitbox : Node3D
{
    [Export(PropertyHint.Range, "0,100,1")] public float Damage { get; set; } = 25;
    [Export(PropertyHint.Layers3DPhysics)] public uint TargetMask { get; set; } = 2;
    [Export(PropertyHint.Layers3DPhysics)] public uint ObstacleMask { get; set; } = 1;
    [Export(PropertyHint.Range, "16,512,1")] public int MaxCandidates { get; set; } = 128;
    [Export] public bool DebugDraw { get; set; }
    [Export] public bool DebugLogging { get; set; }
    public int HitCount => _hits.Count;
    public ulong ShotId { get; private set; }
    private readonly ShotHitRegistry _hits = new();
    private readonly BoxShape3D _broadphase = new();
    private readonly Godot.Collections.Array<Rid> _exclude = new();
    private Node _shooter;
    private bool _finished;
    private bool _warnedCapacity;
    private static long _nextShot;
    private MeshInstance3D _debug;
    private readonly ImmediateMesh _debugMesh = new();

    public void Begin(Node shooter)
    {
        ShotId = (ulong)Interlocked.Increment(ref _nextShot);
        _shooter = shooter;
        if (GodotObject.IsInstanceValid(shooter)) ExcludeTree(shooter);
    }

    private void ExcludeTree(Node node)
    {
        if (node is CollisionObject3D collision) _exclude.Add(collision.GetRid());
        foreach (Node child in node.GetChildren()) ExcludeTree(child);
    }

    // Called directly by the blast in physics after updating its shared Age/CurrentReach.
    public void Evaluate(DreamPulseBlast blast)
    {
        if (_finished)
        {
            if (_debug != null) _debug.Visible = false;
            return;
        }
        float reach = blast.CurrentReach;
        Vector3 origin = blast.GlobalPosition;
        Vector3 axis = -blast.GlobalBasis.Z.Normalized();
        float radius = reach * Mathf.Tan(Mathf.DegToRad(blast.ConeHalfAngle));
        _broadphase.Size = new Vector3(radius * 2 + .01f, radius * 2 + .01f, reach + .01f);
        var query = new PhysicsShapeQueryParameters3D
        {
            Shape = _broadphase, CollisionMask = TargetMask,
            Transform = new Transform3D(blast.GlobalBasis, origin + axis * reach * .5f),
            CollideWithAreas = true, CollideWithBodies = true, Exclude = _exclude
        };
        var space = GetWorld3D().DirectSpaceState;
        var candidates = space.IntersectShape(query, MaxCandidates);
        if (candidates.Count == MaxCandidates && !_warnedCapacity)
        {
            GD.PushWarning("Dream Pulse broadphase reached MaxCandidates; increase it for crowded encounters.");
            _warnedCapacity = true;
        }
        foreach (var candidate in candidates)
        {
            if (candidate["collider"].AsGodotObject() is not CollisionObject3D collider) continue;
            if (GodotObject.IsInstanceValid(_shooter) && (_shooter == collider || _shooter.IsAncestorOf(collider))) continue;
            Node target = collider;
            while (target != null && target is not IDamageable) target = target.GetParent();
            if (target is not IDamageable damageable || !damageable.CanReceiveDamage || _hits.Contains(target.GetInstanceId())) continue;
            uint owner = collider.ShapeFindOwner(candidate["shape"].AsInt32());
            if (collider.ShapeOwnerGetOwner(owner) is not CollisionShape3D shape || shape.Disabled) continue;
            if (!TryVolumeContact(shape, origin, axis, reach, blast.ConeHalfAngle, out Vector3 point)) continue;
            var ray = PhysicsRayQueryParameters3D.Create(origin, point, ObstacleMask);
            var exclusions = (Godot.Collections.Array<Rid>)_exclude.Duplicate();
            exclusions.Add(collider.GetRid());
            ray.Exclude = exclusions;
            ray.HitFromInside = true;
            if (space.IntersectRay(ray).Count != 0) continue;
            if (!_hits.TryRegister(target.GetInstanceId())) continue;
            damageable.ReceiveDamage(new AttackHit(Damage, ShotId, _shooter, origin, axis, point));
            if (DebugLogging || DebugDraw) GD.Print($"Dream Pulse #{ShotId}: {target.Name} hit for {Damage} at {point}");
        }
        DrawCone(reach, radius);
        // Always query the final full-size cone once, including a frame that crosses the end.
        if (blast.Age >= blast.ExpansionDuration) _finished = true;
    }

    private static bool TryVolumeContact(CollisionShape3D shape, Vector3 apex, Vector3 axis, float reach, float angle, out Vector3 contact)
    {
        contact = shape.GlobalPosition;
        if ((contact - apex).Dot(axis) < 0) return false;
        if (shape.Shape is not (SphereShape3D or CapsuleShape3D or BoxShape3D)) return false;
        // Alternating closest-point projections onto two convex volumes. 24 iterations
        // and a 2mm contact skin approximate grazing contacts; no bounding-sphere hits.
        for (int i = 0; i < 24; i++)
        {
            Vector3 conePoint = G(DreamPulseCone.ClosestPoint(N(contact), N(apex), N(axis), reach, angle));
            contact = ClosestOnShape(shape, conePoint);
            if (contact.DistanceSquaredTo(conePoint) <= .002f * .002f)
                return (contact - apex).Dot(axis) >= 0;
        }
        return false;
    }

    private static Vector3 ClosestOnShape(CollisionShape3D shape, Vector3 world)
    {
        Transform3D transform = shape.GlobalTransform;
        Vector3 local = transform.AffineInverse() * world;
        Vector3 center = Vector3.Zero;
        float radius;
        if (shape.Shape is BoxShape3D box)
            return transform * local.Clamp(-box.Size * .5f, box.Size * .5f);
        if (shape.Shape is CapsuleShape3D capsule)
        {
            radius = capsule.Radius;
            float segment = Mathf.Max(0, capsule.Height * .5f - radius);
            center.Y = Mathf.Clamp(local.Y, -segment, segment);
        }
        else radius = ((SphereShape3D)shape.Shape).Radius;
        Vector3 offset = local - center;
        if (offset.LengthSquared() > radius * radius) local = center + offset.Normalized() * radius;
        return transform * local;
    }

    private void DrawCone(float reach, float radius)
    {
        if (!DebugDraw)
        {
            if (_debug != null) _debug.Visible = false;
            return;
        }
        if (_debug == null)
        {
            _debug = new MeshInstance3D { Mesh = _debugMesh, CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
                MaterialOverride = new StandardMaterial3D { ShadingMode = BaseMaterial3D.ShadingModeEnum.Unshaded,
                    AlbedoColor = Colors.Cyan, NoDepthTest = true } };
            AddChild(_debug);
        }
        _debug.Visible = true;
        _debugMesh.ClearSurfaces();
        _debugMesh.SurfaceBegin(Mesh.PrimitiveType.Lines);
        for (int i = 0; i < 32; i++)
        {
            Vector3 a = new(Mathf.Cos(i * Mathf.Tau / 32) * radius, Mathf.Sin(i * Mathf.Tau / 32) * radius, -reach);
            Vector3 b = new(Mathf.Cos((i + 1) * Mathf.Tau / 32) * radius, Mathf.Sin((i + 1) * Mathf.Tau / 32) * radius, -reach);
            _debugMesh.SurfaceAddVertex(a); _debugMesh.SurfaceAddVertex(b);
            if (i % 4 == 0) { _debugMesh.SurfaceAddVertex(Vector3.Zero); _debugMesh.SurfaceAddVertex(a); }
        }
        _debugMesh.SurfaceEnd();
    }

    private static NVector N(Vector3 value) => new(value.X, value.Y, value.Z);
    private static Vector3 G(NVector value) => new(value.X, value.Y, value.Z);
}
