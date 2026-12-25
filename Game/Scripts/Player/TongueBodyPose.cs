using Godot;
using System.Collections.Generic;

/// <summary>
/// Layers the tongue shot and pull poses over the finished movement pose and aims them at the target.
/// His tongue hauls him around and he fights it: SwingStruggle and PullStruggle decide how, and he grabs the tongue itself.
/// His hat flips back so the tongue is seen to come from his mouth.
/// TonguePose and SwingPose decide the weights. This only draws: nothing here feeds back into gameplay.
/// </summary>
public partial class TongueBodyPose : Node
{
    /// <summary>Zero turns both poses off.</summary>
    [Export(PropertyHint.Range, "0,1,0.05")] public float Strength { get; set; } = 1f;
    [ExportGroup("Shot")]
    [Export(PropertyHint.Range, "0,0.2,0.005")] public float ShotAttack { get; set; } = 0.03f;
    [Export(PropertyHint.Range, "0.05,1,0.01")] public float ShotDuration { get; set; } = 0.34f;
    [Export(PropertyHint.Range, "0,0.5,0.01")] public float ShotRelease { get; set; } = 0.14f;
    /// <summary>How hard a shot kicks him back, feet, hips and all. Zero moves only his arms and head, 1.5 is wild. Looks only.</summary>
    [Export(PropertyHint.Range, "0,1.5,0.05")] public float ShotRecoil { get; set; } = 1f;
    [ExportGroup("Pull")]
    [Export(PropertyHint.Range, "0,0.3,0.005")] public float PullAttack { get; set; } = 0.03f;
    [Export(PropertyHint.Range, "0,0.5,0.01")] public float PullRelease { get; set; } = 0.1f;
    /// <summary>Metres before arrival over which the wall, ledge or fall pose takes over.</summary>
    [Export(PropertyHint.Range, "0,5,0.1")] public float PullSettleDistance { get; set; } = 1.2f;
    /// <summary>How hard he fights a pull: speed of his arms and legs, and how much he thrashes. Zero drags him along limp.</summary>
    [Export(PropertyHint.Range, "0,1.5,0.05")] public float PullFrenzy { get; set; } = 1f;
    /// <summary>How far he leans back on a level pull.</summary>
    [Export(PropertyHint.Range, "0,80,1,radians_as_degrees")] public float PullLeanBack { get; set; } = Mathf.DegToRad(32f);
    /// <summary>How flat he goes against the wall at the end. Zero turns it off.</summary>
    [Export(PropertyHint.Range, "0,1,0.05")] public float WallSplat { get; set; } = 0.75f;
    [Export(PropertyHint.Range, "0,0.3,0.01")] public float PullStretch { get; set; } = 0.08f;

    [ExportGroup("Swing")]
    [Export] public AnimationLibrary SwingClips { get; set; }
    /// <summary>How much he fights the swing: kicking, twisting and grabbing his tongue. Zero hangs him calm and loose.</summary>
    [Export(PropertyHint.Range, "0,1.5,0.05")] public float SwingFrenzy { get; set; } = 1f;
    /// <summary>Seconds for the hanging pose to take over.</summary>
    [Export(PropertyHint.Range, "0.01,0.5,0.01")] public float SwingBlend { get; set; } = 0.05f;
    /// <summary>Seconds to let go of the swing and leap poses when he lands, is hit or grabs something.</summary>
    [Export(PropertyHint.Range, "0.01,0.5,0.01")] public float SwingRelease { get; set; } = 0.08f;
    /// <summary>How far his body lines up with the tongue. One is all the way.</summary>
    [Export(PropertyHint.Range, "0,1,0.05")] public float SwingLean { get; set; } = 0.9f;
    /// <summary>High up his body droops under the tongue, by this share of every degree past 40. Zero lets him lie flat along it.</summary>
    [Export(PropertyHint.Range, "0,1,0.05")] public float SwingDroop { get; set; } = 0.85f;
    /// <summary>Degrees from straight down where his legs stream fully behind him, or float fully ahead.</summary>
    [Export(PropertyHint.Range, "10,80,1")] public float SwingLegAngle { get; set; } = 36f;
    /// <summary>How far his legs lag at 10 m/s, which makes them kick through late. One is fully behind.</summary>
    [Export(PropertyHint.Range, "0,1,0.05")] public float SwingLegTrail { get; set; } = 0.3f;
    /// <summary>Seconds the jolt shows as the tongue goes tight.</summary>
    [Export(PropertyHint.Range, "0,0.4,0.01")] public float SwingCatchHold { get; set; } = 0.07f;
    /// <summary>How much longer he gets in the jolt.</summary>
    [Export(PropertyHint.Range, "0,0.5,0.01")] public float SwingStretch { get; set; } = 0.32f;
    /// <summary>Seconds of the frog leap that always show, however slowly he let go.</summary>
    [Export(PropertyHint.Range, "0.1,1,0.01")] public float LeapHold { get; set; } = 0.26f;
    /// <summary>He starts to tuck once he rises slower than this.</summary>
    [Export(PropertyHint.Range, "0,10,0.5")] public float LeapTuckSpeed { get; set; } = 3.5f;

    [ExportGroup("Rubber Limbs")]
    /// <summary>How much bigger his arms and legs get while he thrashes, so they read from far away.</summary>
    [Export(PropertyHint.Range, "1,1.5,0.01")] public float ThrashSize { get; set; } = 1.15f;
    /// <summary>How much bigger his arms get to reach up to his tongue. They are too short without it.</summary>
    [Export(PropertyHint.Range, "1,2,0.01")] public float GrabSize { get; set; } = 1.55f;
    /// <summary>How much his eyes bulge in the yank of a catch or a pull. A little of it stays for as long as he is hauled about.</summary>
    [Export(PropertyHint.Range, "1,1.6,0.01")] public float EyeBulge { get; set; } = 1.3f;
    /// <summary>Metres from his lips to his hands on the tongue.</summary>
    [Export(PropertyHint.Range, "0,0.4,0.01")] public float GrabReach { get; set; } = 0.07f;
    /// <summary>Metres his neck stretches while he hangs, in the model's own size. The catch doubles it.</summary>
    [Export(PropertyHint.Range, "0,0.15,0.005")] public float NeckStretch { get; set; } = 0.03f;

    [ExportGroup("Hat")]
    /// <summary>How far the hat flips back while the tongue is out, so his mouth is not hidden behind it. Zero keeps it on.</summary>
    [Export(PropertyHint.Range, "0,180,1,radians_as_degrees")] public float HatOpen { get; set; } = Mathf.DegToRad(150f);
    /// <summary>The furthest it may turn past upright, counting how far his head is tipped back. Past this it goes into his back.</summary>
    [Export(PropertyHint.Range, "90,220,1,radians_as_degrees")] public float HatMaximumBack { get; set; } = Mathf.DegToRad(170f);
    /// <summary>How floppy the hat is. 0 is a stiff lid that only flips back for a shot, 1.5 is wild.</summary>
    [Export(PropertyHint.Range, "0,1.5,0.05")] public float HatFloppy { get; set; } = 1f;
    /// <summary>How hard his movement throws the hat about.</summary>
    [Export(PropertyHint.Range, "0,2,0.05")] public float HatWeight { get; set; } = 1f;
    /// <summary>How hard the air lifts the hat as he falls and runs.</summary>
    [Export(PropertyHint.Range, "0,2,0.05")] public float HatWind { get; set; } = 1f;
    /// <summary>Metres the chin strap lets the hat off his head.</summary>
    [Export(PropertyHint.Range, "0.02,0.25,0.01")] public float HatReach { get; set; } = 0.15f;
    /// <summary>How far the hat may tip on his head.</summary>
    [Export(PropertyHint.Range, "5,40,1,radians_as_degrees")] public float HatLean { get; set; } = Mathf.DegToRad(24f);
    [ExportGroup("Sweater")]
    /// <summary>How much the sweater swings. 0 only follows his bones, 1.5 is wild.</summary>
    [Export(PropertyHint.Range, "0,1.5,0.05")] public float SweaterSwing { get; set; } = 1f;
    /// <summary>How hard his movement throws the wool about.</summary>
    [Export(PropertyHint.Range, "0,2,0.05")] public float SweaterWeight { get; set; } = 1f;
    /// <summary>How hard the air blows the wool as he falls and flies.</summary>
    [Export(PropertyHint.Range, "0,2,0.05")] public float SweaterWind { get; set; } = 1f;

