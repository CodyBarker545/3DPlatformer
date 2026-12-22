using Godot;

/// <summary>
/// Draws the frog's tongue and opens his jaw from what the grapple is doing. TongueShape decides the
/// shape; this moves the bones of FrogTongue.glb and the jaw. Nothing here feeds back into gameplay.
/// </summary>
public partial class TongueView : Node3D
{
    /// <summary>Where the tongue grows from: +Z out of the mouth, +Y up. Rides on the lower jaw.</summary>
    [Export] public Node3D Root { get; set; }
    /// <summary>Follows the jaw bone and carries the root.</summary>
    [Export] public BoneAttachment3D Jaw { get; set; }
    [Export] public PackedScene Model { get; set; }
    [Export] public Material TongueMaterial { get; set; }
    /// <summary>How far the jaw drops when the mouth is open. The shot overshoots this by about a fifth; past 28 degrees the lips tear.</summary>
    [Export(PropertyHint.Range, "0,28,1,radians_as_degrees")] public float JawOpen { get; set; } = Mathf.DegToRad(23f);
    /// <summary>From the root to between the open lips, in the root's own axes. The tongue bends toward the target only after this.</summary>
    [Export] public Vector3 Lips { get; set; } = new(0f, 0.06f, 0.23f);
    [ExportGroup("Width")]
    /// <summary>Thinnest the strap gets when stretched, as a share of its modeled width.</summary>
    [Export(PropertyHint.Range, "0.2,1.5,0.05")] public float StrapMinimumWidth { get; set; } = 1f;
    [Export(PropertyHint.Range, "0.5,3,0.05")] public float MaximumWidth { get; set; } = 1.7f;
    /// <summary>Size of the sticky pad at full range, as a multiple of its modeled size.</summary>
    [Export(PropertyHint.Range, "0.5,4,0.05")] public float FarPadSize { get; set; } = 2f;
    [ExportGroup("Out")]
    [Export(PropertyHint.Range, "0,400,5,radians_as_degrees")] public float Roll { get; set; } = Mathf.DegToRad(300f);
    [Export(PropertyHint.Range, "0,400,5,radians_as_degrees")] public float RollAtReach { get; set; } = Mathf.DegToRad(150f);
    [Export(PropertyHint.Range, "0,0.3,0.01")] public float Arc { get; set; } = 0.08f;
    [Export(PropertyHint.Range, "0,2,0.05")] public float MaximumArc { get; set; } = 0.55f;
    [ExportGroup("Stick and Pull")]
    [Export(PropertyHint.Range, "0.01,0.2,0.005")] public float FlipTime { get; set; } = 0.045f;
    [Export(PropertyHint.Range, "0.5,2.5,0.05")] public float Splat { get; set; } = 1.35f;
    [Export(PropertyHint.Range, "0.01,0.5,0.01")] public float WobbleTime { get; set; } = 0.07f;
    [Export(PropertyHint.Range, "0,30,0.5")] public float WobbleRate { get; set; } = 13f;
    [Export(PropertyHint.Range, "0,0.1,0.002")] public float Tremble { get; set; } = 0.012f;
    [ExportGroup("Return")]
    [Export(PropertyHint.Range, "0,400,5,radians_as_degrees")] public float Hook { get; set; } = Mathf.DegToRad(170f);
    [Export(PropertyHint.Range, "0,0.5,0.01")] public float Slack { get; set; } = 0.12f;
    [Export(PropertyHint.Range, "0.01,0.4,0.01")] public float SwallowTime { get; set; } = 0.08f;
    [Export(PropertyHint.Range, "0.01,0.5,0.01")] public float MouthCloseTime { get; set; } = 0.12f;

    private readonly TongueShape _shape = new();
    private readonly int[] _bones = new int[TongueShape.Bones];
    private readonly Basis[] _rest = new Basis[TongueShape.Bones];
    private Skeleton3D _skeleton;
    private MeshInstance3D _tongue;
    private Skeleton3D _frog;
    private int _jaw;

    public TongueShape.Stage Stage => _shape.Current;
    /// <summary>Zero is shut, one is wide open, with a slight overshoot. The jaw follows this.</summary>
    public float MouthOpen => _shape.MouthOpen;
    public bool TongueVisible => _tongue.Visible;
    public Vector3 DrawnRoot => _skeleton.ToGlobal(_skeleton.GetBonePosePosition(_bones[0]));
    /// <summary>World position of the end of the drawn tongue.</summary>
    public Vector3 DrawnTip => _skeleton.ToGlobal(_skeleton.GetBonePosePosition(_bones[TongueShape.Tip]));

