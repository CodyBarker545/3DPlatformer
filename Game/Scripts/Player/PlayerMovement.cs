using Godot;

/// <summary>Gameplay movement, independent of scene nodes and animation playback.</summary>
public sealed class PlayerMovement
{
    public enum MovementState { Normal, Crouching, Sliding, LongJump, LedgeCatch, LedgeHang, LedgeClimb }

    public readonly record struct Settings(
        float MoveSpeed, float Acceleration, float Deceleration, float JumpVelocity,
        float Gravity, float AirAcceleration, float SlideFriction, float SlideMinimumEntrySpeed,
        float SlideMinimumExitSpeed, float SlideSteeringDegrees,
        float LongJumpHorizontalSpeed, float LongJumpVerticalVelocity,
        float LongJumpSteeringDegrees, float LongJumpMaximumSteeringAngle,
        float LongJumpGravityScale,
        float CoyoteTime = 0.12f, float FallGravityMultiplier = 1.4f,
        float AirDeceleration = 10f);

    public MovementState State { get; private set; }
    public bool JumpAccepted { get; private set; }
    public float CoyoteRemaining => _coyoteRemaining;

    private float _coyoteRemaining;
    private Vector3 _longJumpDirection;

    public void SetLedgeState(MovementState state)
    {
        ResetAirborneMovement();
        State = state;
    }

    public void ResetAirborneMovement()
    {
        State = MovementState.Normal;
        JumpAccepted = false;
        _coyoteRemaining = 0f;
    }

    public Vector3 Step(Vector3 velocity, Vector3 wishDirection, bool grounded,
        bool crouchHeld, bool jumpPressed, float delta, Settings settings, float airControl = 1f)
    {
        JumpAccepted = false;
        delta = Mathf.Max(0f, delta);
        Vector3 horizontal = new(velocity.X, 0f, velocity.Z);
        bool enteredSlide = false;

        if (grounded)
        {
            _coyoteRemaining = Mathf.Max(0f, settings.CoyoteTime);
            if (State == MovementState.LongJump)
                State = MovementState.Normal;

            if (State == MovementState.Sliding)
            {
                if (!crouchHeld || horizontal.Length() <= settings.SlideMinimumExitSpeed)
                {
                    State = crouchHeld ? MovementState.Crouching : MovementState.Normal;
                    // Preserve the original no-braking-on-slide-release behavior.
                    if (!crouchHeld && !jumpPressed)
                        return velocity;
                }
            }
            else if (crouchHeld)
            {
                State = horizontal.Length() >= Mathf.Max(0.001f, settings.SlideMinimumEntrySpeed)
                    ? MovementState.Sliding : MovementState.Crouching;
                enteredSlide = State == MovementState.Sliding;
            }
            else
            {
                State = MovementState.Normal;
            }
        }
        else
        {
            _coyoteRemaining = Mathf.Max(0f, _coyoteRemaining - delta);
            float gravityScale = State == MovementState.LongJump
                ? settings.LongJumpGravityScale : 1f;
            float fallScale = velocity.Y < 0f ? settings.FallGravityMultiplier : 1f;
            velocity.Y -= settings.Gravity * Mathf.Max(0f, gravityScale)
                * Mathf.Max(0f, fallScale) * delta;
            if (State is MovementState.Sliding or MovementState.Crouching)
                State = MovementState.Normal;
        }

        // A slide supplies its momentum. A stationary crouch needs a direction.
        bool directedCrouch = State == MovementState.Crouching && wishDirection.LengthSquared() > 0.0001f;
        if (grounded && jumpPressed && (State == MovementState.Sliding || directedCrouch))
        {
            Vector3 launchDirection = State == MovementState.Sliding ? horizontal : wishDirection;
            _longJumpDirection = launchDirection.Normalized();
            State = MovementState.LongJump;
            horizontal = _longJumpDirection * settings.LongJumpHorizontalSpeed;
            velocity = horizontal;
            velocity.Y = settings.LongJumpVerticalVelocity;
            JumpAccepted = true;
            _coyoteRemaining = 0f;
            return velocity;
        }

        if (jumpPressed && (grounded || _coyoteRemaining > 0f))
        {
            velocity.Y = settings.JumpVelocity;
            State = MovementState.Normal;
            JumpAccepted = true;
            _coyoteRemaining = 0f;
        }

        if (State == MovementState.LongJump)
        {
            Vector3 target = ClampDirection(wishDirection, _longJumpDirection,
                settings.LongJumpMaximumSteeringAngle);
            horizontal = Steer(horizontal, target, settings.LongJumpSteeringDegrees * delta);
        }
        else if (State == MovementState.Sliding)
        {
            if (!enteredSlide)
            {
                horizontal = Steer(horizontal, wishDirection, settings.SlideSteeringDegrees * delta);
                horizontal = horizontal.MoveToward(Vector3.Zero,
                    Mathf.Max(0f, settings.SlideFriction) * delta);
                if (horizontal.Length() <= settings.SlideMinimumExitSpeed)
                    State = MovementState.Crouching;
            }
        }
        else
        {
            Vector3 target = State == MovementState.Crouching
                ? Vector3.Zero : wishDirection * settings.MoveSpeed;
            bool noInput = State == MovementState.Crouching
                || wishDirection.LengthSquared() <= 0.0001f;
            float rate = grounded
                ? (noInput ? settings.Deceleration : settings.Acceleration)
                : (noInput ? settings.AirDeceleration : settings.AirAcceleration) * airControl;

            // Preserve the original per-axis horizontal acceleration behavior.
            horizontal.X = Mathf.MoveToward(horizontal.X, target.X, Mathf.Max(0f, rate) * delta);
            horizontal.Z = Mathf.MoveToward(horizontal.Z, target.Z, Mathf.Max(0f, rate) * delta);
        }

        velocity.X = horizontal.X;
        velocity.Z = horizontal.Z;
        return velocity;
    }

