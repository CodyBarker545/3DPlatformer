using Godot;
public partial class PlayerController : CharacterBody3D
{
    [Export] public float MoveSpeed = 10f;
    [Export] public float Acceleration = 55.0f;
    [Export] public float Deceleration = 65.0f;
    [Export] public float JumpVelocity = 10.0f;
    [Export] public float Gravity = 24.0f;
    [Export] public float TurnSpeed = 16.0f;
    [Export] public float AirAcceleration = 55.0f;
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
    [Export(PropertyHint.Range, "0,0.3,0.01")] public float JumpBufferTime = 0.12f;
    [Export(PropertyHint.Range, "0.1,1,0.05")] public float JumpCutMultiplier = 0.5f;
    [Export] public float MaximumFallSpeed = 35f;
    [ExportGroup("Wall Jump")]
    [Export(PropertyHint.Range, "0.1,30,0.1")] public float WallJumpVerticalVelocity = 9f;
    [Export(PropertyHint.Range, "0.1,30,0.1")] public float WallJumpHorizontalVelocity = 6f;
    [Export(PropertyHint.Range, "0,0.5,0.01")] public float WallJumpControlLock = 0.15f;
    [Export(PropertyHint.Range, "0,0.5,0.01")] public float WallRecontactCooldown = 0.12f;
    [Export(PropertyHint.Range, "0,0.7,0.01")] public float MaximumWallNormalY = 0.3f;
    [Export(PropertyHint.Range, "0,0.3,0.01")] public float WallJumpBufferTime = 0.12f;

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
    private bool _separatedFromJumpWall;
    private bool _jumpCutConsumed;
    private readonly PlayerMovement _movement = new();
    public PlayerMovement.MovementState GameplayState => _movement.State;
    public PlayerMovement.Settings MovementSettings => new(
        MoveSpeed, Acceleration, Deceleration, JumpVelocity, Gravity,
        AirAcceleration,
        SlideFriction, SlideMinimumEntrySpeed, SlideMinimumExitSpeed,
        SlideSteeringDegrees, LongJumpHorizontalSpeed, LongJumpVerticalVelocity,
        LongJumpSteeringDegrees, LongJumpMaximumSteeringAngle, LongJumpGravityScale);
    private Node3D _mesh;
    private Camera3D _camera;
    private TongueGrapple _tongue;
    private CanvasLayer _aimHud;
    private bool _tongueRequested;
    private AnimationTree _animationTree;
    private AnimationNodeStateMachinePlayback _animationPlayback;
    private PlayerAnimationState _animationState = PlayerAnimationState.Locomotion;
    private double _jumpStartDuration;
    private double _landingDuration;
    private double _crouchTransitionDuration;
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
        CrouchExit
    }
    public override void _Ready()
    {
        _camera = GetNode<Camera3D>(
            "CameraPivot/SpringArm3D/Camera3D"
        );
        _mesh = GetNode<Node3D>("VisualRoot");
        _tongue = GetNode<TongueGrapple>("TongueGrapple");
        ReadyLedgeMovement();
        _aimHud = GetNode<CanvasLayer>("TongueAimHUD");
        _animationTree = GetNode<AnimationTree>("AnimationTree");
        AnimationPlayer animationPlayer = _animationTree.GetNode<AnimationPlayer>(_animationTree.AnimPlayer);
        _jumpStartDuration = animationPlayer.GetAnimation("Jump_Start").Length;
        _landingDuration = animationPlayer.GetAnimation("Landing").Length;
        _crouchTransitionDuration = ((AnimationNodeAnimation)
            ((AnimationNodeStateMachine)((AnimationNodeBlendTree)_animationTree.TreeRoot)
                .GetNode("Movement")).GetNode("CrouchEnter")).TimelineLength;
        _animationPlayback = _animationTree.Get("parameters/Movement/playback")
            .As<AnimationNodeStateMachinePlayback>();
        _animationPlayback.Start("Locomotion");
        _animationTree.Set(LocomotionBlendParameter, 0.0f);
        _animationTree.Advance(0.0);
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
        bool jumpPressed = Input.IsActionJustPressed("jump");
        _jumpBufferRemaining = jumpPressed ? JumpBufferTime : Mathf.Max(0f, _jumpBufferRemaining - step);
        _wallJumpBufferRemaining = jumpPressed ? WallJumpBufferTime : Mathf.Max(0f, _wallJumpBufferRemaining - step);
        _wallRecontactRemaining = Mathf.Max(0f, _wallRecontactRemaining - step);
        UpdateLedgeRegrab(step);

        if (_ledge.HasValue && GlobalPosition.DistanceSquaredTo(_lastLedgePosition) > 0.001f)
            LeaveLedge();

        if (IsHoldingLedge && jumpPressed && _ledge is Ledge ledge && LedgeStillExists(ledge))
        {
            LeaveLedge(applyDropCooldown: false);
            JumpFromWall(ledge.Wall, step);
            return;
        }

        if (!wasGrounded && (jumpPressed || _wallJumpBufferRemaining > 0f)
            && _wallContact is WallContact wall && CanJumpFrom(wall))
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
            _tongue.Fire(aimPoint, -_camera.GlobalBasis.Z);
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

        Vector2 input = Input.GetVector(
            "move_left", "move_right", "move_forward", "move_backward"
        );
        Vector3 wishDirection = CalculateCameraRelativeMovement(
            input, _camera.GlobalBasis.X, -_camera.GlobalBasis.Z, 1.0f
        );
        bool wasSliding = GameplayState == PlayerMovement.MovementState.Sliding;
        float airControl = 1f;
        if (!wasGrounded && _wallJumpControlRemaining > 0f && WallJumpControlLock > 0f)
        {
            // Hold the launch, then ramp acceleration back over the same interval.
            airControl = Mathf.Clamp(1f - _wallJumpControlRemaining / WallJumpControlLock, 0f, 1f);
            _wallJumpControlRemaining = Mathf.Max(0f, _wallJumpControlRemaining - step);
        }
        Vector3 velocity = _movement.Step(
            Velocity, wishDirection, wasGrounded, Input.IsActionPressed("crouch"),
            jumpPressed || _jumpBufferRemaining > 0f, step, MovementSettings, airControl
        );
        bool jumpAccepted = _movement.JumpAccepted;
        if (jumpAccepted)
        {
            ConsumeJump();
        }
        // Long jumps use a consistent low arc, even when Space is tapped.
        if (Input.IsActionJustReleased("jump") && velocity.Y > 0f
            && !wasGrounded && !_jumpCutConsumed
            && GameplayState != PlayerMovement.MovementState.LongJump)
        {
            velocity.Y *= JumpCutMultiplier;
            _jumpCutConsumed = true;
        }
        // Preserve PlayerMovement's special gravity behavior.
        velocity.Y = Mathf.Max(velocity.Y, -Mathf.Max(0.1f, MaximumFallSpeed));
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
        FaceDirection(facingDirection, Mathf.Clamp(TurnSpeed * step, 0f, 1f));
        Velocity = velocity;
        if (!wasGrounded || jumpAccepted || wishDirection == Vector3.Zero
            || GameplayState != PlayerMovement.MovementState.Normal || !TrySmallStep(step))
            MoveAndCheckWall();
        if (!wasGrounded && !jumpAccepted && !jumpPressed && TryCatchLedge(step, velocity))
            return;
        UpdateAnimation(step, jumpAccepted, wasGrounded);
        _tongue.UpdateVisual();
    }

    private void PullWithTongue(float delta, Vector3 velocity, bool wasGrounded)
    {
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

        UpdateAnimation(delta, false, wasGrounded, pulledByTongue: true);
        _tongue.UpdateVisual();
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
        _tongueRequested = false;
        _tongue.ReleaseAttachment();
        _movement.ResetAirborneMovement();
        ConsumeJump();
        _lastJumpWall = wall;
        _separatedFromJumpWall = false;
        _wallRecontactRemaining = WallRecontactCooldown;
        _wallJumpControlRemaining = WallJumpControlLock * 2f;

        Velocity = wall.Direction * WallJumpHorizontalVelocity + Vector3.Up * WallJumpVerticalVelocity;
        FaceDirection(wall.Direction, Mathf.Clamp(TurnSpeed * delta, 0f, 1f));
        MoveAndCheckWall();
        UpdateAnimation(delta, jumpAccepted: true, wasGrounded: false);
        _tongue.UpdateVisual();
    }

    private void MoveAndCheckWall()
    {
        Vector3 approach = new Vector3(Velocity.X, 0f, Velocity.Z).Normalized();
        MoveAndSlide();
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
                    if (opposition > bestOpposition && CanJumpFrom(wall))
                    {
                        bestOpposition = opposition;
                        _wallContact = wall;
                    }
                }
            }
        }

        _separatedFromJumpWall |= !touchingJumpWall;
    }

    private void FaceDirection(Vector3 direction, float weight)
    {
        direction.Y = 0f;
        if (direction.LengthSquared() > 0.01f)
        {
            float yaw = Mathf.Atan2(direction.X, direction.Z);
            _mesh.Rotation = new Vector3(0f, Mathf.LerpAngle(_mesh.Rotation.Y, yaw, weight), 0f);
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
        ConsumeJump();
        _lastJumpWall = _wallContact = null;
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
            || current == PlayerAnimationState.CrouchExit)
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
        _ledgePose.Restore();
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
            else if (nextState == PlayerAnimationState.JumpRise)
                _animationPlayback.Travel("JumpRise");
            else
            {
// Do not queue contact or loss of contact behind an active crossfade.
                string stateName = nextState.ToString();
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
            && (_animationState == PlayerAnimationState.Locomotion || Velocity.Y <= 0.0f);
        _animationTree.Set("parameters/MovementClock/scale", holdLocomotion ? 0.0f : 1.0f);
// Non-looping clips clamp at their final pose without restarting.
// Near the apex, hold until descent crosses the Falling threshold.
// No root motion is extracted or applied to the CharacterBody3D.
        _animationTree.Advance(delta);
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
