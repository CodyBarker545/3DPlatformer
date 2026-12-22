using Godot;
public partial class PlayerController : CharacterBody3D
{
    [Export] public float MoveSpeed = 10f;
    [Export] public float Acceleration = 55.0f;
    [Export] public float Deceleration = 65.0f;
    [Export] public float JumpVelocity = 10.0f;
    [Export] public float Gravity = 24.0f;
    [Export(PropertyHint.Range, "0.1,4,0.05")] public float FallGravityMultiplier = 1.4f;
    [Export] public float TurnSpeed = 16.0f;
    [Export] public float AirAcceleration = 55.0f;
    [Export] public float AirDeceleration = 10.0f;
    [Export] public float SlideFriction = 12.0f;
    [Export] public float SlideMinimumEntrySpeed = 4.0f;
    [Export] public float SlideMinimumExitSpeed = 0.75f;
    [Export] public float SlideSteeringDegrees = 60.0f;
    [Export] public float LongJumpHorizontalSpeed = 17.0f;
    [Export] public float LongJumpVerticalVelocity = 5.8f;
    [Export] public float LongJumpSteeringDegrees = 60.0f;
    [Export] public float LongJumpMaximumSteeringAngle = 35.0f;
    [Export(PropertyHint.Range, "0.1,2,0.05")] public float LongJumpGravityScale = 0.75f;
    [ExportGroup("Jump Feel")]
    [Export(PropertyHint.Range, "0,0.5,0.01")] public float CoyoteTime = 0.12f;
    [Export(PropertyHint.Range, "0,0.3,0.01")] public float JumpBufferTime = 0.12f;
    [Export(PropertyHint.Range, "0.1,1,0.05")] public float JumpCutMultiplier = 0.5f;
    [Export] public float MaximumFallSpeed = 35f;
    [ExportGroup("Wall Jump")]
    [Export(PropertyHint.Range, "0.1,30,0.1")] public float WallJumpVerticalVelocity = 12.5f;
    [Export(PropertyHint.Range, "0.1,30,0.1")] public float WallJumpHorizontalVelocity = 9f;
    [Export(PropertyHint.Range, "0,0.5,0.01")] public float WallJumpControlLock = 0.15f;
    [Export(PropertyHint.Range, "0,0.5,0.01")] public float WallRecontactCooldown = 0.12f;
    [Export(PropertyHint.Range, "0,0.7,0.01")] public float MaximumWallNormalY = 0.3f;
    [Export(PropertyHint.Range, "0,0.3,0.01")] public float WallJumpBufferTime = 0.08f;
    [Export(PropertyHint.Range, "0.05,0.5,0.01")] public float WallSlideDuration = 0.24f;
    [Export(PropertyHint.Range, "0.5,10,0.1")] public float WallSlideFallSpeed = 3.5f;
    [ExportGroup("Turnaround Skid")]
    [Export(PropertyHint.Range, "0.1,20,0.1")] public float SkidMinimumSpeed = 4.5f;
    [Export(PropertyHint.Range, "-1,-0.01,0.01")] public float SkidReversalDot = -0.65f;
    [Export(PropertyHint.Range, "0,80,0.1")] public float SkidDeceleration = 18f;
    [Export(PropertyHint.Range, "0,0.5,0.01")] public float SkidMinimumDuration = 0.12f;
    [Export(PropertyHint.Range, "0,0.75,0.01")] public float SkidMaximumDuration = 0.35f;
    [ExportGroup("Side Somersault")]
    [Export(PropertyHint.Range, "0.1,30,0.1")] public float SomersaultVerticalVelocity = 13.5f;
    [Export(PropertyHint.Range, "0,20,0.1")] public float SomersaultHorizontalSpeed = 5.5f;
    [Export(PropertyHint.Range, "0,60,0.1")] public float SomersaultAirAcceleration = 8f;
    [Export] private AnimationLibrary _turnaroundAnimations;
    [ExportGroup("Air Dash")]
    [Export(PropertyHint.Range, "0,30,0.1")] public float AirDashSpeed = 17f;
    [Export(PropertyHint.Range, "0,0.6,0.01")] public float AirDashDuration = 0.26f;
    [Export(PropertyHint.Range, "0,10,0.1")] public float AirDashDownwardSpeed = 2.5f;
    [Export] private AnimationLibrary _airDashAnimations;
    [ExportGroup("Idle")]
    /// <summary>Seconds of standing still before the Jig plays. Zero turns it off.</summary>
    [Export(PropertyHint.Range, "0,60,0.5")] public float FlourishDelay = 8f;
    [Export] private AnimationLibrary _idleAnimations;
    /// <summary>Tongue shot, tongue pull, wall slide and ledge hang.</summary>
    [Export] private AnimationLibrary _actionAnimations;
    [Export] private AnimationLibrary _groundAnimations;
    [ExportGroup("Movement Debug")]
    [Export] public bool DebugTurnaroundMovement;

    private readonly record struct WallContact(Rid Collider, Vector3 Direction)
    {
        // A single collider can supply multiple walls, including both sides of a corridor.
        public bool Matches(WallContact other) => Collider == other.Collider
            && Direction.Dot(other.Direction) > 0.5f;
    }

