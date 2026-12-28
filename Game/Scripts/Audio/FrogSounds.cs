using System.Collections.Generic;
using Godot;
using static PlayerMovement.MovementState;

/// <summary>
/// Plays the frog's sounds. It only listens: gameplay signals for moments that leave no trace,
/// his state for the rest, and his animated feet (and the ugly stick) for anything that must match the pose.
/// Runs after the controller each tick because it is its child.
/// </summary>
public partial class FrogSounds : Node
{
    /// <summary>Every sound started, for checks and debugging.</summary>
    [Signal] public delegate void PlayedEventHandler(StringName sound);

    [ExportGroup("Footsteps")]
    [Export(PropertyHint.Range, "-40,6,0.5")] public float StepDb { get; set; } = -6f;
    [Export(PropertyHint.Range, "1,1.5,0.01")] public float StepPitchRange { get; set; } = 1.14f;
    /// <summary>A toe must rise above this (metres over his origin) before its next step counts.</summary>
    [Export(PropertyHint.Range, "0,0.6,0.005")] public float StepLiftHeight { get; set; } = 0.16f;
    [Export(PropertyHint.Range, "0,0.3,0.005")] public float StepContactHeight { get; set; } = 0.095f;
    [Export(PropertyHint.Range, "0,10,0.1")] public float MinimumStepSpeed { get; set; } = 1.5f;
    [ExportGroup("Movement")]
    [Export(PropertyHint.Range, "-40,6,0.5")] public float MovementDb { get; set; } = -4f;
    [Export(PropertyHint.Range, "1,1.5,0.01")] public float MovementPitchRange { get; set; } = 1.07f;
    [Export(PropertyHint.Range, "-40,6,0.5")] public float ScrapeLoopDb { get; set; } = -8f;
    /// <summary>Falling slower than this makes no landing sound.</summary>
    [Export(PropertyHint.Range, "0,20,0.5")] public float MinimumLandingSpeed { get; set; } = 3f;
    /// <summary>A jump lands at about 12 m/s.</summary>
    [Export(PropertyHint.Range, "5,35,0.5")] public float HardLandingSpeed { get; set; } = 17f;
    [ExportGroup("Tongue")]
    [Export(PropertyHint.Range, "-40,6,0.5")] public float TongueDb { get; set; } = -2f;
    [Export(PropertyHint.Range, "1,1.5,0.01")] public float TonguePitchRange { get; set; } = 1.06f;
    [Export(PropertyHint.Range, "-40,6,0.5")] public float PullLoopDb { get; set; } = -6f;
    [ExportGroup("Hits")]
    [Export(PropertyHint.Range, "-40,6,0.5")] public float HitDb { get; set; } = -3f;
    [Export(PropertyHint.Range, "1,1.5,0.01")] public float HitPitchRange { get; set; } = 1.08f;
    [ExportGroup("Idle")]
    [Export(PropertyHint.Range, "-40,6,0.5")] public float IdleDb { get; set; } = -8f;
    [Export(PropertyHint.Range, "1,1.5,0.01")] public float IdlePitchRange { get; set; } = 1.05f;

    private const float TeleportDistance = 2.5f;
    private const float StepGap = 0.12f;

    private readonly Dictionary<StringName, AudioStreamPlayer> _shots = new();
    private AudioStreamPlayer _slide, _wallSlide, _pull;
    private PlayerController _player;
    private TongueGrapple _tongue;
    private AnimationNodeStateMachinePlayback _playback;
    private Skeleton3D _skeleton;
    private Node3D _props, _stick, _beater;
    private int _leftToe, _rightToe;
    private FootContact _left, _right, _boot, _strike;

    private Vector3 _position;
    private PlayerMovement.MovementState _state;
    private bool _started, _grounded = true, _attached, _shotLive, _slipped;
    private int _shotCount;
    private int _emptyCount;
    private float _fallSpeed, _stepWait, _pullTime;