    [ExportGroup("Head Aim")]
    /// <summary>Seconds for the head to return to the animation once the tongue is home. It turns onto the target at once.</summary>
    [Export(PropertyHint.Range, "0.01,0.5,0.01")] public float HeadRelease { get; set; } = 0.14f;
    /// <summary>How far below the snout the open mouth points.</summary>
    [Export(PropertyHint.Range, "0,30,1,radians_as_degrees")] public float MouthDrop { get; set; } = Mathf.DegToRad(9f);
    /// <summary>The head turns this far sideways alone. Past it the whole body turns too.</summary>
    [Export(PropertyHint.Range, "0,120,1,radians_as_degrees")] public float HeadMaximumYaw { get; set; } = Mathf.DegToRad(65f);

    /// <summary>He looks down no further than this. The tongue bends over his lip for the rest, clear of his belly.</summary>
    [Export(PropertyHint.Range, "0,90,1,radians_as_degrees")] public float HeadMaximumDown { get; set; } = Mathf.DegToRad(35f);

    // Height of the hips above the player origin.
    private static readonly Vector3 LeanPivot = Vector3.Up * 0.86f;
    private const float SlipJolt = 4f; // Speed of the drop when his grip goes.
    private const float FingerCurl = 1f;
    private const float MaximumArmTurn = 52f; // Radians a second. 50 degrees a tick.
    private const float MaximumLegTurn = 57f; // 54 degrees a tick. The run needs 47.
    private static readonly Vector3 WallPivot = new(0f, 0.86f, 0.46f); // On the wall he has been pulled into.
    private const float SoleHeight = 0.05f, SeatHeight = 0.2f; // Of his feet and hips above the floor.
    private const float HatHop = 0.6f, HatHopTime = 0.07f;
    // The back of the hat's band, in the model as it was built. The hat turns about this.
    private static readonly Vector3 HatMiddle = new(0f, 1.05f, 0f);
    private static readonly Vector3 HatHinge = new(0f, 0.92f, -0.17f);
    private const float MaximumAimPitch = 0.75f;
    private const float MaximumAimYaw = 0.9f;

    private readonly record struct Track(int Bone, int Index, bool Head, bool Additive, Limb Limb);
    private enum Limb { Body, LeftArm, RightArm, Legs }
    // A looping clip with a clock for each arm and one for the legs, so the whole of him never repeats.
    private sealed record Loop(Animation Clip, List<Track> Tracks);
    // Everything here goes back to rest before the movement animation runs, because no clip keys it.
    private sealed record Arm(int Shoulder, int Upper, int Lower, int Hand, int[] Fingers, float Side)
    {
        // How he held on last, so letting go opens from there while his head turns away.
        public readonly Quaternion[] Held = new Quaternion[3];
        // Where the last tick of a pull left it.
        public readonly Quaternion[] Drawn = new Quaternion[3];
    }

    private sealed record Leg(int Upper, int Lower, int Foot, float Side)
    {
        // Where the last tick of a recoil left it.
        public readonly Quaternion[] Drawn = new Quaternion[3];
    }

    private readonly TonguePose _pose = new();
    private readonly List<Track> _shotTracks = [];
    private Node3D _model;
    private Skeleton3D _skeleton;
    private Transform3D _modelRest;
    private Animation _shot;
    private readonly SwingStruggle _struggle = new();
    private readonly PullStruggle _drag = new();
    private Loop _kickBehind, _kickUnder, _kickAhead, _look, _limp, _reach, _brake, _bolt, _tug;
    private Arm[] _arms;
    private int _leftLeg, _rightLeg, _leftEye, _rightEye;
    private int[] _soles;
    private int _hips;
    private float _tugWeight;
    private bool _armsDrawn;
    private bool _thrashed;
    private int _chest;
    private int _neck;
    private int _head;
    private Basis _headRest;
    private Vector3 _mouthInHead, _lipsInHead;
    private float _headWeight;
    private float _gripWeight;
    private Vector3 _headAim = Vector3.Back;
    private int _shotCount;
    private Vector3 _target = Vector3.Back;

    private readonly TongueRecoil _recoil = new();
    private bool _wasOut; // The tongue was out of his mouth a tick ago.
    private Leg[] _legs;
    private bool _legsDrawn;
    private Basis _hipsRest;

    private readonly SwingPose _swing = new();
    private readonly HatFlip _hat = new();
    private readonly HatFlop _flop = new();
    private readonly WoolSwing _wool = new();
    private MeshInstance3D _sweater;
    private int _firstWool; // Number of its first swinging blend shape. The ones before it fit poses.
    private float _hatWave; // Seconds the hat has flown behind him.
    private int _hatShots;
    private int _emptyCount;
    private float _hatHop; // Seconds left of the little hop when he has no shot left.
    private readonly List<Track> _behindTracks = [], _underTracks = [], _aheadTracks = [], _catchTracks = [], _leapTracks = [];
    private Animation _behind, _under, _ahead, _catch, _leap;
    private MeshInstance3D _hatMesh;
    private Transform3D _headBind;
    private Basis _chestRest;
    private bool _fromHook; // Until his head is back from a hook, it must not turn him round to look at it.
    private Quaternion _swingTilt = Quaternion.Identity;

    public float SwingWeight => _swing.Weight;
    /// <summary>-1 is legs behind him, 1 is legs up ahead.</summary>
    public float SwingLegs => _swing.Legs;
    public float LeapWeight => _swing.LeapWeight;
    /// <summary>Radians the hat is flipped back.</summary>
    public float HatAngle => _hat.Angle;
    public float ShotWeight => _pose.ShotWeight;
    public float PullWeight => _pose.PullWeight;
    /// <summary>How far a shot has him shoved back, about 1 at its height.</summary>
    public float RecoilAmount => _recoil.Active ? _recoil.Kick.Length() * ShotRecoil * Strength : 0f;
    /// <summary>What he is doing about hanging there.</summary>
    public SwingStruggle.Beat Beat => _struggle.Current;
    public string BeatName => _struggle.Current.ToString();
    /// <summary>Adds what he is going through, so his face goes with it.</summary>
    public FaceChoice.Situation Describe(FaceChoice.Situation now) => now with
    {
        Beat = SwingFrenzy > 0f && Strength > 0f ? _struggle.Current : null,
        Fighting = PullFrenzy > 0f && Strength > 0f, Tugging = _drag.To == PullStruggle.Way.Tug, Squashed = _drag.Squash * Strength > 0.12f
    };
    /// <summary>How he is fighting the pull: Brake, Bolt or Tug.</summary>
    public string PullName => _drag.To.ToString();
    public float LeftGrip => Mathf.Max(_struggle.LeftHand, _tugWeight);
    public float RightGrip => Mathf.Max(_struggle.RightHand, _tugWeight);
    public float Squash => _drag.Squash;