    private float _jumpBufferRemaining;
    private float _wallJumpBufferRemaining;
    private float _wallJumpControlRemaining;
    private float _wallRecontactRemaining;
    private WallContact? _wallContact;
    private WallContact? _lastJumpWall;
    private WallContact? _wallSlideFace;
    private float _wallSlideRemaining;
    private float _wallSlidePoseWeight;
    private MeshInstance3D _sweater;
    private int _sweaterHang = -1;
    private float _sweaterHangWeight;
    private int _sweaterSlide = -1;
    private float _slidePoseWeight;
    private Vector3 _wallSlideOutward;
    private readonly KinematicCollision3D _wallSlideProbe = new();
    private bool _separatedFromJumpWall;
    private bool _jumpCutConsumed;
    private readonly PlayerMovement _movement = new();
    public PlayerMovement.MovementState GameplayState => _movement.State;
    public bool IsWallSliding => _wallSlideRemaining > 0f && _wallSlideFace.HasValue;
    public PlayerMovement.Settings MovementSettings => new(
        MoveSpeed, Acceleration, Deceleration, JumpVelocity, Gravity,
        AirAcceleration,
        SlideFriction, SlideMinimumEntrySpeed, SlideMinimumExitSpeed,
        SlideSteeringDegrees, LongJumpHorizontalSpeed, LongJumpVerticalVelocity,
        LongJumpSteeringDegrees, LongJumpMaximumSteeringAngle, LongJumpGravityScale,
        CoyoteTime: CoyoteTime, FallGravityMultiplier: FallGravityMultiplier, AirDeceleration: AirDeceleration,
        SkidMinimumSpeed: SkidMinimumSpeed, SkidReversalDot: SkidReversalDot,
        SkidDeceleration: SkidDeceleration, SkidMinimumDuration: SkidMinimumDuration,
        SkidMaximumDuration: SkidMaximumDuration, SomersaultVerticalVelocity: SomersaultVerticalVelocity,
        SomersaultHorizontalSpeed: SomersaultHorizontalSpeed, SomersaultAirAcceleration: SomersaultAirAcceleration,
        AirDashSpeed: AirDashSpeed, AirDashDuration: AirDashDuration, AirDashDownwardSpeed: AirDashDownwardSpeed);
    private Node3D _mesh;
    private float _visualYaw;
    private Camera3D _camera;
    private ThirdPersonCamera _cameraArm;
    private TongueGrapple _tongue;
    private TongueBodyPose _tonguePose;
    private FrogFace _face;
    private bool _resting;
    private CanvasLayer _aimHud;
    private float _lastHorizontalKeyDirection;
    private float _lastVerticalKeyDirection;
    private bool _tongueRequested;
    private AnimationTree _animationTree;
    private AnimationNodeStateMachinePlayback _animationPlayback;
    private PlayerAnimationState _animationState = PlayerAnimationState.Locomotion;
    private double _jumpStartDuration;
    private double _landingDuration;
    private double _crouchTransitionDuration;
    private double _somersaultDuration;
    private float _flourishDuration;
    private readonly IdleFlourish _idleFlourish = new();
    private float _skidLean;
    private float _locomotionBlend;
    private const float AnimationStationarySpeed = 0.1f;
    private const float AnimationBlendRate = 8.0f;
    private const float FallingVelocityThreshold = -0.1f;
    private const string LocomotionBlendParameter = "parameters/Movement/Locomotion/blend_position";
    private const string RunningPaceParameter = "parameters/Movement/Locomotion/1/Pace/scale";
    public enum PlayerAnimationState
    {
        Locomotion,
        JumpStart,
        JumpRise,
        Falling,
        Landing,
        CrouchEnter,
        CrouchIdle,
        CrouchExit,
        TurnaroundSkid,
        SideSomersault,
        AirDash,
        Flourish
    }
    public override void _Ready()
    {
        _cameraArm = GetNode<ThirdPersonCamera>("CameraPivot/SpringArm3D");
        _camera = _cameraArm.GetNode<Camera3D>("Camera3D");
        _mesh = GetNode<Node3D>("VisualRoot");
        _visualYaw = _mesh.Rotation.Y;
        _tongue = GetNode<TongueGrapple>("TongueGrapple");
        ReadyLedgeMovement();
        _aimHud = GetNode<CanvasLayer>("TongueAimHUD");
        _animationTree = GetNode<AnimationTree>("AnimationTree");
        AnimationPlayer animationPlayer = _animationTree.GetNode<AnimationPlayer>(_animationTree.AnimPlayer);
        animationPlayer.AddAnimationLibrary("turnaround", _turnaroundAnimations);
        animationPlayer.AddAnimationLibrary("air_dash", _airDashAnimations);
        animationPlayer.AddAnimationLibrary("idle", _idleAnimations);
        animationPlayer.AddAnimationLibrary("action", _actionAnimations);
        animationPlayer.AddAnimationLibrary("ground", _groundAnimations);
        _tonguePose = GetNode<TongueBodyPose>("TongueBodyPose");
        _tonguePose.Setup(_animationTree.GetNode<Node3D>(_animationTree.RootNode), _actionAnimations);
        _face = GetNode<FrogFace>("FrogFace");
        _face.Setup(_animationTree.GetNode<Node3D>(_animationTree.RootNode));
        _sweater = _mesh.FindChild("NewfieSweater", true, false) as MeshInstance3D;
        _sweaterHang = _sweater?.FindBlendShapeByName("Hang") ?? -1;
        _sweaterSlide = _sweater?.FindBlendShapeByName("Slide") ?? -1;
        // The model's "Idle" clip is the Jig, cleaned up to loop in place.
        _flourishDuration = (float)animationPlayer.GetAnimation("Idle").Length;
        _jumpStartDuration = animationPlayer.GetAnimation("action/Frog_Jump_Start").Length;
        _landingDuration = animationPlayer.GetAnimation("action/Frog_Landing").Length;
        _somersaultDuration = animationPlayer.GetAnimation("turnaround/Side_Somersault").Length;
        _crouchTransitionDuration = ((AnimationNodeAnimation)
            ((AnimationNodeStateMachine)((AnimationNodeBlendTree)_animationTree.TreeRoot)
                .GetNode("Movement")).GetNode("CrouchEnter")).TimelineLength;
        _animationPlayback = _animationTree.Get("parameters/Movement/playback")
            .As<AnimationNodeStateMachinePlayback>();
        _animationPlayback.Start("Locomotion");
        _animationTree.Set(LocomotionBlendParameter, 0.0f);
        _animationTree.Advance(0.0);
        _tongue.CaptureShotOrigin();
        if (OS.IsDebugBuild())
            AddChild(new MovementTuningMenu());
    }
    public override void _Input(InputEvent @event)
    {
        if (@event is not InputEventKey)
            return;

        if (@event.IsActionPressed("move_left"))
            _lastHorizontalKeyDirection = -1f;
        else if (@event.IsActionPressed("move_right"))
            _lastHorizontalKeyDirection = 1f;

        if (@event.IsActionPressed("move_forward"))
            _lastVerticalKeyDirection = -1f;
        else if (@event.IsActionPressed("move_backward"))
            _lastVerticalKeyDirection = 1f;
    }