    private TongueShape.Tuning Tuning => new(StrapMinimumWidth, MaximumWidth, FarPadSize, Roll, RollAtReach, Arc, MaximumArc,
        FlipTime, Splat, WobbleTime, WobbleRate, Tremble, Hook, Slack, SwallowTime, MouthCloseTime);

    public override void _Ready()
    {
        Node3D model = Model.Instantiate<Node3D>();
        model.TopLevel = true;
        AddChild(model);
        _skeleton = (Skeleton3D)model.FindChildren("*", "Skeleton3D", true, false)[0];
        _tongue = (MeshInstance3D)model.FindChild("Tongue", true, false);
        // Stand-in mouth from before the frog had a jaw.
        model.FindChild("MouthOpen", true, false)?.Free();

        for (int bone = 0; bone < TongueShape.Bones; bone++)
        {
            _bones[bone] = _skeleton.FindBone($"T{bone:00}");
            _rest[bone] = _skeleton.GetBoneGlobalRest(_bones[bone]).Basis;
        }
        _tongue.MaterialOverride = TongueMaterial;
        _tongue.CastShadow = GeometryInstance3D.ShadowCastingSetting.Off;
        // Bones carry it far outside the modeled bounds.
        _tongue.CustomAabb = new Aabb(Vector3.One * -40f, Vector3.One * 80f);

        _frog = Jaw.GetNode<Skeleton3D>(Jaw.GetExternalSkeleton());
        _jaw = _frog.FindBone(Jaw.BoneName);
        Clear();
    }

    public void Clear()
    {
        _shape.Clear();
        _tongue.Hide();
        _frog.ResetBonePose(_jaw);
    }

    private void PoseJaw()
    {
        // The jaw bone's own X axis opens it downward with a negative turn.
        // While the mouth closes, an expression that already holds it open further keeps it there.
        Quaternion rest = _frog.GetBoneRest(_jaw).Basis.GetRotationQuaternion().Normalized();
        float open = JawOpen * _shape.MouthOpen;
        if (!_shape.TongueVisible)
            open = Mathf.Max(open, rest.AngleTo(_frog.GetBonePoseRotation(_jaw)));
        _frog.SetBonePoseRotation(_jaw, rest * new Quaternion(Vector3.Right, -open));
        // The root rides on the jaw, so move it before the tongue is drawn from it.
        Jaw.OnSkeletonUpdate();
    }

    /// <summary>Call once a tick, after the head pose is final.</summary>
    /// <param name="tip">Grapple tip in the world.</param>
    /// <param name="home">Where the grapple tip returns to. The drawn end eases from there into the mouth.</param>
    /// <param name="normal">Surface normal while attached.</param>
    public void Draw(TongueShape.Phase phase, Vector3 tip, Vector3 home, Vector3 normal, float reach, float delta)
    {
        TongueShape.Tuning tuning = Tuning;
        bool wasOpen = _shape.MouthOpen > 0f;
        bool active = _shape.Advance(phase, delta, tuning);
        // Leave a shut jaw to the animations.
        if (active || wasOpen)
            PoseJaw();
        if (!active)
        {
            _tongue.Hide();
            return;
        }

        _tongue.Visible = _shape.TongueVisible;
        if (!_tongue.Visible)
            return;

        Vector3 root = Root.GlobalPosition;
        Vector3 span = tip - root;
        Basis face = Root.GlobalBasis.Orthonormalized();
        if (phase == TongueShape.Phase.Retracting)
        {
            span += (root - home) * (1f - Mathf.Clamp(tip.DistanceTo(home), 0f, 1f));
            // The last of it slides in along the mouth, wherever it came back from.
            float length = span.Length();
            Vector3 inward = (face * Lips).Normalized() * length;
            span = span.Lerp(inward, 1f - Mathf.SmoothStep(0.35f, 0.9f, length)).Normalized() * length;
        }
        _shape.Build(span, face.Z, face.Y, normal, reach, tuning, face * Lips);

        _skeleton.GlobalTransform = new Transform3D(Basis.Identity, root);
        for (int bone = 0; bone < TongueShape.Bones; bone++)
        {
            Vector3 up = _shape.Up[bone], tangent = _shape.Tangent[bone], scale = _shape.Scale[bone];
            Basis pose = new(up.Cross(tangent) * scale.X, up * scale.Y, tangent * scale.Z);
            _skeleton.SetBonePose(_bones[bone], new Transform3D(pose * _rest[bone], _shape.Position[bone]));
        }
    }
}
