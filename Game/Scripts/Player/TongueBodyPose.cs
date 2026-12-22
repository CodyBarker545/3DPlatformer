using Godot;
using System.Collections.Generic;

/// <summary>
/// Layers the tongue shot and pull poses over the finished movement pose and aims them at the target.
/// TonguePose decides the weights. This only draws: nothing here feeds back into gameplay.
/// </summary>
public partial class TongueBodyPose : Node
{
    /// <summary>Zero turns both poses off.</summary>
    [Export(PropertyHint.Range, "0,1,0.05")] public float Strength { get; set; } = 1f;
    [ExportGroup("Shot")]
    [Export(PropertyHint.Range, "0,0.2,0.005")] public float ShotAttack { get; set; } = 0.03f;
    [Export(PropertyHint.Range, "0.05,1,0.01")] public float ShotDuration { get; set; } = 0.34f;
    [Export(PropertyHint.Range, "0,0.5,0.01")] public float ShotRelease { get; set; } = 0.14f;
    [ExportGroup("Pull")]
    [Export(PropertyHint.Range, "0,0.3,0.005")] public float PullAttack { get; set; } = 0.07f;
    [Export(PropertyHint.Range, "0,0.5,0.01")] public float PullRelease { get; set; } = 0.1f;
    /// <summary>Metres before arrival over which the wall, ledge or fall pose takes over.</summary>
    [Export(PropertyHint.Range, "0,5,0.1")] public float PullSettleDistance { get; set; } = 1.2f;
    /// <summary>How far the body tips toward the target. One lines it up with the tongue.</summary>
    [Export(PropertyHint.Range, "0,1,0.05")] public float PullLean { get; set; } = 0.65f;
    [Export(PropertyHint.Range, "0,120,1,radians_as_degrees")] public float PullMaximumLean { get; set; } = Mathf.DegToRad(80f);
    [Export(PropertyHint.Range, "0,0.3,0.01")] public float PullStretch { get; set; } = 0.08f;

    [ExportGroup("Head Aim")]
    /// <summary>Seconds for the head to return to the animation once the tongue is home. It turns onto the target at once.</summary>
    [Export(PropertyHint.Range, "0.01,0.5,0.01")] public float HeadRelease { get; set; } = 0.14f;
    /// <summary>How far below the snout the open mouth points.</summary>
    [Export(PropertyHint.Range, "0,30,1,radians_as_degrees")] public float MouthDrop { get; set; } = Mathf.DegToRad(9f);
    /// <summary>The head turns this far sideways alone. Past it the whole body turns too.</summary>
    [Export(PropertyHint.Range, "0,120,1,radians_as_degrees")] public float HeadMaximumYaw { get; set; } = Mathf.DegToRad(65f);

    /// <summary>He looks down no further than this. The tongue bends over his lip for the rest, clear of his belly.</summary>
    [Export(PropertyHint.Range, "0,90,1,radians_as_degrees")] public float HeadMaximumDown { get; set; } = Mathf.DegToRad(35f);

    // Height of the hips above the player origin, and the head pitch built into the Pull clip.
    private static readonly Vector3 LeanPivot = Vector3.Up * 0.86f;
    private const float PullHeadPitch = 0.95f;
    private const float MaximumAimPitch = 0.75f;
    private const float MaximumAimYaw = 0.9f;

    private readonly record struct Track(int Bone, int Index, bool Head, bool Additive);

    private readonly TonguePose _pose = new();
    private readonly List<Track> _shotTracks = [];
    private readonly List<Track> _pullTracks = [];
    private Node3D _model;
    private Skeleton3D _skeleton;
    private Transform3D _modelRest;
    private Animation _shot;
    private Animation _pull;
    private int _chest;
    private int _neck;
    private int _head;
    private Basis _headRest;
    private Vector3 _mouthInHead;
    private float _headWeight;
    private float _gripWeight;
    private Vector3 _headAim = Vector3.Back;
    private int _shotCount;
    private Vector3 _target = Vector3.Back;

    public float ShotWeight => _pose.ShotWeight;
    public float PullWeight => _pose.PullWeight;