    public override void _UnhandledInput(InputEvent @event)
    {
        if (IsHoldingLedge)
        {
            _ledgeClimbPressed |= @event.IsActionPressed("move_forward");
            _ledgeDropPressed |= @event.IsActionPressed("move_backward");
        }
        if (Input.MouseMode == Input.MouseModeEnum.Captured && _camera.Current
            && @event.IsActionPressed("tongue_grapple"))
            _tongueRequested = true;
    }

    public override void _Process(double delta)
    {
        _aimHud.Visible = _camera.Current && Input.MouseMode == Input.MouseModeEnum.Captured;
    }

    public override void _PhysicsProcess(double delta)
    {
        // Floor and wall contacts come from the previous MoveAndSlide.
        bool wasGrounded = IsOnFloor();
        float step = (float)delta;
        bool typing = MovementTuningMenu.IsTyping;
        bool jumpPressed = !typing && Input.IsActionJustPressed("jump");
        _jumpBufferRemaining = jumpPressed ? JumpBufferTime : Mathf.Max(0f, _jumpBufferRemaining - step);
        _wallJumpBufferRemaining = jumpPressed ? WallJumpBufferTime : Mathf.Max(0f, _wallJumpBufferRemaining - step);
        _wallRecontactRemaining = Mathf.Max(0f, _wallRecontactRemaining - step);
        _wallSlideRemaining = Mathf.Max(0f, _wallSlideRemaining - step);
        UpdateLedgeRegrab(step);

        if (_ledge.HasValue && GlobalPosition.DistanceSquaredTo(_lastLedgePosition) > 0.001f)
            LeaveLedge();

        if (IsHoldingLedge && jumpPressed && _ledge is Ledge ledge && LedgeStillExists(ledge))
        {
            LeaveLedge(applyDropCooldown: false);
            JumpFromWall(ledge.Wall, step);
            return;
        }

        if (!wasGrounded && IsWallSliding && (jumpPressed || _wallJumpBufferRemaining > 0f)
            && _wallSlideFace is WallContact wall && _wallContact is WallContact contact
            && contact.Matches(wall))
        {
            JumpFromWall(wall, step);
            return;
        }

        if (_tongueRequested && !IsClimbingLedge && _tongue.CanFire
            && Input.MouseMode == Input.MouseModeEnum.Captured)
        {
            Vector3 aimPoint = _tongue.GetAimPoint(_camera);
            if (!IsHoldingLedge)
                FaceDirection(aimPoint - GlobalPosition, 1f);
            _tongue.FireAtReticle(aimPoint, _camera);
        }
        _tongueRequested = false;

        _tongue.Advance(step);
        bool wasAttached = _tongue.IsAttached;
        if (_tongue.TryGetPullVelocity(step, MaximumWallNormalY, out Vector3 pullVelocity))
        {
            if (_ledge.HasValue)
                LeaveLedge(applyDropCooldown: false);
            PullWithTongue(step, pullVelocity, wasGrounded);
            return;
        }

        if (_ledge.HasValue && AdvanceLedge(step))
            return;

        if (wasAttached)
            Velocity = Vector3.Zero;

        Vector2 input = ReadMovementInput();
        Vector3 wishDirection = CalculateCameraRelativeMovement(
            input, _camera.GlobalBasis.X, -_camera.GlobalBasis.Z, 1.0f
        );
        Vector3 dashDirection = Vector3.Zero;
        if (!wasGrounded && !typing && Input.IsActionJustPressed("air_dash")
            && _animationState != PlayerAnimationState.SideSomersault)
        {
            dashDirection = wishDirection == Vector3.Zero
                ? new Vector3(Mathf.Sin(_visualYaw), 0f, Mathf.Cos(_visualYaw)) : wishDirection;
        }
        bool wasSliding = GameplayState == PlayerMovement.MovementState.Sliding;
        float airControl = 1f;
        if (!wasGrounded && _wallJumpControlRemaining > 0f && WallJumpControlLock > 0f)
        {
            // Hold the launch, then ramp acceleration back over the same interval.
            airControl = Mathf.Clamp(1f - _wallJumpControlRemaining / WallJumpControlLock, 0f, 1f);
            _wallJumpControlRemaining = Mathf.Max(0f, _wallJumpControlRemaining - step);
        }
        PlayerMovement.MovementState previousState = GameplayState;
        Vector3 velocity = _movement.Step(
            Velocity, wishDirection, wasGrounded, Input.IsActionPressed("crouch"),
            jumpPressed || _jumpBufferRemaining > 0f, step, MovementSettings, airControl, dashDirection
        );
        bool isDashing = GameplayState == PlayerMovement.MovementState.AirDash;
        if (isDashing)
            _wallJumpControlRemaining = 0f;
        bool jumpAccepted = _movement.JumpAccepted;
        bool somersaultLaunched = jumpAccepted && GameplayState == PlayerMovement.MovementState.SideSomersault;
        if (jumpAccepted)
        {
            ConsumeJump();
        }
        // Special jumps keep their authored arcs even when Space is tapped.
        if (Input.IsActionJustReleased("jump") && velocity.Y > 0f
            && !wasGrounded && !_jumpCutConsumed
            && GameplayState is not (PlayerMovement.MovementState.LongJump or PlayerMovement.MovementState.SideSomersault))
        {
            velocity.Y *= JumpCutMultiplier;
            _jumpCutConsumed = true;
        }
        // Preserve PlayerMovement's special gravity behavior.
        velocity.Y = Mathf.Max(velocity.Y, -Mathf.Max(0.1f, MaximumFallSpeed));
        if (!isDashing && IsWallSliding && _wallSlideFace is WallContact slide)
        {
            if (wishDirection.Dot(slide.Direction) > 0.1f)
                _wallSlideRemaining = 0f;
            else
            {
                velocity.Y = Mathf.Max(velocity.Y, -WallSlideFallSpeed);
                // Keep contact during the brief brace, even if the player releases the stick.
                float normalSpeed = velocity.Dot(slide.Direction);
                velocity -= slide.Direction * Mathf.Max(normalSpeed + 0.5f, 0f);
            }
        }
        if (wasGrounded && !jumpAccepted)
            _jumpCutConsumed = false;
        // 6. Rotate character toward movement direction.
        Vector3 horizontalDirection = new Vector3(
            velocity.X,
            0,
            velocity.Z
        );
        Vector3 facingDirection = PlayerMovement.FacingDirection(wishDirection,
            horizontalDirection, wasGrounded, jumpAccepted, wasSliding, GameplayState);
        if (airControl < 1f)
            facingDirection = horizontalDirection;
        if (_movement.FacingTurnaround)
            facingDirection = wishDirection;
        if (isDashing || !IsWallSliding)
            FaceDirection(facingDirection, Mathf.Clamp(TurnSpeed * step * (isDashing ? 2f : 1f), 0f, 1f));
        Velocity = velocity;
        if (!wasGrounded || jumpAccepted || wishDirection == Vector3.Zero
            || GameplayState != PlayerMovement.MovementState.Normal || !TrySmallStep(step))
            MoveAndCheckWall();
        if (DebugTurnaroundMovement && (previousState != GameplayState
            || GameplayState == PlayerMovement.MovementState.TurnaroundSkid
            || (wasGrounded && _movement.SkidDirectionDot < SkidReversalDot)))
        {
            float speed = new Vector2(Velocity.X, Velocity.Z).Length();
            string launch = somersaultLaunched ? $" somersault launch={velocity}" : "";
            GD.Print($"Movement {previousState} -> {GameplayState}, speed={speed:F2}, "
                + $"direction dot={_movement.SkidDirectionDot:F2}, skid eligible={_movement.SkidEligible}, "
                + $"skid time={_movement.SkidElapsed:F3}s{launch}");
        }
        if (!wasGrounded && !jumpAccepted && !jumpPressed && TryCatchLedge(step, velocity))
            return;
        UpdateWallSlide();
        UpdateAnimation(step, jumpAccepted, wasGrounded);
        DrawTongue();
    }