    public void Setup(Node3D model, AnimationLibrary library)
    {
        _model = model;
        _modelRest = model.Transform;
        _shot = library.GetAnimation("Tongue_Shot");
        _skeleton = (Skeleton3D)model.FindChildren("*", "Skeleton3D", true, false)[0];
        _chest = _skeleton.FindBone("mixamorig_Spine1");
        _neck = _skeleton.FindBone("mixamorig_Neck");
        _head = _skeleton.FindBone("mixamorig_Head");
        Transform3D headRest = _skeleton.GetBoneGlobalRest(_head);
        _headRest = headRest.Basis.Orthonormalized();
        _mouthInHead = headRest.AffineInverse() * _skeleton.GetBoneGlobalRest(_skeleton.FindBone("Jaw")).Origin;
        // Between the open lips, where the drawn tongue comes out.
        _lipsInHead = headRest.AffineInverse() * (headRest * _mouthInHead + new Vector3(0f, -0.01f, 0.2f));
        ReadTracks(_shot, _shotTracks);
        ReadTracks(_behind = SwingClips.GetAnimation("Swing_Behind"), _behindTracks);
        ReadTracks(_under = SwingClips.GetAnimation("Swing_Under"), _underTracks);
        ReadTracks(_ahead = SwingClips.GetAnimation("Swing_Ahead"), _aheadTracks);
        ReadTracks(_catch = SwingClips.GetAnimation("Swing_Catch"), _catchTracks);
        ReadTracks(_leap = SwingClips.GetAnimation("Swing_Leap"), _leapTracks);
        _kickBehind = ReadLoop("Kick_Behind");
        _kickUnder = ReadLoop("Kick_Under");
        _kickAhead = ReadLoop("Kick_Ahead");
        _look = ReadLoop("Struggle_Look");
        _limp = ReadLoop("Struggle_Limp");
        _reach = ReadLoop("Struggle_Reach");
        _brake = ReadLoop("Pull_Brake");
        _bolt = ReadLoop("Pull_Bolt");
        _tug = ReadLoop("Pull_Tug");
        _arms = [FindArm("Left", 1f), FindArm("Right", -1f)];
        _leftLeg = _skeleton.FindBone("mixamorig_LeftUpLeg");
        _rightLeg = _skeleton.FindBone("mixamorig_RightUpLeg");
        _leftEye = _skeleton.FindBone("EyeL");
        _rightEye = _skeleton.FindBone("EyeR");
        _hips = _skeleton.FindBone("mixamorig_Hips");
        _soles = [_skeleton.FindBone("mixamorig_LeftFoot"), _skeleton.FindBone("mixamorig_RightFoot"),
            _skeleton.FindBone("mixamorig_LeftToe_End"), _skeleton.FindBone("mixamorig_RightToe_End")];
        _legs = [FindLeg("Left", 1f), FindLeg("Right", -1f)];
        _hipsRest = _skeleton.GetBoneGlobalRest(_hips).Basis.Orthonormalized();
        _hatMesh = model.FindChild("NewfieHat", true, false) as MeshInstance3D;
        if (_hatMesh != null)
            HatBend.Prepare(_hatMesh);
        _sweater = model.FindChild("NewfieSweater", true, false) as MeshInstance3D;
        if (_sweater != null)
            _firstWool = SweaterBend.Prepare(_sweater);
        _headBind = headRest;
        _chestRest = _skeleton.GetBoneGlobalRest(_chest).Basis.Orthonormalized();
        // The shot keeps the legs of the run, jump or crouch below it.
        _shotTracks.RemoveAll(track => !IsUpperBody(track.Bone));
    }

    /// <summary>Put the model back where the movement animation expects it.</summary>
    public void Clear()
    {
        _model.Transform = _modelRest;
        if (!_thrashed)
            return;
        _thrashed = false;
        foreach (Arm arm in _arms)
        {
            _skeleton.SetBonePoseScale(arm.Upper, Vector3.One);
            foreach (int finger in arm.Fingers)
                _skeleton.ResetBonePose(finger);
        }
        _skeleton.SetBonePoseScale(_leftLeg, Vector3.One);
        _skeleton.SetBonePoseScale(_rightLeg, Vector3.One);
        _skeleton.SetBonePoseScale(_leftEye, Vector3.One);
        _skeleton.SetBonePoseScale(_rightEye, Vector3.One);
        _skeleton.SetBonePosePosition(_head, _skeleton.GetBoneRest(_head).Origin);
    }

    public void Reset()
    {
        _pose.Reset();
        _swing.Reset();
        _struggle.Reset();
        _drag.Reset();
        _recoil.Reset();
        _legsDrawn = false;
        _tugWeight = 0f;
        _armsDrawn = false;
        _hat.Reset();
        _flop.Reset();
        _hatWave = 0f;
        _wool.Reset();
        ShowWool();
        _hatHop = 0f;
        if (_hatMesh != null)
        {
            _hatMesh.Transform = Transform3D.Identity;
            _flop.Bend.Show(_hatMesh);
        }
        _headWeight = 0f;
        _fromHook = false;
        _swingTilt = Quaternion.Identity;
        Clear();
    }

    /// <param name="gripWeight">How much a wall or ledge pose owns the hands. Only the head reacts then.</param>
    public void Apply(TongueGrapple tongue, bool pulling, float gripWeight, float delta)
    {
        _gripWeight = gripWeight;
        var body = (PlayerController)tongue.GetParent();
        bool fired = tongue.ShotCount != _shotCount;
        _shotCount = tongue.ShotCount;
        // Dragged along the floor counts too: he skids.
        pulling |= tongue.IsAttached && tongue.Hook == null;
        _pose.Advance(fired, pulling, tongue.PullRemaining, delta, new TonguePose.Settings(
            ShotAttack, ShotDuration, ShotRelease, PullAttack, PullRelease, PullSettleDistance));
        _drag.Advance(pulling, body.IsWallSliding, delta, PullFrenzy, WallSplat);
        ApplySwing(tongue, body, fired, delta);
        ApplyShotAndPull(tongue, body, pulling, fired);
        ApplyRecoil(tongue, body, fired, delta);
    }

    private void ApplyShotAndPull(TongueGrapple tongue, PlayerController body, bool pulling, bool fired)
    {
        // The jolt of the catch cuts the shot's recoil short.
        float shotWeight = _pose.ShotWeight * (1f - _swing.Weight) * Strength;
        float pullWeight = _pose.PullWeight * Strength;
        float squash = _drag.Squash * Strength;
        _tugWeight = 0f;
        if (shotWeight <= 0f && pullWeight <= 0f)
        {
            if (squash != 0f)
                Flatten(squash);
            return;
        }

        // The last pull step is short and can point anywhere, so keep the earlier heading.
        if (pulling && tongue.PullOffset.LengthSquared() > 0.25f)
            _target = tongue.PullOffset.Normalized();
        else if (fired)
            _target = tongue.ShotDirection;
        Vector3 local = (_model.GetParent<Node3D>().GlobalBasis.Inverse() * _target).Normalized();
        float pitch = Mathf.Asin(Mathf.Clamp(local.Y, -1f, 1f));
        float yaw = Mathf.Abs(local.Y) > 0.98f ? 0f : Mathf.Atan2(local.X, local.Z);

        float bodyWeight = 1f - _gripWeight;
        // The recoil has arms of its own.
        float clipWeight = shotWeight * (1f - 0.8f * Mathf.Min(1f, ShotRecoil) * bodyWeight);
        Layer(_shot, _shotTracks, Mathf.Min(_pose.ShotTime, (float)_shot.Length), clipWeight, bodyWeight);
        float chestShare = 0.35f * bodyWeight * shotWeight * (1f - pullWeight);
        Turn(_chest, Mathf.Clamp(pitch, -MaximumAimPitch, MaximumAimPitch) * chestShare, Mathf.Clamp(yaw, -MaximumAimYaw, MaximumAimYaw) * chestShare);
        if (pullWeight > 0f)
            ApplyPull(body, pitch, pullWeight);
        if (squash != 0f)
            Flatten(squash);
    }