    public void Setup(Node3D model, AnimationLibrary library)
    {
        _model = model;
        _modelRest = model.Transform;
        _shot = library.GetAnimation("Tongue_Shot");
        _pull = library.GetAnimation("Tongue_Pull");
        _skeleton = (Skeleton3D)model.FindChildren("*", "Skeleton3D", true, false)[0];
        _chest = _skeleton.FindBone("mixamorig_Spine1");
        _neck = _skeleton.FindBone("mixamorig_Neck");
        _head = _skeleton.FindBone("mixamorig_Head");
        Transform3D headRest = _skeleton.GetBoneGlobalRest(_head);
        _headRest = headRest.Basis.Orthonormalized();
        _mouthInHead = headRest.AffineInverse() * _skeleton.GetBoneGlobalRest(_skeleton.FindBone("Jaw")).Origin;
        ReadTracks(_shot, _shotTracks);
        ReadTracks(_pull, _pullTracks);
        // The shot keeps the legs of the run, jump or crouch below it.
        _shotTracks.RemoveAll(track => !IsUpperBody(track.Bone));
    }

    /// <summary>Put the model back where the movement animation expects it.</summary>
    public void Clear() => _model.Transform = _modelRest;

    public void Reset()
    {
        _pose.Reset();
        _headWeight = 0f;
        Clear();
    }

    /// <param name="gripWeight">How much a wall or ledge pose owns the hands. Only the head reacts then.</param>
    public void Apply(TongueGrapple tongue, bool pulling, float gripWeight, float delta)
    {
        _gripWeight = gripWeight;
        bool fired = tongue.ShotCount != _shotCount;
        _shotCount = tongue.ShotCount;
        _pose.Advance(fired, pulling, tongue.PullRemaining, delta, new TonguePose.Settings(
            ShotAttack, ShotDuration, ShotRelease, PullAttack, PullRelease, PullSettleDistance));
        float shotWeight = _pose.ShotWeight * Strength;
        float pullWeight = _pose.PullWeight * Strength;
        if (shotWeight <= 0f && pullWeight <= 0f)
            return;

        // The last pull step is short and can point anywhere, so keep the earlier heading.
        if (pulling && tongue.PullOffset.LengthSquared() > 0.25f)
            _target = tongue.PullOffset.Normalized();
        else if (fired)
            _target = tongue.ShotDirection;
        Vector3 local = (_model.GetParent<Node3D>().GlobalBasis.Inverse() * _target).Normalized();
        float pitch = Mathf.Asin(Mathf.Clamp(local.Y, -1f, 1f));
        float yaw = Mathf.Abs(local.Y) > 0.98f ? 0f : Mathf.Atan2(local.X, local.Z);

        float bodyWeight = 1f - gripWeight;
        Layer(_shot, _shotTracks, Mathf.Min(_pose.ShotTime, (float)_shot.Length), shotWeight, bodyWeight);
        Layer(_pull, _pullTracks, Mathf.PosMod(_pose.PullTime, (float)_pull.Length), pullWeight, 1f);

        float lean = TonguePose.Lean(pitch, PullLean, PullMaximumLean);
        float aimPitch = Mathf.Lerp(Mathf.Clamp(pitch, -MaximumAimPitch, MaximumAimPitch) * shotWeight,
            Mathf.Clamp(pitch + lean - PullHeadPitch, -MaximumAimPitch, MaximumAimPitch), pullWeight);
        float aimYaw = Mathf.Clamp(yaw, -MaximumAimYaw, MaximumAimYaw) * shotWeight * (1f - pullWeight);
        float chestShare = 0.35f * bodyWeight;
        Turn(_chest, aimPitch * chestShare, aimYaw * chestShare);

        if (pullWeight > 0f)
        {
            Basis tip = new(Vector3.Right, lean * pullWeight);
            float stretch = PullStretch * pullWeight;
            Basis shape = tip * Basis.FromScale(new Vector3(1f - stretch * 0.5f, 1f + stretch, 1f - stretch * 0.5f));
            _model.Transform = new Transform3D(shape, LeanPivot - shape * LeanPivot) * _modelRest;
        }
    }