    private Vector2 ReadMovementInput()
    {
        if (MovementTuningMenu.IsTyping)
            return Vector2.Zero;
        Vector2 input = Input.GetVector("move_left", "move_right", "move_forward", "move_backward");
        // A quick keyboard reversal can arrive before the original key is released.
        if (Input.IsActionPressed("move_left") && Input.IsActionPressed("move_right"))
            input.X = _lastHorizontalKeyDirection;
        if (Input.IsActionPressed("move_forward") && Input.IsActionPressed("move_backward"))
            input.Y = _lastVerticalKeyDirection;
        return input.LimitLength();
    }

    private void PullWithTongue(float delta, Vector3 velocity, bool wasGrounded)
    {
        ResetTurnaroundVisual();
        _jumpBufferRemaining = 0f;
        _jumpCutConsumed = true;
        FaceDirection(_tongue.Tip - GlobalPosition, Mathf.Clamp(TurnSpeed * delta, 0f, 1f));

        Vector3 start = GlobalPosition;
        Velocity = velocity;
        MoveAndCheckWall();
        _movement.ResetAirborneMovement();
        if (!wasGrounded && TryCatchLedge(delta, velocity, pulledByTongue: true))
            return;
        if (_tongue.FinishPullStep(delta, velocity * delta, GlobalPosition - start))
            Velocity = Vector3.Zero;

        UpdateWallSlide();
        UpdateAnimation(delta, false, wasGrounded, pulledByTongue: true);
        DrawTongue();
    }

