using Godot;

public partial class PlayerController : CharacterBody3D
{
	[Export] public float MoveSpeed = 8.5f;
	[Export] public float Acceleration = 55.0f;
	[Export] public float Deceleration = 65.0f;
	[Export] public float JumpVelocity = 10.0f;
	[Export] public float Gravity = 24.0f;
	[Export] public float TurnSpeed = 16.0f;
	[Export] public float AirAcceleration = 55.0f;
	[Export] public float AirJumpVelocity = 7.0f;
	[Export(PropertyHint.Range, "0,1,0.01")] public float AirJumpHorizontalFactor = 0.1f;
	[Export] public float SlideFriction = 12.0f;
	[Export] public float SlideMinimumEntrySpeed = 4.0f;
	[Export] public float SlideMinimumExitSpeed = 0.75f;
	[Export] public float SlideSteeringDegrees = 60.0f;
	[Export] public float LongJumpHorizontalSpeed = 11.0f;
	[Export] public float LongJumpVerticalVelocity = 7.0f;
	[Export] public float LongJumpSteeringDegrees = 60.0f;
	[Export] public float LongJumpMaximumSteeringAngle = 35.0f;
	[Export(PropertyHint.Range, "0.1,2,0.05")] public float LongJumpGravityScale = 0.8f;
	private readonly PlayerMovement _movement = new();
	public PlayerMovement.MovementState GameplayState => _movement.State;

	public PlayerMovement.Settings MovementSettings => new(
		MoveSpeed, Acceleration, Deceleration, JumpVelocity, Gravity,
		AirAcceleration, AirJumpVelocity, AirJumpHorizontalFactor,
		SlideFriction, SlideMinimumEntrySpeed, SlideMinimumExitSpeed,
		SlideSteeringDegrees, LongJumpHorizontalSpeed, LongJumpVerticalVelocity,
		LongJumpSteeringDegrees, LongJumpMaximumSteeringAngle, LongJumpGravityScale);
	private Node3D _mesh;

	private Camera3D _camera;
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
		_animationTree = GetNode<AnimationTree>("AnimationTree");
		AnimationPlayer animationPlayer = GetNode<AnimationPlayer>(
			"VisualRoot/DreamAnt/AnimationPlayer"
		);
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

	public override void _PhysicsProcess(double delta)
	{
		// IsOnFloor still contains the result of the previous MoveAndSlide.
		bool wasGrounded = IsOnFloor();
		Vector2 input = Input.GetVector(
			"move_left", "move_right", "move_forward", "move_backward"
		);
		Vector3 wishDirection = CalculateCameraRelativeMovement(
			input, _camera.GlobalBasis.X, -_camera.GlobalBasis.Z, 1.0f
		);
		bool wasSliding = GameplayState == PlayerMovement.MovementState.Sliding;
		Vector3 velocity = _movement.Step(
			Velocity, wishDirection, wasGrounded, Input.IsActionPressed("crouch"),
			Input.IsActionJustPressed("jump"), (float)delta, MovementSettings
		);
		bool jumpAccepted = _movement.JumpAccepted;
		// 6. Rotate character toward movement direction.
		Vector3 horizontalDirection = new Vector3(
			velocity.X,
			0,
			velocity.Z
		);

		Vector3 facingDirection = PlayerMovement.FacingDirection(wishDirection,
			horizontalDirection, wasGrounded, jumpAccepted, wasSliding, GameplayState);
		if (facingDirection.LengthSquared() > 0.01f)
		{
			float targetAngle = Mathf.Atan2(
				facingDirection.X,
				facingDirection.Z
			);

			float newAngle = Mathf.LerpAngle(
				_mesh.Rotation.Y,
				targetAngle,
				Mathf.Clamp(TurnSpeed * (float)delta, 0f, 1f)
			);

			_mesh.Rotation = new Vector3(
				0,
				newAngle,
				0
			);
		}

		Velocity = velocity;
		MoveAndSlide();
		UpdateAnimation((float)delta, jumpAccepted, wasGrounded);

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

	private void UpdateAnimation(float delta, bool jumpAccepted, bool wasGrounded)
	{
		bool isGrounded = IsOnFloor();
		bool jumpStartComplete = _animationState == PlayerAnimationState.JumpStart
			&& _animationPlayback.GetCurrentPlayPosition() >= _jumpStartDuration;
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