    // The shot goes one way and he goes the other. On his feet he sits back into bent knees and stumbles. In the air
    // nothing holds him, so all of him is thrown over, legs first.
    private void ApplyRecoil(TongueGrapple tongue, PlayerController body, bool fired, float delta)
    {
        bool isOut = !tongue.CanFire;
        bool home = _wasOut && !isOut;
        _wasOut = isOut;
        if (ShotRecoil <= 0f || Strength <= 0f)
        {
            _recoil.Reset();
            _legsDrawn = false;
            return;
        }
        // Onto something right at his feet there is no pull to speak of, so the kick shows in full.
        bool caught = body.IsSwinging || _pose.PullWeight > 0.3f;
        _recoil.Advance(fired, tongue.ShotDirection, caught, home, !body.IsOnFloor(), delta);
        float amount = ShotRecoil * Strength * (1f - _gripWeight);
        bool low = body.IsOnFloor() && body.GameplayState is PlayerMovement.MovementState.Sliding or PlayerMovement.MovementState.Crouching;
        if (low)
            amount *= 0.55f; // He is near the floor already.
        if (!_recoil.Active || amount <= 0f)
        {
            _legsDrawn = false;
            return;
        }

        // As he will be drawn: he turns round for a shot far to the side, after this.
        Node3D parent = _model.GetParent<Node3D>();
        Basis toLocal = parent.GlobalBasis.Orthonormalized().Inverse();
        float turned = isOut ? TonguePose.BodyYaw((toLocal * tongue.ShotDirection).Normalized(), HeadMaximumYaw) * (1f - _gripWeight) : 0f;
        toLocal = new Basis(Vector3.Up, -turned) * toLocal;
        Vector3 kick = toLocal * _recoil.Kick * amount, limbs = toLocal * _recoil.Limbs * amount;
        float air = _recoil.Air, ground = 1f - air, side = _recoil.Side;
        // Thrown sideways he would tip his shoulder into his own tongue, so that part is smaller.
        var level = new Vector3(kick.X * 0.6f, 0f, kick.Z);
        float shove = level.Length(), up = Mathf.Max(0f, kick.Y), down = Mathf.Max(0f, -kick.Y);

        Transform3D toParent = parent.GlobalTransform.AffineInverse() * _skeleton.GlobalTransform;
        System.Span<Transform3D> feet = stackalloc Transform3D[2];
        for (int i = 0; i < 2; i++)
            feet[i] = toParent * _skeleton.GetBoneGlobalPose(_legs[i].Foot);

        // Shooting down he goes up, not over. Leaning back would lay his throat on his own tongue.
        float over = Mathf.Max(0f, 1f + 2f * Mathf.Min(0f, tongue.ShotDirection.Y));

        // His back arrives before his arms and legs, and whips forward before they are home.
        Turn(_chest, Mathf.Clamp((kick.Z - limbs.Z) * 0.7f, -0.5f, 0.5f) * over, 0f);

        float running = Mathf.Clamp(new Vector2(body.Velocity.X, body.Velocity.Z).Length() / Mathf.Max(body.MoveSpeed, 0.1f), 0f, 1f) * ground;
        float tip = Mathf.Min(Mathf.DegToRad(Mathf.Lerp(24f, 50f, air)) * shove * over, Mathf.DegToRad(75f));
        Vector3 axis = shove > 0.0001f ? Vector3.Up.Cross(-level / shove).Normalized() : Vector3.Right;
        float twist = Mathf.DegToRad(Mathf.Lerp(14f, 10f, air)) * side * new Vector2(limbs.Y, limbs.Z).Length() - Mathf.DegToRad(10f) * kick.X;
        float roll = Mathf.DegToRad(Mathf.Lerp(5f, 14f, air)) * side * new Vector2(limbs.Y, limbs.Z).Length();
        // Shoved up he gets longer, any other way he is squashed.
        float squash = Mathf.Clamp(_recoil.Squash * amount * 0.12f + 0.16f * kick.Y, -0.25f, 0.4f);
        Basis shape = new Basis(axis, tip) * new Basis(Vector3.Up, twist) * new Basis(Vector3.Back, roll)
            * Basis.FromScale(new Vector3(1f + squash * 0.6f, 1f - squash, 1f + squash * 0.6f));
        Vector3 pivot = Vector3.Up * Mathf.Lerp(0.35f, LeanPivot.Y, air);
        Vector3 moved = -level * Mathf.Lerp(0.2f, 0.32f, air)
            + Vector3.Up * (Mathf.Lerp(0.32f, 0.5f, air) * down - Mathf.Lerp(0.2f, 0.3f, air) * up - 0.1f * ground * shove);
        _model.Transform = new Transform3D(shape, pivot - shape * pivot + moved) * _model.Transform;

        float loose = Mathf.Min(1f, limbs.Length());
        Swell(loose);
        // Once he is hauled off, the pull has his arms and legs at once.
        float own = 1f - _pose.PullWeight;
        ThrowArms(limbs, loose * own);
        if (air > 0f)
            ThrowLegs(limbs, loose * air * own);
        if (ground <= 0f)
        {
            KeepLegsWhole(delta);
            return;
        }
        toParent = parent.GlobalTransform.AffineInverse() * _skeleton.GlobalTransform;
        float free = amount * (1f - running); // While he runs his feet stay with the run.
        for (int i = 0; i < 2; i++)
        {
            Vector3 step = toLocal * (i == 0 ? _recoil.LeftStep : _recoil.RightStep);
            var back = new Vector3(step.X, 0f, step.Z);
            Transform3D foot = feet[i];
            // Back, and wider apart.
            foot.Origin += back * (0.26f * free) + Vector3.Right * (_legs[i].Side * 0.12f * free * back.Length())
                + Vector3.Up * (0.08f * free * step.Y + 0.4f * down);
            Plant(_legs[i], toParent, foot, ground * Mathf.Min(1f, 8f * (kick.Length() + limbs.Length() + step.Length())), loose);
        }
        KeepLegsWhole(delta);
    }

    // A straight leg folds a long way for a small drop, so a second shot could snap his knees in one tick.
    private void KeepLegsWhole(float delta)
    {
        foreach (Leg leg in _legs)
            for (int i = 0; i < 3; i++)
            {
                int bone = i == 0 ? leg.Upper : i == 1 ? leg.Lower : leg.Foot;
                Quaternion now = _skeleton.GetBonePoseRotation(bone).Normalized();
                float turned = _legsDrawn ? leg.Drawn[i].AngleTo(now) : 0f, most = MaximumLegTurn * delta;
                // The yank of a pull is meant to snap.
                if (turned > most && _pose.PullWeight <= 0f)
                    _skeleton.SetBonePoseRotation(bone, now = leg.Drawn[i].Slerp(now, most / turned).Normalized());
                leg.Drawn[i] = now;
            }
        _legsDrawn = true;
    }

    private void Swell(float amount)
    {
        foreach (Arm arm in _arms)
            Grow(arm.Upper, ThrashSize);
        Grow(_leftLeg, ThrashSize);
        Grow(_rightLeg, ThrashSize);
        Grow(_leftEye, EyeBulge);
        Grow(_rightEye, EyeBulge);
        _thrashed = true;
        void Grow(int bone, float size)
        {
            if (_skeleton.GetBonePoseScale(bone).X < Mathf.Lerp(1f, size, amount))
                _skeleton.SetBonePoseScale(bone, Vector3.One * Mathf.Lerp(1f, size, amount));
        }
    }

    // He is shoved from under his own arms, so they stay behind toward the shot, then go round once for balance.
    private void ThrowArms(Vector3 limbs, float weight)
    {
        Basis chest = _skeleton.GetBoneGlobalPose(_chest).Basis.Orthonormalized() * _chestRest.Inverse();
        float up = Mathf.Max(0f, limbs.Y), down = Mathf.Max(0f, -limbs.Y);
        foreach (Arm arm in _arms)
        {
            float round = Mathf.Tau * (_recoil.Whirl / 0.34f + 0.1f * (1f - arm.Side * _recoil.Side));
            Vector3 way = new Vector3(arm.Side * 1.1f + 0.3f * limbs.X, 0.1f + 0.3f * _recoil.Air + 0.9f * up - 0.8f * down, 0.55f * limbs.Z)
                + new Vector3(0f, Mathf.Sin(round), Mathf.Cos(round)) * 0.4f;
            Point(arm.Upper, arm.Lower, chest * way.Normalized(), weight);
            Point(arm.Lower, arm.Hand, chest * (way + new Vector3(0f, 0.35f * Mathf.Sin(round - 1f), 0.35f * limbs.Z)).Normalized(), weight);
        }
    }