    private void ConsumeJump()
    {
        _jumpBufferRemaining = 0f;
        _wallJumpBufferRemaining = 0f;
        _jumpCutConsumed = false;
    }

    private bool CanJumpFrom(WallContact wall) => _lastJumpWall is not WallContact previous
        || !wall.Matches(previous) || (_separatedFromJumpWall && _wallRecontactRemaining <= 0f);

    private void JumpFromWall(WallContact wall, float delta)
    {
        ResetTurnaroundVisual();
        _tongueRequested = false;
        _tongue.ReleaseAttachment();
        _movement.ResetAirborneMovement();
        ClearWallSlide();
        ConsumeJump();
        _jumpCutConsumed = true; // A tapped wall kick keeps its full launch arc.
        _lastJumpWall = wall;
        _separatedFromJumpWall = false;
        _wallRecontactRemaining = WallRecontactCooldown;
        _wallJumpControlRemaining = WallJumpControlLock * 2f;

        Velocity = wall.Direction * WallJumpHorizontalVelocity + Vector3.Up * WallJumpVerticalVelocity;
        FaceDirection(wall.Direction, Mathf.Clamp(TurnSpeed * delta, 0f, 1f));
        MoveAndCheckWall();
        UpdateAnimation(delta, jumpAccepted: true, wasGrounded: false);
        DrawTongue();
    }

    private void MoveAndCheckWall()
    {
        Vector3 approach = new Vector3(Velocity.X, 0f, Velocity.Z).Normalized();
        MoveAndSlide();
        _movement.UpdateFloorContact(IsOnFloor());
        _wallContact = null;
        if (IsOnFloor())
        {
            _lastJumpWall = null;
            _wallJumpControlRemaining = 0f;
            return;
        }

        bool touchingJumpWall = false;
        float bestOpposition = float.NegativeInfinity;
        if (IsOnWall())
        {
            for (int slide = 0; slide < GetSlideCollisionCount(); slide++)
            {
                KinematicCollision3D collision = GetSlideCollision(slide);
                for (int index = 0; index < collision.GetCollisionCount(); index++)
                {
                    Vector3 normal = collision.GetNormal(index);
                    if (Mathf.Abs(normal.Y) > MaximumWallNormalY)
                        continue;

                    Vector3 direction = new Vector3(normal.X, 0f, normal.Z).Normalized();
                    WallContact wall = new(collision.GetColliderRid(index), direction);
                    touchingJumpWall |= _lastJumpWall is WallContact previous && wall.Matches(previous);
                    float opposition = -direction.Dot(approach);
                    // At a corner use the wall most directly opposing travel, at a fixed launch speed.
                    if (opposition > bestOpposition)
                    {
                        bestOpposition = opposition;
                        _wallContact = wall;
                    }
                }
            }
        }

        _separatedFromJumpWall |= !touchingJumpWall;
        if (IsOnWall())
            _movement.CancelAirDash();
    }

    private void UpdateWallSlide()
    {
        if (IsOnFloor())
        {
            ClearWallSlide();
            return;
        }

        if (_wallContact is WallContact contact)
        {
            if (_wallSlideFace is WallContact previous && contact.Matches(previous))
                return;
            _wallSlideFace = contact;
            _wallSlideRemaining = CanJumpFrom(contact) ? WallSlideDuration : 0f;
            _wallSlideOutward = contact.Direction;
            return;
        }

        _wallSlideRemaining = 0f;
        // Holding against an expired wall, or skipping a collision for a single tick,
        // should never reopen the window. Require separation from the face.
        if (_wallSlideFace is WallContact face
            && (!TestMove(GlobalTransform, -face.Direction * 0.1f, _wallSlideProbe, safeMargin: SafeMargin)
                || _wallSlideProbe.GetColliderRid() != face.Collider))
            _wallSlideFace = null;
    }

    private void ClearWallSlide()
    {
        _wallSlideFace = null;
        _wallSlideRemaining = 0f;
    }