    public override void _Ready()
    {
        _player = GetParent<PlayerController>();
        _player.LedgeKicked += (_, _) => Play("ledge_climb"); // On the kick, not on the squash before it.
        _tongue = _player.GetNode<TongueGrapple>("TongueGrapple");
        var tree = _player.GetNode<AnimationTree>("AnimationTree");
        _playback = tree.Get("parameters/Movement/playback").As<AnimationNodeStateMachinePlayback>();
        Node model = tree.GetNode(tree.RootNode);
        _skeleton = model.GetNode<Skeleton3D>("SmartRigArmature/Skeleton3D");
        _leftToe = _skeleton.FindBone("mixamorig_LeftToeBase");
        _rightToe = _skeleton.FindBone("mixamorig_RightToeBase");
        _props = model.GetNode<Node3D>("IdleProps");
        _stick = _props.GetNode<Node3D>("UglyStick");
        _beater = _props.GetNode<Node3D>("Beater");

        Add("step", StepDb, StepPitchRange);
        foreach (string name in new[] { "jump", "long_jump", "somersault", "air_dash", "wall_kick", "skid",
                     "land_soft", "land_hard", "ledge_grab", "ledge_climb" })
            Add(name, MovementDb, MovementPitchRange);
        foreach (string name in new[] { "tongue_shot", "tongue_stick", "tongue_miss", "tongue_slip", "tongue_return", "tongue_empty", "zip" })
            Add(name, TongueDb, TonguePitchRange);
        foreach (string name in new[] { "bounce", "hurt" })
            Add(name, HitDb, HitPitchRange);
        foreach (string name in new[] { "stick_thump", "stick_hit", "tap" })
            Add(name, IdleDb, IdlePitchRange);
        _slide = AddLoop("slide");
        _wallSlide = AddLoop("wall_slide");
        _pull = AddLoop("tongue_pull");
        AddSwingSounds();

        _player.Jumped += OnJumped;
        _player.Bounced += () => Play("bounce");
        _player.Knocked += () => Play("hurt");
        _tongue.SlippedOff += () => { _slipped = true; Play("tongue_slip"); };
        _tongue.Returned += () => Play("tongue_return");
    }

    private void Add(string name, float volumeDb, float pitchRange)
    {
        var player = new AudioStreamPlayer
        {
            Name = name,
            Stream = SoundBank.Takes(name, pitchRange),
            VolumeDb = volumeDb,
            Bus = SoundBank.Sfx,
            MaxPolyphony = 2 // Repeats overlap their own tail once, and no more.
        };
        AddChild(player);
        _shots[name] = player;
    }

    private AudioStreamPlayer AddLoop(string name)
    {
        var player = new AudioStreamPlayer { Name = name + "_loop", Stream = SoundBank.Loop(name), Bus = SoundBank.Sfx };
        AddChild(player);
        return player;
    }

    private void Play(StringName name)
    {
        _shots[name].Play();
        EmitSignal(SignalName.Played, name);
    }

    private void OnJumped(int kind)
    {
        if ((PlayerController.JumpKind)kind == PlayerController.JumpKind.SwingLeap)
            PlayRelease();
        else
            Play((PlayerController.JumpKind)kind switch
            {
                PlayerController.JumpKind.Long => "long_jump",
                PlayerController.JumpKind.Somersault => "somersault",
                PlayerController.JumpKind.WallKick => "wall_kick",
                _ => "jump"
            });
    }

    public override void _PhysicsProcess(double delta)
    {
        float step = (float)delta;
        Vector3 position = _player.GlobalPosition;
        bool grounded = _player.IsOnFloor();
        PlayerMovement.MovementState state = _player.GameplayState;
        // A reset or return pad moves him without a sound.
        if (!_started || position.DistanceTo(_position) > TeleportDistance)
        {
            _started = true;
            _grounded = grounded;
            _state = state;
            _fallSpeed = 0f;
            _left.Reset();
            _right.Reset();
            ResetSwingSounds();
        }
        float speed = new Vector2(_player.Velocity.X, _player.Velocity.Z).Length();
        _stepWait = Mathf.Max(0f, _stepWait - step);

        UpdateBody(grounded, state);
        UpdateTongue(step);
        UpdateSwing(step, grounded, state);
        UpdateFeet(grounded, state, speed);

        bool sliding = state == Sliding && grounded && speed > 1f;
        SoundBank.Fade(_slide, sliding, ScrapeLoopDb + Mathf.LinearToDb(Mathf.Clamp(speed / 10f, 0.3f, 1f)), step);
        SoundBank.Fade(_wallSlide, _player.IsWallSliding && !grounded, ScrapeLoopDb, step, 0.03f);

        _position = position;
        _grounded = grounded;
        _state = state;
        _fallSpeed = grounded ? 0f : Mathf.Max(0f, -_player.Velocity.Y);
    }