    // Level: both feet fly out ahead. Up: folded under him, knees wide. Down: heels tucked up behind.
    private void ThrowLegs(Vector3 limbs, float weight)
    {
        Basis hips = _skeleton.GetBoneGlobalPose(_hips).Basis.Orthonormalized() * _hipsRest.Inverse();
        float ahead = Mathf.Max(0f, limbs.Z) + 0.3f * Mathf.Abs(limbs.X), behind = Mathf.Max(0f, -limbs.Z), up = Mathf.Max(0f, limbs.Y), down = Mathf.Max(0f, -limbs.Y);
        foreach (Leg leg in _legs)
        {
            float uneven = leg.Side * _recoil.Side; // One leg goes higher than the other.
            Vector3 thigh = new Vector3(0.95f * leg.Side, -0.3f + 0.12f * uneven, 0.7f) * ahead + new Vector3(0.4f * leg.Side, -0.7f, -0.5f) * behind
                + new Vector3(0.95f * leg.Side, 0.15f, 0.45f) * up + new Vector3(0.8f * leg.Side, -0.3f, 0.35f) * down;
            Vector3 shin = new Vector3(0.8f * leg.Side, -0.2f + 0.2f * uneven, 0.7f) * ahead + new Vector3(0.2f * leg.Side, -0.4f, -0.9f) * behind
                + new Vector3(0.45f * leg.Side, -0.9f, -0.1f) * up + new Vector3(0.25f * leg.Side, 0.1f, -1f) * down;
            if (thigh.LengthSquared() < 1e-6f || shin.LengthSquared() < 1e-6f)
                continue;
            Point(leg.Upper, leg.Lower, hips * thigh.Normalized(), weight);
            Point(leg.Lower, leg.Foot, hips * shin.Normalized(), weight);
        }
    }

    // Turns a bone so the next joint lies this way from it.
    private void Point(int bone, int next, Vector3 way, float weight)
    {
        Transform3D from = _skeleton.GetBoneGlobalPose(bone);
        Quaternion turn = Shortest((_skeleton.GetBoneGlobalPose(next).Origin - from.Origin).Normalized(), way);
        SetGlobalRotation(bone, turn * from.Basis.Orthonormalized().GetRotationQuaternion(), weight);
    }

    // The foot stays where the movement put it, however far his hips are shoved. The knee takes up the difference.
    private void Plant(Leg leg, Transform3D toParent, Transform3D foot, float weight, float wide)
    {
        Quaternion upper = _skeleton.GetBonePoseRotation(leg.Upper), lower = _skeleton.GetBonePoseRotation(leg.Lower), sole = _skeleton.GetBonePoseRotation(leg.Foot);
        Transform3D inside = toParent.AffineInverse();
        Vector3 hip = _skeleton.GetBoneGlobalPose(leg.Upper).Origin, knee = _skeleton.GetBoneGlobalPose(leg.Lower).Origin;
        Vector3 ankle = _skeleton.GetBoneGlobalPose(leg.Foot).Origin;
        // A straight leg does not say which way its knee goes, so forward always counts a little.
        Vector3 bend = (knee - (hip + ankle) * 0.5f) * (4f / hip.DistanceTo(ankle)) + Vector3.Back * 0.2f;
        Bend(leg.Upper, leg.Lower, leg.Foot, inside * foot.Origin, bend + new Vector3(leg.Side * wide, 0f, 0.3f * wide));
        SetGlobalRotation(leg.Foot, (inside.Basis * foot.Basis).Orthonormalized().GetRotationQuaternion(), 1f);
        _skeleton.SetBonePoseRotation(leg.Upper, upper.Slerp(_skeleton.GetBonePoseRotation(leg.Upper), weight).Normalized());
        _skeleton.SetBonePoseRotation(leg.Lower, lower.Slerp(_skeleton.GetBonePoseRotation(leg.Lower), weight).Normalized());
        _skeleton.SetBonePoseRotation(leg.Foot, sole.Slerp(_skeleton.GetBonePoseRotation(leg.Foot), weight).Normalized());
    }

    // Heels out, leaning back, everything going at once. He is going there anyway.
    private void ApplyPull(PlayerController body, float pitch, float weight)
    {
        float steep = Mathf.SmoothStep(0.6f, 1.2f, pitch); // Straight up there is nothing to brake against, so he kicks.
        float brake = _drag.Share(PullStruggle.Way.Brake), bolt = _drag.Share(PullStruggle.Way.Bolt), tug = _drag.Share(PullStruggle.Way.Tug);
        // One after the other, each over what is already there, so the shares come out right.
        LayerLoop(_brake, _drag.LegClock, _drag.LeftArmClock, _drag.RightArmClock, weight, weight, weight);
        float boltOver = bolt / Mathf.Max(brake + bolt, 0.001f);
        LayerLoop(_bolt, _drag.LegClock, _drag.LeftArmClock, _drag.RightArmClock, weight * boltOver, weight * boltOver, weight * boltOver);
        LayerLoop(_tug, _drag.LegClock, _drag.LeftArmClock, _drag.LeftArmClock, weight * tug, weight * tug, weight * tug);
        LayerLoop(_kickUnder, _drag.LegClock, 0f, 0f, weight * steep, weight * steep * 0.5f, 0f);
        Layer(_catch, _catchTracks, 0f, weight * _drag.Snap, 1f);
        _tugWeight = Mathf.SmoothStep(0.4f, 1f, tug * (1f - _drag.Snap)) * weight;
        Thrash(weight * Mathf.Min(1f, PullFrenzy));
        Bulge(weight * Mathf.Lerp(0.6f, 1f, _drag.Snap));

        float lean = PullStruggle.Lean(pitch, PullLeanBack) * (1f - _drag.Snap);
        lean += Mathf.DegToRad(13f) * tug * PullFrenzy * Mathf.Sin(Mathf.Tau * _drag.LegClock); // Heave, heave.
        Basis tip = new Basis(Vector3.Right, lean * weight) * new Basis(Vector3.Up, _drag.Twist * weight) * new Basis(Vector3.Back, _drag.Roll * weight);
        float stretch = PullStretch * weight * (1f + _drag.Snap);
        Basis shape = tip * Basis.FromScale(new Vector3(1f - stretch * 0.5f, 1f + stretch, 1f - stretch * 0.5f));
        _model.Transform = new Transform3D(shape, LeanPivot - shape * LeanPivot) * _modelRest;
        if (body.IsOnFloor())
            StandOnHeels(weight);
    }

    // The lowest part of him rests on the floor however far he leans.
    private void StandOnHeels(float weight)
    {
        Node3D parent = _model.GetParent<Node3D>();
        float lowest = float.PositiveInfinity;
        foreach (int toe in _soles)
            lowest = Mathf.Min(lowest, Height(toe) - SoleHeight);
        lowest = Mathf.Min(lowest, Height(_hips) - SeatHeight); // Or he slides along on his backside.
        _model.Position += Vector3.Up * (-lowest * weight);
        float Height(int bone) => (parent.GlobalTransform.AffineInverse() * _skeleton.GlobalTransform * _skeleton.GetBoneGlobalPose(bone).Origin).Y;
    }

    // Flat against the wall in front of him, wide and tall for a moment.
    private void Flatten(float squash)
    {
        Basis shape = Basis.FromScale(new Vector3(1f + squash * 0.35f, 1f + squash * 0.2f, 1f - squash * 0.7f));
        _model.Transform = new Transform3D(shape, WallPivot - shape * WallPivot) * _model.Transform;
    }

    private void Bulge(float amount)
    {
        Vector3 size = Vector3.One * Mathf.Lerp(1f, EyeBulge, amount);
        _skeleton.SetBonePoseScale(_leftEye, size);
        _skeleton.SetBonePoseScale(_rightEye, size);
        _thrashed = true;
    }