    private void FaceDirection(Vector3 direction, float weight)
    {
        direction.Y = 0f;
        if (direction.LengthSquared() > 0.01f)
        {
            float yaw = Mathf.Atan2(direction.X, direction.Z);
            _visualYaw = Mathf.LerpAngle(_visualYaw, yaw, weight);
            _mesh.Rotation = new Vector3(0f, _visualYaw, 0f);
        }
    }

    public void ResetTongueGrapple()
    {
        if (_ledge.HasValue)
            LeaveLedge();
        _releasedLedge = null;
        _ledgeRegrabRemaining = 0f;
        _tongueRequested = false;
        _tongue.Reset();
        _tonguePose.Reset();
        _face.Reset();
        if (GameplayState is PlayerMovement.MovementState.TurnaroundSkid or PlayerMovement.MovementState.SideSomersault)
            _movement.ResetAirborneMovement();
        _movement.RechargeAirDash();
        ResetTurnaroundVisual();
        ConsumeJump();
        _lastJumpWall = _wallContact = null;
        ClearWallSlide();
        _wallJumpControlRemaining = _wallRecontactRemaining = 0f;
    }
    public static bool HasJustLanded(bool wasGrounded, bool isGrounded)
    {
        return !wasGrounded && isGrounded;
    }
// A contact edge starts Landing once; continued contact lets it finish.
    public static PlayerAnimationState SelectAnimationState(
        PlayerAnimationState current, bool jumpAccepted, bool isGrounded,
        bool jumpStartComplete = false, float verticalVelocity = 0.0f,
        bool justLanded = false, bool landingComplete = false,
        bool crouchRequested = false, bool crouchTransitionComplete = false)
    {
        if (isGrounded)
        {
            if (justLanded || (current == PlayerAnimationState.Landing && !landingComplete))
                return PlayerAnimationState.Landing;
            if (crouchRequested)
            {
                if (current == PlayerAnimationState.CrouchIdle
                    || (current == PlayerAnimationState.CrouchEnter && crouchTransitionComplete))
                    return PlayerAnimationState.CrouchIdle;
                return PlayerAnimationState.CrouchEnter;
            }
            if (current == PlayerAnimationState.CrouchEnter || current == PlayerAnimationState.CrouchIdle
                || (current == PlayerAnimationState.CrouchExit && !crouchTransitionComplete))
                return PlayerAnimationState.CrouchExit;
            return PlayerAnimationState.Locomotion;
        }
        if (jumpAccepted)
            return PlayerAnimationState.JumpStart;
        if (current == PlayerAnimationState.Landing
            || current == PlayerAnimationState.CrouchEnter || current == PlayerAnimationState.CrouchIdle
            || current == PlayerAnimationState.CrouchExit || current == PlayerAnimationState.TurnaroundSkid
            || current == PlayerAnimationState.SideSomersault || current == PlayerAnimationState.AirDash
            || current == PlayerAnimationState.Flourish)
            return PlayerAnimationState.Falling;
        if (verticalVelocity < FallingVelocityThreshold)
            return PlayerAnimationState.Falling;
        if (current == PlayerAnimationState.JumpStart
            && jumpStartComplete && verticalVelocity > 0.0f)
            return PlayerAnimationState.JumpRise;
        return current;
    }
    private void UpdateAnimation(float delta, bool jumpAccepted, bool wasGrounded, bool pulledByTongue = false)
    {
        _mesh.Position = _visualRestPosition;
        _mesh.Rotation = new Vector3(0f, _visualYaw, 0f);
        _cameraArm.SetLedgeFocus(Vector3.Zero, 0f);
        _animationTree.Set("parameters/LedgePose/blend_amount", 0f);
        float slidePoseTarget = Mathf.Clamp(_wallSlideRemaining * 20f, 0f, 1f);
        // The slide lasts a moment, so its clip has to start on contact.
        if (_wallSlidePoseWeight == 0f && slidePoseTarget > 0f)
            _animationTree.Set("parameters/WallSlideStart/seek_request", 0.0);
        _wallSlidePoseWeight = Mathf.MoveToward(_wallSlidePoseWeight, slidePoseTarget, delta * 20f);
        _animationTree.Set("parameters/WallSlidePose/blend_amount", _wallSlidePoseWeight);
        if (IsWallSliding)
            FaceDirection(-_wallSlideOutward, Mathf.Min(TurnSpeed * 2f * delta, 1f));
        _mesh.GlobalPosition -= _wallSlideOutward * (0.08f * _wallSlidePoseWeight);
        bool isGrounded = IsOnFloor();
        bool jumpStartComplete = _animationState == PlayerAnimationState.JumpStart
            && _animationPlayback.GetCurrentNode() == "JumpStart"
            && _animationPlayback.GetCurrentPlayPosition() >= _jumpStartDuration - 0.0001;
        bool landingComplete = _animationState == PlayerAnimationState.Landing
            && _animationPlayback.GetCurrentNode() == "Landing"
            && _animationPlayback.GetCurrentPlayPosition() >= _landingDuration;
        bool crouchTransitionComplete = _animationPlayback.GetCurrentPlayPosition() >= _crouchTransitionDuration - 0.0001;
        PlayerAnimationState nextState = SelectAnimationState(
            _animationState, jumpAccepted, isGrounded, jumpStartComplete, Velocity.Y,
            HasJustLanded(wasGrounded, isGrounded), landingComplete,
            GameplayState is PlayerMovement.MovementState.Crouching
                or PlayerMovement.MovementState.Sliding, crouchTransitionComplete
        );
        if (pulledByTongue && !isGrounded)
            nextState = PlayerAnimationState.Falling;
        if (isGrounded && GameplayState == PlayerMovement.MovementState.TurnaroundSkid)
            nextState = PlayerAnimationState.TurnaroundSkid;
        if (!isGrounded && GameplayState == PlayerMovement.MovementState.AirDash)
            nextState = PlayerAnimationState.AirDash;
        if (!isGrounded && !IsWallSliding && GameplayState == PlayerMovement.MovementState.SideSomersault)
        {
            if (jumpAccepted || (_animationState == PlayerAnimationState.SideSomersault
                && _animationPlayback.GetCurrentPlayPosition() < _somersaultDuration - 0.0001))
                nextState = PlayerAnimationState.SideSomersault;
            else if (_animationState == PlayerAnimationState.SideSomersault && Velocity.Y > 0f)
                nextState = PlayerAnimationState.JumpRise;
        }
        bool resting = isGrounded && nextState == PlayerAnimationState.Locomotion
            && new Vector2(Velocity.X, Velocity.Z).Length() <= AnimationStationarySpeed
            && _tongue.CanFire && ReadMovementInput() == Vector2.Zero;
        _resting = resting;
        // Once he dozes off he stops dancing until he is moved.
        if (_idleFlourish.Advance(resting, delta, _face.Asleep ? 0f : FlourishDelay, _flourishDuration))
            nextState = PlayerAnimationState.Flourish;
        float longJumpBlend = GameplayState == PlayerMovement.MovementState.LongJump ? 1.0f : 0.0f;
        if (jumpAccepted)
        {
            _animationTree.Set("parameters/Movement/JumpStart/blend_position", longJumpBlend);
            _animationTree.Set("parameters/Movement/JumpRise/blend_position", longJumpBlend);
        }
        if (nextState == PlayerAnimationState.Falling && _animationState != PlayerAnimationState.Falling)
            _animationTree.Set("parameters/Movement/Falling/blend_position", longJumpBlend);
        if (nextState != _animationState || (jumpAccepted && !isGrounded))
        {
            bool reversingCrouch = (_animationState == PlayerAnimationState.CrouchEnter
                && nextState == PlayerAnimationState.CrouchExit)
                || (_animationState == PlayerAnimationState.CrouchExit
                && nextState == PlayerAnimationState.CrouchEnter);
            if (reversingCrouch)
            {
                double mirroredTime = System.Math.Clamp(
                    _crouchTransitionDuration - _animationPlayback.GetCurrentPlayPosition(),
                    0.0, _crouchTransitionDuration);
                _animationPlayback.Start(nextState.ToString(), true);
                _animationTree.Advance(0.0);
                _animationTree.Advance(mirroredTime);
            }
            else if (nextState == PlayerAnimationState.JumpStart)
                _animationPlayback.Start("JumpStart", true);
            else if (nextState == PlayerAnimationState.SideSomersault)
                _animationPlayback.Start("Side_Somersault", true);
            else if (nextState == PlayerAnimationState.AirDash)
                _animationPlayback.Start("AirDash", true);
            else if (nextState == PlayerAnimationState.JumpRise)
                _animationPlayback.Travel("JumpRise");
            else
            {
// Do not queue contact or loss of contact behind an active crossfade.
                string stateName = nextState == PlayerAnimationState.TurnaroundSkid
                    ? "Turnaround_Skid" : nextState.ToString();
                if (_animationPlayback.GetFadingFromNode() != new StringName())
                    _animationPlayback.Start(stateName, true);
                else
                    _animationPlayback.Travel(stateName);
            }
            _animationState = nextState;
        }
        if (isGrounded)
            UpdateLocomotionBlend(delta);
// Preserve the existing locomotion hold near the jump apex.
        bool holdLocomotion = !isGrounded && _animationState != PlayerAnimationState.Falling
            && _animationState != PlayerAnimationState.SideSomersault
            && _animationState != PlayerAnimationState.AirDash
            && (_animationState == PlayerAnimationState.Locomotion || Velocity.Y <= 0.0f);
        _animationTree.Set("parameters/MovementClock/scale", holdLocomotion ? 0.0f : 1.0f);
// Non-looping clips clamp at their final pose without restarting.
// Near the apex, hold until descent crosses the Falling threshold.
// No root motion is extracted or applied to the CharacterBody3D.
        AdvancePose(delta, _wallSlidePoseWeight);
        UpdateTurnaroundVisual(delta);
    }