    private void UpdateBody(bool grounded, PlayerMovement.MovementState state)
    {
        bool wasOnLedge = _state is LedgeCatch or LedgeHang or LedgeClimb;
        if (grounded && !_grounded && !wasOnLedge && _fallSpeed >= MinimumLandingSpeed)
        {
            Play(_fallSpeed >= HardLandingSpeed ? "land_hard" : "land_soft");
            _stepWait = StepGap; // The landing is the first step.
        }
        if (state == _state)
            return;
        if (state == TurnaroundSkid)
            Play("skid");
        else if (state == AirDash)
            Play("air_dash");
        else if (state == LedgeCatch && !wasOnLedge)
            Play("ledge_grab");
    }

    private void UpdateTongue(float delta)
    {
        if (_tongue.EmptyCount != _emptyCount)
        {
            _emptyCount = _tongue.EmptyCount;
            Play("tongue_empty");
        }
        if (_tongue.ShotCount != _shotCount)
        {
            _shotCount = _tongue.ShotCount;
            Play("tongue_shot");
            _shotLive = true;
        }
        // A slick surface can refuse the shot on the tick it was fired.
        if (_slipped)
            _shotLive = _slipped = false;

        bool attached = _tongue.IsAttached;
        if (attached && !_attached)
        {
            if (_tongue.Hook != null)
                PlayCatch(_tongue.Hook);
            else
                Play(_tongue.Catch != null ? "zip" : "tongue_stick");
            _shotLive = false;
            _pullTime = 0f;
        }
        else if (_shotLive && !_tongue.IsExtending && !attached)
        {
            _shotLive = false;
            if (!_tongue.CanFire) // A reset leaves the tongue ready, and silent.
                Play("tongue_miss");
        }
        _attached = attached;

        _pullTime += delta;
        _pull.PitchScale = 0.9f + 0.5f * Mathf.Min(_pullTime, 1f); // Stretches tighter as it goes.
        SoundBank.Fade(_pull, attached && _tongue.Hook == null, PullLoopDb, delta, 0.04f);
    }

    private float Height(int bone) =>
        (_skeleton.GlobalTransform * _skeleton.GetBoneGlobalPose(bone).Origin).Y - _player.GlobalPosition.Y;

    private void UpdateFeet(bool grounded, PlayerMovement.MovementState state, float speed)
    {
        StringName node = _playback.GetCurrentNode();
        bool dancing = node == "Flourish";
        float leftHeight = Height(_leftToe);
        float rightHeight = Height(_rightToe);
        // Both feet are always tracked, so a step can't be owed from earlier.
        bool left = _left.Update(leftHeight, StepLiftHeight, StepContactHeight);
        bool right = _right.Update(rightHeight, StepLiftHeight, StepContactHeight);
        if (left || right)
        {
            if (dancing && !_props.Visible)
                Play("tap");
            else if (!dancing && grounded && state == Normal && speed > MinimumStepSpeed && _stepWait <= 0f)
            {
                Play("step");
                _stepWait = StepGap;
            }
        }

        if (!dancing || !_props.Visible)
        {
            _boot.Reset();
            _strike.Reset();
            return;
        }
        // Ugly stick: the boot meets the floor, and the beater drops back onto the pole.
        float origin = _player.GlobalPosition.Y;
        if (_boot.Update(_stick.GlobalPosition.Y - origin, 0.03f, 0.006f))
            Play("stick_thump");
        if (_strike.Update(_beater.GlobalPosition.Y - origin, 0.66f, 0.65f))
            Play("stick_hit");
    }
}