    private void Thrash(float amount)
    {
        Vector3 size = Vector3.One * Mathf.Lerp(1f, ThrashSize, amount);
        foreach (Arm arm in _arms)
            _skeleton.SetBonePoseScale(arm.Upper, size);
        _skeleton.SetBonePoseScale(_leftLeg, size);
        _skeleton.SetBonePoseScale(_rightLeg, size);
        _thrashed = true;
    }

    /// <summary>
    /// Points the open mouth at the tongue's tip for as long as the tongue is out, whatever the body is doing.
    /// Call last, once the model is in its final place for the tick.
    /// </summary>
    /// <param name="facing">Yaw the frog is facing in the world.</param>
    public void AimHead(TongueGrapple tongue, float facing, float delta)
    {
        bool tongueOut = !tongue.CanFire;
        // Leaping off a hook he looks where he is going at once. The hook is behind him by then.
        bool letGo = _fromHook && !((PlayerController)tongue.GetParent()).IsSwinging;
        _headWeight = tongueOut && !letGo ? 1f : Mathf.MoveToward(_headWeight, 0f, delta / HeadRelease);
        float weight = Mathf.SmoothStep(0f, 1f, _headWeight) * Strength;
        if (_headWeight <= 0f)
            _fromHook = false;
        if (weight > 0f)
            TurnHead(tongue, tongueOut, facing, weight, letGo);
        HoldTongue(tongue);
        KeepArmsWhole(delta);
        PoseHat(tongue, tongueOut, delta);
        SwingSweater((PlayerController)tongue.GetParent(), tongueOut, delta);
    }

    private void TurnHead(TongueGrapple tongue, bool tongueOut, float facing, float weight, bool letGo)
    {
        // Hanging, his whole body tips with the tongue, so the head only ever looks up it.
        Basis upright = _fromHook ? new Basis(_swingTilt) * new Basis(Vector3.Up, facing + _struggle.Twist * _swing.Weight * 0.5f) : new Basis(Vector3.Up, facing);
        // Turning the head moves the mouth, so settle on the line from where the mouth ends up.
        for (int pass = 0; pass < 2; pass++)
        {
            Vector3 mouth = _skeleton.GlobalTransform * (_skeleton.GetBoneGlobalPose(_head) * _mouthInHead);
            Vector3 toTip = tongue.Tip - mouth;
            // Too close to give a steady direction, such as when the tongue is almost home.
            if (tongueOut && toTip.LengthSquared() > 0.36f)
                _headAim = toTip.Normalized();
            Vector3 aim = upright.Inverse() * _headAim;
            if (pass == 0 && !_fromHook)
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
            Quaternion toward = TonguePose.ShortestTurn(TonguePose.LimitDown(aim, HeadMaximumDown));
            // The hook is far behind by now. Come back over the top, never the short way through his own chest.
            Basis look = new(letGo ? Quaternion.Identity.Slerp(toward, weight) : toward);
            float hold = letGo ? Mathf.SmoothStep(0f, 0.35f, weight) : weight;
            Basis world = upright * look * new Basis(Vector3.Right, -MouthDrop) * _headRest;
            Quaternion target = (_skeleton.GlobalBasis.Orthonormalized().Inverse() * world).GetRotationQuaternion();
            if (pass == 0)
            {
                // The neck takes half of the turn, so the skin bends over two joints.
                Quaternion head = _skeleton.GetBoneGlobalPose(_head).Basis.Orthonormalized().GetRotationQuaternion();
                Quaternion half = Quaternion.Identity.Slerp((target * head.Inverse()).Normalized(), 0.5f * hold);
                SetGlobalRotation(_neck, half * _skeleton.GetBoneGlobalPose(_neck).Basis.Orthonormalized().GetRotationQuaternion(), 1f);
            }
            SetGlobalRotation(_head, target, hold);
        }
    }

    // He hangs from the mouth, so the body follows the tongue and the legs swing under it like a weight.
    private void ApplySwing(TongueGrapple tongue, PlayerController body, bool fired, float delta)
    {
        bool swinging = body.IsSwinging;
        _fromHook = swinging || (_fromHook && !fired);
        _swing.Advance(swinging, body.IsLeaping, body.SwingAhead, body.SwingSpeedAhead, body.Velocity.Y, delta,
            new SwingPose.Settings(SwingBlend, SwingRelease, SwingLegAngle, SwingLegTrail, SwingCatchHold, SwingStretch,
                LeapHold, LeapTuckSpeed));
        _struggle.Advance(swinging, body.SwingAhead, body.SwingSpeedAhead, delta, SwingFrenzy);
        if (_struggle.Slipped)
            _swing.Jolt(SlipJolt * SwingFrenzy);

        Node3D parent = _model.GetParent<Node3D>();
        var target = Quaternion.Identity;
        if (swinging)
        {
            Vector3 up = (tongue.Tip - parent.ToGlobal(LeanPivot)).Normalized();
            float tilt = Vector3.Up.AngleTo(up);
            if (tilt > 0.001f)
                target = Quaternion.Identity.Slerp(new Quaternion(Vector3.Up, up), SwingPose.Lean(tilt, SwingLean, SwingDroop) / tilt);
        }
        // A little late, like a weight on a string. It also softens the catch.
        _swingTilt = _swingTilt.Slerp(target, 1f - Mathf.Exp(-14f * delta)).Normalized();
        float weight = Mathf.SmoothStep(0f, 1f, _swing.Weight) * Strength;
        float leap = Mathf.SmoothStep(0f, 1f, _swing.LeapWeight) * Strength;
        if (weight > 0f)
        {
            (float behind, float ahead) = SwingPose.Mix(_swing.Legs);
            Layer(_under, _underTracks, _swing.Paddle, weight, 1f);
            Layer(_behind, _behindTracks, _swing.Paddle, weight * behind, 1f);
            Layer(_ahead, _aheadTracks, _swing.Paddle, weight * ahead, 1f);
            float legs = weight * _struggle.Legs, arms = weight * _struggle.Arms;
            float step = _struggle.LegClock, left = _struggle.LeftArmClock, right = _struggle.RightArmClock;
            LayerLoop(_kickUnder, step, left, right, legs, legs, arms);
            LayerLoop(_kickBehind, step, left, right, legs * behind, legs * behind, 0f);
            LayerLoop(_kickAhead, step, left, right, legs * ahead, legs * ahead, 0f);
            LayerLoop(_limp, _swing.Paddle, _swing.Paddle, _swing.Paddle, 0f, weight * _struggle.Limp, weight * _struggle.Limp);
            LayerLoop(_look, step, step, step, weight * _struggle.Look, weight * _struggle.Look, weight * _struggle.Look);
            LayerArm(_reach, Limb.LeftArm, left, weight * _struggle.LeftHand);
            LayerArm(_reach, Limb.RightArm, right, weight * _struggle.RightHand);
            Layer(_catch, _catchTracks, Mathf.Min(_swing.CatchTime, (float)_catch.Length), weight * _swing.Catch, 1f);
            Thrash(weight * Mathf.Max(_struggle.Arms, _swing.Catch));
            Bulge(weight * Mathf.Lerp(0.35f * _struggle.Arms, 1f, _swing.Catch));
            Vector3 neck = _skeleton.GetBoneRest(_head).Origin;
            _skeleton.SetBonePosePosition(_head, neck + neck.Normalized() * (NeckStretch * weight * (1f + _swing.Catch)));
        }
        if (leap > 0f)
            Layer(_leap, _leapTracks, _swing.LeapTime, leap, 1f);

        // He writhes about the tongue like something on a hook.
        float twist = _struggle.Twist * weight, roll = _struggle.Roll * weight;
        bool upright = _swingTilt.AngleTo(Quaternion.Identity) < 0.002f;
        if (upright && !swinging)
            _swingTilt = Quaternion.Identity;
        if (Strength <= 0f || (_swingTilt == Quaternion.Identity && _swing.Stretch == 0f && weight == 0f))
            return;
        Basis turn = parent.GlobalBasis.Orthonormalized();
        Basis tip = turn.Inverse() * new Basis(Quaternion.Identity.Slerp(_swingTilt, Strength)) * turn * new Basis(Vector3.Up, twist) * new Basis(Vector3.Back, roll);
        float stretch = _swing.Stretch * Strength;
        Basis shape = tip * Basis.FromScale(new Vector3(1f - stretch * 0.5f, 1f + stretch, 1f - stretch * 0.5f));
        _model.Transform = new Transform3D(shape, LeanPivot - shape * LeanPivot) * _modelRest;
    }

