using Godot;

public partial class TongueGrapple : Node3D
{
    [Export(PropertyHint.Range, "1,30,0.5")] public float Range { get; set; } = 12f;
    [Export(PropertyHint.Range, "1,120,1")] public float ExtensionSpeed { get; set; } = 70f;
    [Export(PropertyHint.Range, "1,120,1")] public float RetractionSpeed { get; set; } = 85f;
    [Export(PropertyHint.Range, "1,40,1")] public float PullSpeed { get; set; } = 20f;
    [Export(PropertyHint.Range, "0.1,3,0.05")] public float PullTimeout { get; set; } = 1.2f;
    [Export(PropertyHint.Layers3DPhysics)] public uint SurfaceMask { get; set; } = uint.MaxValue;

    private enum Phase { Ready, Extending, Attached, Retracting }

    private const float SurfaceClearance = 0.02f;
    private const float ArrivalDistance = 0.035f;
    private const float StallTimeout = 0.10f;

    private CharacterBody3D _player;
    private CollisionShape3D _bodyShape;
    private BoneAttachment3D _mouthAttachment;
    private Node3D _mouth;
    private Control _reticle;
    private MeshInstance3D _tongue;
    private PhysicsRayQueryParameters3D _shotQuery;
    private Phase _phase;
    private Vector3 _shotDirection;
    private Vector3 _tip;
    private float _remainingRange;
    private Node3D _surface;
    private Vector3 _contactPoint;
    private Vector3 _contactNormal;
    private float _pullTime;
    private float _stallTime;

    public bool CanFire => _phase == Phase.Ready;
    public bool IsAttached => _phase == Phase.Attached;
    public Vector3 Tip => _tip;

    public override void _Ready()
    {
        _player = GetParent<CharacterBody3D>();
        _bodyShape = _player.GetNode<CollisionShape3D>("CollisionShape3D");
        _mouthAttachment = _player.GetNode<BoneAttachment3D>("VisualRoot/MouthAttachment");
        _mouth = _mouthAttachment.GetNode<Node3D>("TongueOrigin");
        _reticle = _player.GetNode<Control>("TongueAimHUD/Center/Reticle");
        _shotQuery = new PhysicsRayQueryParameters3D { Exclude = [_player.GetRid()] };

        _tongue = new MeshInstance3D
        {
            Name = "TongueMesh",
            TopLevel = true,
            Visible = false,
            CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
            Mesh = new CylinderMesh { TopRadius = 0.035f, BottomRadius = 0.065f, Height = 1f, RadialSegments = 10 },
            MaterialOverride = new StandardMaterial3D { AlbedoColor = new Color(1f, 0.22f, 0.41f), Roughness = 0.5f }
        };
        AddChild(_tongue);
    }

    public Vector3 GetAimPoint(Camera3D camera)
    {
        Vector2 screenPoint = ReticleScreenPoint;
        _shotQuery.From = camera.ProjectRayOrigin(screenPoint);
        float aimDistance = Range + _shotQuery.From.DistanceTo(_mouth.GlobalPosition);
        _shotQuery.To = _shotQuery.From + camera.ProjectRayNormal(screenPoint) * aimDistance;
        _shotQuery.CollisionMask = SurfaceMask;
        var hit = _player.GetWorld3D().DirectSpaceState.IntersectRay(_shotQuery);
        return hit.Count > 0 ? hit["position"].AsVector3() : _shotQuery.To;
    }

    private Vector2 ReticleScreenPoint => _reticle.GetGlobalTransformWithCanvas() * (_reticle.Size * 0.5f);

    public void FireAtReticle(Vector3 aimPoint, Camera3D camera) =>
        Fire(aimPoint, camera.ProjectRayNormal(ReticleScreenPoint));

    public void Fire(Vector3 aimPoint, Vector3 cameraForward)
    {
        _mouthAttachment.OnSkeletonUpdate();
        _tip = _mouth.GlobalPosition;
        Vector3 direction = aimPoint - _tip;
        _shotDirection = direction.Dot(cameraForward) > 0f ? direction.Normalized() : cameraForward.Normalized();
        _remainingRange = Range;
        _phase = Phase.Extending;
    }

    public void Advance(float delta)
    {
        if (_phase == Phase.Extending)
            Extend(delta);
        else if (_phase == Phase.Retracting)
        {
            Vector3 mouth = _mouth.GlobalPosition;
            _tip = _tip.MoveToward(mouth, RetractionSpeed * delta);
            if (_tip == mouth)
                Reset();
        }
    }