    // The tongue poses sit on top of the finished movement pose, which alone decides where shots start.
    private void AdvancePose(float delta, float gripWeight)
    {
        // Down on all fours for the slide, over the crouch that times it. A launch cuts straight to its own pose:
        // mixing the two swings a foot up beside his head.
        bool sliding = GameplayState == PlayerMovement.MovementState.Sliding && IsOnFloor();
        // Settle onto the held crouch as speed falls, before the slide state ends.
        float speed = new Vector2(Velocity.X, Velocity.Z).Length();
        float fullSlideSpeed = Mathf.Max(SlideMinimumEntrySpeed, SlideMinimumExitSpeed + 0.001f);
        float slideTarget = sliding ? Mathf.SmoothStep(SlideMinimumExitSpeed, fullSlideSpeed, speed) : 0f;
        _slidePoseWeight = IsOnFloor() ? Mathf.MoveToward(_slidePoseWeight, slideTarget, delta * 10f) : 0f;
        _animationTree.Set("parameters/SlidePose/blend_amount", _slidePoseWeight);
        _tonguePose.Clear();
        _animationTree.Advance(delta);
        _tongue.CaptureShotOrigin();
        // Raised arms drag the sweater out into a box. This shape hangs slimmer and longer.
        _sweaterHangWeight = Mathf.MoveToward(_sweaterHangWeight, _ledgePoseWeight, delta * 12f);
        if (_sweaterHang >= 0)
            _sweater.SetBlendShapeValue(_sweaterHang, _sweaterHangWeight);
        if (_sweaterSlide >= 0)
            _sweater.SetBlendShapeValue(_sweaterSlide, _slidePoseWeight);
        _tonguePose.Apply(_tongue, _tongue.IsAttached && !IsOnFloor(), gripWeight, delta);
        _face.Apply(new FaceChoice.Situation(_animationState, _tongue.IsExtending, _tongue.IsAttached, _tongue.CanFire,
            _ledge.HasValue, IsWallSliding, _resting && !_ledge.HasValue, _idleFlourish.IsPlaying,
            GameplayState == PlayerMovement.MovementState.LongJump), delta);
    }