    // From behind, the hat is all the player sees of his head, so it gets out of the way of the shot.
    private void PoseHat(TongueGrapple tongue, bool tongueOut, float delta)
    {
        if (_hatMesh == null)
            return;
        Transform3D head = _skeleton.GetBoneGlobalPose(_head) * _headBind.AffineInverse();
        Vector3 up = _skeleton.GetBoneGlobalPose(_chest).Basis.Orthonormalized() * _chestRest.Inverse() * Vector3.Up;
        Vector3 back = _skeleton.GetBoneGlobalPose(_chest).Basis.Orthonormalized() * _chestRest.Inverse() * Vector3.Forward;
        Vector3 crown = head.Basis.Orthonormalized() * Vector3.Up;
        float tipped = Mathf.Max(0f, Mathf.Atan2(crown.Dot(back), crown.Dot(up)));
        if (tongue.EmptyCount != _emptyCount)
            _hatHop = HatHopTime;
        _emptyCount = tongue.EmptyCount;
        _hatHop = Mathf.Max(0f, _hatHop - delta);
        float open = !tongueOut && _hatHop > 0f ? HatHop * Strength : tongueOut ? Mathf.Clamp(HatOpen, 0f, Mathf.Max(0f, HatMaximumBack - tipped)) * Strength : 0f;
        if (_swing.Weight > 0f && open > 0f)
            open += 0.12f * Mathf.Sin(Mathf.Tau * _swing.Paddle) * _swing.Weight;
        // It never hangs still behind him, but the strap keeps it off his back.
        float limit = Mathf.Max(open, HatMaximumBack - tipped);
        if (tongueOut && HatFloppy > 0f)
            open = Mathf.Min(limit, open + (0.09f * Mathf.Sin(_hatWave * 31f) + 0.06f * Mathf.Sin(_hatWave * 19f) + 0.08f * _flop.Luck - 0.08f) * HatFloppy);
        _hatWave = tongueOut ? _hatWave + delta : 0f;
        _hat.Throw(open, limit + 0.05f, HatFloppy, delta);

        Transform3D world = _skeleton.GlobalTransform * head;
        var body = (PlayerController)tongue.GetParent();
        bool fired = tongue.ShotCount != _hatShots;
        _hatShots = tongue.ShotCount;
        if (_hat.Slap > 0f)
            _flop.Slap(_hat.Slap);
        float thrown = Mathf.SmoothStep(0f, 1.2f, _hat.Angle);
        _flop.Advance(new HatFlop.Motion(world.Basis.Orthonormalized().GetRotationQuaternion(), world * HatMiddle, body.CarriedVelocity, fired,
            body.IsOnFloor() && !tongueOut && body.Velocity.LengthSquared() < 0.04f),
            thrown, HatFloppy * Strength, new HatFlop.Settings(HatWeight, HatWind, HatReach, HatLean), delta);
        _flop.Bend.Show(_hatMesh);
        if (_hat.Angle <= 0f && _flop.AtRest)
        {
            _hatMesh.Transform = Transform3D.Identity;
            return;
        }
        Basis flip = new Basis(Vector3.Up, _flop.Aside) * new Basis(Vector3.Right, -_hat.Angle);
        _hatMesh.Transform = head * new Transform3D(flip, HatHinge - flip * HatHinge) * _flop.Seat() * head.AffineInverse();
    }

    // After everything else has moved him, so the wool feels his recoil, his struggle and his pull too.
    private void SwingSweater(PlayerController body, bool tongueOut, float delta)
    {
        if (_sweater == null)
            return;
        float fitted = 0f;
        for (int shape = 0; shape < _firstWool; shape++)
            fitted = Mathf.Max(fitted, _sweater.GetBlendShapeValue(shape));
        bool onFloor = body.IsOnFloor();
        _wool.Advance(new WoolSwing.Motion(Part(_hips), Part(_arms[0].Lower), Part(_arms[1].Lower), body.CarriedVelocity,
            onFloor && !tongueOut && body.Velocity.LengthSquared() < 0.04f, onFloor && !tongueOut, Mathf.Min(1f, fitted), Mathf.SmoothStep(0.6f, 1.8f, _hat.Angle) * (1f + _swing.Weight)),
            SweaterSwing * Strength, new WoolSwing.Settings(SweaterWeight, SweaterWind), delta);
        ShowWool();

        WoolSwing.Part Part(int bone)
        {
            Transform3D world = _skeleton.GlobalTransform * _skeleton.GetBoneGlobalPose(bone);
            Basis rest = _skeleton.GetBoneGlobalRest(bone).Basis.Orthonormalized();
            return new((world.Basis.Orthonormalized() * rest.Inverse()).GetRotationQuaternion(), world.Origin);
        }
    }

    private void ShowWool()
    {
        if (_sweater == null)
            return;
        for (int shape = 0; shape < SweaterBend.Count; shape++)
            _sweater.SetBlendShapeValue(_firstWool + shape, _wool.Shape[shape]);
    }

    /// <summary>For the checks: how strong each shape of <see cref="SweaterBend"/> is.</summary>
    public float[] SweaterShape() => _wool.Shape.ToArray();

    /// <summary>Where a point of the hat in the rest pose is bent to, before the hat itself moves.</summary>
    public Vector3 BendHat(Vector3 point) => _flop.Bend.Move(point);

    /// <summary>The same for the whole hat, for the checks.</summary>
    public Vector3[] BendHatPoints(Vector3[] points) => System.Array.ConvertAll(points, _flop.Bend.Move);

    /// <summary>For the checks: metres it is off his head, then the bends at the back, front, left, right and crown.</summary>
    public float[] HatShape() => [_flop.Lift, _flop.Bend.Back, _flop.Bend.Front, _flop.Bend.Left, _flop.Bend.Right, _flop.Bend.Squash];

    /// <summary>True when it lies on his head just as it was modelled.</summary>
    public bool HatAtRest => _hat.Angle == 0f && _flop.AtRest;

    // Going from one way of fighting to the next can cross the point where a blend turns the other way round. The arms
    // take a few ticks over it instead of jumping. The yank itself is left alone.
    private void KeepArmsWhole(float delta)
    {
        bool fighting = _pose.PullWeight > 0f && _gripWeight <= 0f && Strength > 0f;
        foreach (Arm arm in _arms)
        {
            int[] joints = [arm.Upper, arm.Lower, arm.Hand];
            for (int i = 0; i < joints.Length && fighting; i++)
            {
                Quaternion now = _skeleton.GetBonePoseRotation(joints[i]).Normalized();
                float turned = arm.Drawn[i].AngleTo(now), most = MaximumArmTurn * delta;
                if (_armsDrawn && _drag.Snap <= 0f && turned > most)
                    _skeleton.SetBonePoseRotation(joints[i], now = arm.Drawn[i].Slerp(now, most / turned).Normalized());
                arm.Drawn[i] = now;
            }
        }
        _armsDrawn = fighting;
    }