    /// <summary>Normal airborne movement faces input. Long jumps face their constrained travel.</summary>
    public static Vector3 FacingDirection(Vector3 input, Vector3 velocity, bool grounded,
        bool jumpAccepted, bool wasSliding, MovementState state)
    {
        Vector3 direction = Vector3.Zero;
        if (state == MovementState.Normal && !wasSliding)
            direction = grounded && !jumpAccepted ? velocity : input;
        else if (state == MovementState.LongJump && (jumpAccepted || (!grounded && input.LengthSquared() > .0001f)))
            direction = velocity;
        direction.Y = 0;
        return direction;
    }

    private static Vector3 ClampDirection(Vector3 desired, Vector3 launch, float maximumDegrees)
    {
        if (desired.LengthSquared() < 0.0001f)
            return Vector3.Zero;
        float launchAngle = Mathf.Atan2(launch.X, launch.Z);
        float offset = Mathf.AngleDifference(launchAngle, Mathf.Atan2(desired.X, desired.Z));
        float limit = Mathf.DegToRad(Mathf.Clamp(maximumDegrees, 0, 89));
        float angle = launchAngle + Mathf.Clamp(offset, -limit, limit);
        return new Vector3(Mathf.Sin(angle), 0, Mathf.Cos(angle));
    }

    private static Vector3 Steer(Vector3 velocity, Vector3 desired, float maximumDegrees)
    {
        float speed = velocity.Length();
        if (speed < 0.0001f || desired.LengthSquared() < 0.0001f || maximumDegrees <= 0)
            return velocity;
        float angle = Mathf.Atan2(velocity.X, velocity.Z);
        float difference = Mathf.AngleDifference(angle, Mathf.Atan2(desired.X, desired.Z));
        float limit = Mathf.DegToRad(maximumDegrees);
        angle += Mathf.Clamp(difference, -limit, limit);
        return new Vector3(Mathf.Sin(angle), 0, Mathf.Cos(angle)) * speed;
    }
}