    // Last of all, once the body is in place: line the mouth up with the tongue, then draw it.
    private void DrawTongue()
    {
        _tonguePose.AimHead(_tongue, _visualYaw, (float)GetPhysicsProcessDeltaTime());
        _tongue.UpdateVisual();
    }

    private void UpdateTurnaroundVisual(float delta)
    {
        float leanTarget = _animationState == PlayerAnimationState.TurnaroundSkid ? 1f : 0f;
        _skidLean = Mathf.MoveToward(_skidLean, leanTarget, delta * 14f);
        Basis yaw = new(Vector3.Up, _visualYaw);
        if (_animationState == PlayerAnimationState.SideSomersault)
        {
            float progress = Mathf.Clamp((float)(_animationPlayback.GetCurrentPlayPosition() / _somersaultDuration), 0f, 1f);
            float angle = Mathf.Tau * Mathf.SmoothStep(0f, 1f, progress);
            Basis flip = new(new Vector3(0.82f, 0f, -0.57f).Normalized(), angle);
            // Rotate around the torso so the frog does not orbit its feet midair.
            Vector3 torso = Vector3.Up * 0.64f;
            _mesh.Basis = yaw * flip;
            _mesh.Position += yaw * (torso - flip * torso);
        }
        else
        {
            _mesh.Basis = yaw * Basis.FromEuler(new Vector3(0.14f, 0f, -0.09f) * _skidLean);
        }
    }

    private void ResetTurnaroundVisual()
    {
        _skidLean = 0f;
        _mesh.Rotation = new Vector3(0f, _visualYaw, 0f);
        _mesh.Position = _visualRestPosition;
    }
    private void UpdateLocomotionBlend(float delta)
    {
        float horizontalSpeed = new Vector2(Velocity.X, Velocity.Z).Length();
        float targetBlend = horizontalSpeed <= AnimationStationarySpeed
            ? 0.0f
            : Mathf.Clamp(horizontalSpeed / Mathf.Max(MoveSpeed, 0.001f), 0.0f, 1.0f);
// Smooth the weight without restarting either animation's timeline.
        _locomotionBlend = Mathf.MoveToward(
            _locomotionBlend, targetBlend, AnimationBlendRate * delta
        );
        _animationTree.Set(LocomotionBlendParameter, _locomotionBlend);
        _animationTree.Set(RunningPaceParameter, Mathf.Lerp(0.65f, 1.15f, _locomotionBlend));
    }
    public static Vector3 CalculateMovement(
        Vector2 input,
        float speed)
    {
        Vector3 direction = new Vector3(
            input.X,
            0,
            input.Y
        ).Normalized();
        return direction * speed;
    }
    public static float CalculateGravity(
        float verticalVelocity,
        float gravity,
        float delta)
    {
        return verticalVelocity - gravity * delta;
    }
    public static Vector3 CalculateCameraRelativeMovement(
        Vector2 input,
        Vector3 cameraRight,
        Vector3 cameraForward,
        float speed)
    {
// Remove vertical camera movement.
        cameraRight.Y = 0;
        cameraForward.Y = 0;
        cameraRight = cameraRight.Normalized();
        cameraForward = cameraForward.Normalized();
// Calculate direction relative to camera.
        Vector3 direction =
            cameraRight * input.X
            - cameraForward * input.Y;
// Prevent faster diagonal movement.
        direction = direction.Normalized();
        return direction * speed;
    }
    public static float CalculateVelocityAxis(
        float current,
        float target,
        float rate,
        float delta)
    {
        return Mathf.MoveToward(
            current,
            target,
            rate * delta
        );
    }
}