    // Hands on his own tongue, just past his lips. Last, because it needs the head where it will be drawn.
    private void HoldTongue(TongueGrapple tongue)
    {
        if (LeftGrip <= 0f && RightGrip <= 0f || Strength <= 0f)
            return;
        Transform3D toBody = _skeleton.GlobalTransform.AffineInverse();
        Vector3 lips = toBody * (_skeleton.GlobalTransform * (_skeleton.GetBoneGlobalPose(_head) * _lipsInHead));
        Vector3 along = (toBody * tongue.Tip - lips).Normalized();
        // His own left, square to the tongue.
        Vector3 across = _skeleton.GetBoneGlobalPose(_chest).Basis.Orthonormalized() * _chestRest.Inverse() * Vector3.Right;
        across = (across - along * across.Dot(along)).Normalized();
        Grab(_arms[0], LeftGrip * Strength, tongue.IsAttached, lips, along, across, 0f);
        Grab(_arms[1], RightGrip * Strength, tongue.IsAttached, lips, along, across, 0.045f);
        _thrashed = true;
    }

    private void Grab(Arm arm, float grip, bool holding, Vector3 lips, Vector3 along, Vector3 across, float higher)
    {
        if (grip <= 0f)
            return;
        float ease = Mathf.SmoothStep(0f, 1f, grip);
        float size = Mathf.Lerp(_skeleton.GetBonePoseScale(arm.Upper).X, GrabSize, ease);
        _skeleton.SetBonePoseScale(arm.Upper, Vector3.One * size);
        foreach (int finger in arm.Fingers)
        {
            Quaternion rest = _skeleton.GetBoneRest(finger).Basis.GetRotationQuaternion().Normalized();
            _skeleton.SetBonePoseRotation(finger, rest * new Quaternion(Vector3.Right, FingerCurl * ease));
        }
        int[] joints = [arm.Upper, arm.Lower, arm.Hand];
        Quaternion[] free = [_skeleton.GetBonePoseRotation(arm.Upper), _skeleton.GetBonePoseRotation(arm.Lower), _skeleton.GetBonePoseRotation(arm.Hand)];
        if (holding)
        {
            Reach(arm, lips, along, across, higher, size);
            for (int i = 0; i < joints.Length; i++)
                arm.Held[i] = _skeleton.GetBonePoseRotation(joints[i]);
        }
        for (int i = 0; i < joints.Length; i++)
            // A shot that was let go before he ever got a hand on it leaves nothing to ease away from.
            if (arm.Held[i].IsNormalized())
                _skeleton.SetBonePoseRotation(joints[i], free[i].Slerp(arm.Held[i], ease).Normalized());
    }

    private void Reach(Arm arm, Vector3 lips, Vector3 along, Vector3 across, float higher, float size)
    {
        Vector3 side = across * arm.Side;
        float slip = _swing.Weight > 0f ? _struggle.Slip : 0f;
        Vector3 wrist = lips + along * (GrabReach + higher + slip) + side * (0.05f * size);
        // Elbows out, so he makes a diamond from behind.
        Bend(arm.Upper, arm.Lower, arm.Hand, wrist, side - along * 0.35f);
        Quaternion hand = _skeleton.GetBoneGlobalPose(arm.Hand).Basis.Orthonormalized().GetRotationQuaternion();
        Vector3 points = hand * Vector3.Up;
        SetGlobalRotation(arm.Hand, Shortest(points, (-side + along * 0.35f).Normalized()) * hand, 1f);
    }

    // Two bones to a point. Works from the pose that is there, so the sleeves never wind up.
    private void Bend(int root, int middle, int end, Vector3 wrist, Vector3 elbowWay)
    {
        Vector3 shoulder = _skeleton.GetBoneGlobalPose(root).Origin, elbow = _skeleton.GetBoneGlobalPose(middle).Origin;
        Vector3 hand = _skeleton.GetBoneGlobalPose(end).Origin;
        float upper = shoulder.DistanceTo(elbow), lower = elbow.DistanceTo(hand);
        Vector3 reach = wrist - shoulder;
        float length = Mathf.Clamp(reach.Length(), Mathf.Abs(upper - lower) + 0.01f, (upper + lower) * 0.995f);
        Vector3 way = reach.Normalized();
        Vector3 pole = (elbowWay - way * elbowWay.Dot(way)).Normalized();
        float cosine = Mathf.Clamp((upper * upper + length * length - lower * lower) / (2f * upper * length), -1f, 1f);
        Vector3 bent = way * cosine + pole * Mathf.Sqrt(1f - cosine * cosine);
        Quaternion turn = _skeleton.GetBoneGlobalPose(root).Basis.Orthonormalized().GetRotationQuaternion();
        SetGlobalRotation(root, Shortest((elbow - shoulder).Normalized(), bent) * turn, 1f);
        elbow = _skeleton.GetBoneGlobalPose(middle).Origin;
        hand = _skeleton.GetBoneGlobalPose(end).Origin;
        turn = _skeleton.GetBoneGlobalPose(middle).Basis.Orthonormalized().GetRotationQuaternion();
        Vector3 goal = shoulder + way * length;
        SetGlobalRotation(middle, Shortest((hand - elbow).Normalized(), (goal - elbow).Normalized()) * turn, 1f);
    }

    private static Quaternion Shortest(Vector3 from, Vector3 to)
    {
        Vector3 axis = from.Cross(to);
        return axis.LengthSquared() < 1e-9f ? Quaternion.Identity : new Quaternion(axis.Normalized(), from.AngleTo(to));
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

    private void LayerLoop(Loop loop, float turn, float left, float right, float legs, float body, float arms)
    {
        if (legs <= 0f && body <= 0f && arms <= 0f)
            return;
        float length = (float)loop.Clip.Length;
        foreach (Track track in loop.Tracks)
        {
            (float time, float weight) = track.Limb switch
            {
                Limb.Legs => (turn, legs), Limb.LeftArm => (left, arms), Limb.RightArm => (right, arms), _ => (turn, body)
            };
            if (weight > 0f)
                Blend(loop.Clip, track, Mathf.PosMod(time, 1f) * length, weight);
        }
    }

    private void LayerArm(Loop loop, Limb arm, float time, float weight)
    {
        if (weight <= 0f)
            return;
        foreach (Track track in loop.Tracks)
            if (track.Limb == arm)
                Blend(loop.Clip, track, Mathf.PosMod(time, 1f) * (float)loop.Clip.Length, weight);
    }

    private void Blend(Animation clip, Track track, float time, float weight) =>
        _skeleton.SetBonePoseRotation(track.Bone, _skeleton.GetBonePoseRotation(track.Bone)
            .Slerp(clip.RotationTrackInterpolate(track.Index, time).Normalized(), weight).Normalized());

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
            tracks.Add(new Track(bone, index, head, head || name.Contains("Spine"), LimbOf(name)));
        }
    }

    private static Limb LimbOf(string bone) => bone.Contains("Leg") || bone.Contains("Foot") || bone.Contains("Toe") ? Limb.Legs
        : !(bone.Contains("Shoulder") || bone.Contains("Arm") || bone.Contains("Hand")) ? Limb.Body
        : bone.Contains("Left") ? Limb.LeftArm : Limb.RightArm;

    private Loop ReadLoop(string name)
    {
        var loop = new Loop(SwingClips.GetAnimation(name), []);
        ReadTracks(loop.Clip, loop.Tracks);
        return loop;
    }

    private Arm FindArm(string side, float sign)
    {
        int Bone(string name) => _skeleton.FindBone($"mixamorig_{side}{name}");
        return new Arm(Bone("Shoulder"), Bone("Arm"), Bone("ForeArm"), Bone("Hand"),
            [Bone("HandIndex1"), Bone("HandIndex2"), Bone("HandPinky1"), Bone("HandPinky2"), Bone("HandThumb1"), Bone("HandThumb2")], sign);
    }

    private Leg FindLeg(string side, float sign)
    {
        int Bone(string name) => _skeleton.FindBone($"mixamorig_{side}{name}");
        return new Leg(Bone("UpLeg"), Bone("Leg"), Bone("Foot"), sign);
    }

    private bool IsUpperBody(int bone)
    {
        int spine = _skeleton.FindBone("mixamorig_Spine");
        while (bone >= 0 && bone != spine)
            bone = _skeleton.GetBoneParent(bone);
        return bone == spine;
    }
}