    /// <summary>
    /// Points the open mouth at the tongue's tip for as long as the tongue is out, whatever the body is doing.
    /// Call last, once the model is in its final place for the tick.
    /// </summary>
    /// <param name="facing">Yaw the frog is facing in the world.</param>
    public void AimHead(TongueGrapple tongue, float facing, float delta)
    {
        bool tongueOut = !tongue.CanFire;
        _headWeight = tongueOut ? 1f : Mathf.MoveToward(_headWeight, 0f, delta / HeadRelease);
        float weight = Mathf.SmoothStep(0f, 1f, _headWeight) * Strength;
        if (weight <= 0f)
            return;

        Basis upright = new(Vector3.Up, facing);
        // Turning the head moves the mouth, so settle on the line from where the mouth ends up.
        for (int pass = 0; pass < 2; pass++)
        {
            Vector3 mouth = _skeleton.GlobalTransform * (_skeleton.GetBoneGlobalPose(_head) * _mouthInHead);
            Vector3 toTip = tongue.Tip - mouth;
            // Too close to give a steady direction, such as when the tongue is almost home.
            if (tongueOut && toTip.LengthSquared() > 0.36f)
                _headAim = toTip.Normalized();
            Vector3 aim = upright.Inverse() * _headAim;
            if (pass == 0)
            {
                float bodyYaw = TonguePose.BodyYaw(aim, HeadMaximumYaw) * weight * (1f - _gripWeight);
                Transform3D parent = _model.GetParent<Node3D>().GlobalTransform;
                Transform3D turn = new(new Basis(Vector3.Up, bodyYaw), Vector3.Zero);
                Transform3D pivot = new(Basis.Identity, parent.Origin);
                _model.GlobalTransform = pivot * turn * pivot.AffineInverse() * _model.GlobalTransform;
                upright = new Basis(Vector3.Up, facing + bodyYaw);
                aim = upright.Inverse() * _headAim;
            }

            // Shortest turn from looking straight ahead, so the head never rolls onto its side.
            Basis look = new(TonguePose.ShortestTurn(TonguePose.LimitDown(aim, HeadMaximumDown)));
            Basis world = upright * look * new Basis(Vector3.Right, -MouthDrop) * _headRest;
            Quaternion target = (_skeleton.GlobalBasis.Orthonormalized().Inverse() * world).GetRotationQuaternion();
            if (pass == 0)
            {
                // The neck takes half of the turn, so the skin bends over two joints.
                Quaternion head = _skeleton.GetBoneGlobalPose(_head).Basis.Orthonormalized().GetRotationQuaternion();
                Quaternion half = Quaternion.Identity.Slerp((target * head.Inverse()).Normalized(), 0.5f * weight);
                SetGlobalRotation(_neck, half * _skeleton.GetBoneGlobalPose(_neck).Basis.Orthonormalized().GetRotationQuaternion(), 1f);
            }
            SetGlobalRotation(_head, target, weight);
        }
    }

    private void SetGlobalRotation(int bone, Quaternion rotation, float weight)
    {
        Quaternion parent = _skeleton.GetBoneGlobalPose(_skeleton.GetBoneParent(bone)).Basis.Orthonormalized().GetRotationQuaternion();
        Quaternion local = (parent.Inverse() * rotation).Normalized();
        _skeleton.SetBonePoseRotation(bone, _skeleton.GetBonePoseRotation(bone).Slerp(local, weight).Normalized());
    }

    private void Layer(Animation clip, List<Track> tracks, float time, float weight, float bodyWeight)
    {
        foreach (Track track in tracks)
        {
            float amount = weight * (track.Head ? 1f : bodyWeight);
            if (amount <= 0f)
                continue;
            Quaternion pose = _skeleton.GetBonePoseRotation(track.Bone);
            Quaternion key = clip.RotationTrackInterpolate(track.Index, time);
            if (track.Additive && clip == _shot)
            {
                // The clip ends at rest. Add only its motion, so it works on a run, a fall or a crouch.
                Quaternion rest = clip.RotationTrackInterpolate(track.Index, clip.Length);
                key = pose * rest.Inverse() * key;
            }
            _skeleton.SetBonePoseRotation(track.Bone, pose.Slerp(key.Normalized(), amount).Normalized());
        }
    }

    // Pitch up and yaw left in the model's frame, about the bone's own joint.
    private void Turn(int bone, float pitch, float yaw)
    {
        Basis turned = Basis.FromEuler(new Vector3(-pitch, yaw, 0f))
            * _skeleton.GetBoneGlobalPose(bone).Basis;
        Basis parent = _skeleton.GetBoneGlobalPose(_skeleton.GetBoneParent(bone)).Basis;
        _skeleton.SetBonePoseRotation(bone,
            (parent.Orthonormalized().Inverse() * turned.Orthonormalized()).GetRotationQuaternion());
    }

    private void ReadTracks(Animation clip, List<Track> tracks)
    {
        for (int index = 0; index < clip.GetTrackCount(); index++)
        {
            if (clip.TrackGetType(index) != Animation.TrackType.Rotation3D)
                continue;
            string name = clip.TrackGetPath(index).GetConcatenatedSubNames();
            int bone = _skeleton.FindBone(name);
            if (bone < 0)
                continue;
            bool head = name.EndsWith("Neck") || name.EndsWith("Head");
            tracks.Add(new Track(bone, index, head, head || name.Contains("Spine")));
        }
    }

    private bool IsUpperBody(int bone)
    {
        int spine = _skeleton.FindBone("mixamorig_Spine");
        while (bone >= 0 && bone != spine)
            bone = _skeleton.GetBoneParent(bone);
        return bone == spine;
    }
}