    private void Extend(float delta)
    {
        float travel = Mathf.Min(_remainingRange, ExtensionSpeed * delta);
        _shotQuery.From = _tip;
        _shotQuery.To = _tip + _shotDirection * travel;
        _shotQuery.CollisionMask = SurfaceMask;
        var hit = _player.GetWorld3D().DirectSpaceState.IntersectRay(_shotQuery);
        if (hit.Count == 0)
        {
            _tip = _shotQuery.To;
            _remainingRange -= travel;
            if (_remainingRange <= 0f)
                Retract();
            return;
        }

        _tip = hit["position"].AsVector3();
        _contactPoint = _tip;
        _contactNormal = hit["normal"].AsVector3();
        _surface = hit["collider"].AsGodotObject() as Node3D;
        if (_surface != null)
        {
            _contactPoint = _surface.ToLocal(_contactPoint);
            _contactNormal = _surface.GlobalBasis.Transposed() * _contactNormal;
        }

        _pullTime = 0f;
        _stallTime = 0f;
        _phase = Phase.Attached;
    }

    public bool TryGetPullVelocity(float delta, float maximumWallNormalY, out Vector3 velocity)
    {
        velocity = Vector3.Zero;
        if (_phase != Phase.Attached)
            return false;

        if (_surface != null && (!IsInstanceValid(_surface) || !_surface.IsInsideTree()))
        {
            Retract();
            return false;
        }

        _tip = _surface == null ? _contactPoint : _surface.ToGlobal(_contactPoint);
        Vector3 normal = _surface == null ? _contactNormal
            : (_surface.GlobalBasis.Inverse().Transposed() * _contactNormal).Normalized();

        // Keep the tongue on the contact. Move the capsule to the near side of its plane.
        var capsule = (CapsuleShape3D)_bodyShape.Shape;
        float halfSegment = capsule.Height * 0.5f - capsule.Radius;
        Vector3 capsuleUp = _bodyShape.GlobalBasis.Y.Normalized();
        float clearance = capsule.Radius + halfSegment * Mathf.Abs(normal.Dot(capsuleUp));
        bool pullToWall = Mathf.Abs(normal.Y) <= maximumWallNormalY;
        // Let the capsule make contact on walls. MoveAndSlide and the stall timer end the pull.
        Vector3 destination = _tip + normal * (clearance + (pullToWall ? -SurfaceClearance : SurfaceClearance));
        Vector3 offset = destination - _bodyShape.GlobalPosition;
        if ((!pullToWall && offset.LengthSquared() <= ArrivalDistance * ArrivalDistance) || _pullTime >= PullTimeout)
        {
            Retract();
            return false;
        }

        velocity = offset.LimitLength(PullSpeed * delta) / delta;
        return true;
    }

    public bool FinishPullStep(float delta, Vector3 requestedMove, Vector3 actualMove)
    {
        _pullTime += delta;
        float progress = actualMove.Dot(requestedMove.Normalized());
        _stallTime = progress < requestedMove.Length() * 0.1f ? _stallTime + delta : 0f;
        if (_stallTime < StallTimeout)
            return false;

        Retract();
        return true;
    }

    private void Retract()
    {
        _surface = null;
        _phase = Phase.Retracting;
    }

    public void ReleaseAttachment()
    {
        if (IsAttached)
            Retract();
    }

    public void Reset()
    {
        _surface = null;
        _phase = Phase.Ready;
        _tongue.Hide();
    }

    public void UpdateVisual()
    {
        if (CanFire)
            return;

        // The controller advances the animation manually before drawing the tongue.
        _mouthAttachment.OnSkeletonUpdate();
        Vector3 mouth = _mouth.GlobalPosition;
        Vector3 span = _tip - mouth;
        float length = span.Length();
        _tongue.Visible = length > 0.001f;
        if (!_tongue.Visible)
            return;

        Vector3 axis = span / length;
        Vector3 side = (Mathf.Abs(axis.Y) > 0.99f ? Vector3.Forward : Vector3.Up).Cross(axis).Normalized();
        _tongue.GlobalTransform = new Transform3D(
            new Basis(side, axis * length, side.Cross(axis)), mouth + span * 0.5f);
    }
}
