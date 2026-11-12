using Godot;

/// <summary>Gameplay movement, independent of scene nodes and animation playback.</summary>
public sealed class PlayerMovement
{
    public enum MovementState { Normal, Crouching, Sliding, LongJump }

    public readonly record struct Settings(
        float MoveSpeed, float Acceleration, float Deceleration, float JumpVelocity,
        float Gravity, float AirAcceleration, float AirJumpVelocity,
        float AirJumpHorizontalFactor, float SlideFriction, float SlideMinimumEntrySpeed,
        float SlideMinimumExitSpeed, float SlideSteeringDegrees,
        float LongJumpHorizontalSpeed, float LongJumpVerticalVelocity,
        float LongJumpSteeringDegrees, float LongJumpMaximumSteeringAngle,
        float LongJumpGravityScale);

    public MovementState State { get; private set; }
    public bool AirJumpUsed { get; private set; }
    public bool JumpAccepted { get; private set; }
    private Vector3 _longJumpDirection;

    public Vector3 Step(Vector3 velocity, Vector3 wishDirection, bool grounded,
        bool crouchHeld, bool jumpPressed, float delta, Settings settings)
    {
        JumpAccepted = false;
        Vector3 horizontal = new(velocity.X, 0, velocity.Z);
        bool enteredSlide = false;
        if (grounded)
        {
            AirJumpUsed = false;
            if (State == MovementState.LongJump)
                State = MovementState.Normal;

            if (State == MovementState.Sliding)
            {
                if (!crouchHeld || horizontal.Length() <= settings.SlideMinimumExitSpeed)
                {
                    State = crouchHeld ? MovementState.Crouching : MovementState.Normal;
                    // Releasing slide preserves velocity; normal braking resumes next tick.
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
                State = MovementState.Normal;
        }
        else
        {
            velocity.Y -= settings.Gravity * delta * (State == MovementState.LongJump
                ? settings.LongJumpGravityScale : 1);
            if (State == MovementState.Sliding || State == MovementState.Crouching)
                State = MovementState.Normal;
        }

        if (grounded && jumpPressed && State == MovementState.Sliding)
        {
            _longJumpDirection = horizontal.Normalized();
            State = MovementState.LongJump;
            // Fixed launch speed, never added to the incoming slide speed.
            horizontal = _longJumpDirection * settings.LongJumpHorizontalSpeed;
            velocity = horizontal;
            velocity.Y = settings.LongJumpVerticalVelocity;
            JumpAccepted = true;
            return velocity;
        }

        bool airJumpAccepted = false;
        if (jumpPressed && (grounded || !AirJumpUsed))
        {
            JumpAccepted = true;
            airJumpAccepted = !grounded;
            velocity.Y = grounded ? settings.JumpVelocity : settings.AirJumpVelocity;
            AirJumpUsed = airJumpAccepted;
            State = MovementState.Normal;
        }

        if (State == MovementState.LongJump)
        {
            // Preserve collision-adjusted speed and constrain direction to a launch cone.
            Vector3 target = ClampDirection(wishDirection, _longJumpDirection,
                settings.LongJumpMaximumSteeringAngle);
            horizontal = Steer(horizontal, target, settings.LongJumpSteeringDegrees * delta);
        }
        else if (State == MovementState.Sliding)
        {
            if (!enteredSlide)
            {
                horizontal = Steer(horizontal, wishDirection, settings.SlideSteeringDegrees * delta);
                horizontal = horizontal.MoveToward(Vector3.Zero, settings.SlideFriction * delta);
                if (horizontal.Length() <= settings.SlideMinimumExitSpeed)
                    State = MovementState.Crouching;
            }
        }
        else
        {
            float speed = settings.MoveSpeed * (AirJumpUsed
                ? Mathf.Clamp(settings.AirJumpHorizontalFactor, 0, 1) : 1);
            Vector3 target = State == MovementState.Crouching ? Vector3.Zero : wishDirection * speed;
            float rate = !grounded ? settings.AirAcceleration
                : State == MovementState.Crouching || wishDirection == Vector3.Zero
                    ? settings.Deceleration : settings.Acceleration;
            // Preserve the existing normal movement's per-axis acceleration.
            horizontal.X = Mathf.MoveToward(horizontal.X, target.X, rate * delta);
            horizontal.Z = Mathf.MoveToward(horizontal.Z, target.Z, rate * delta);
            if (airJumpAccepted)
                horizontal *= Mathf.Clamp(settings.AirJumpHorizontalFactor, 0, 1);
        }

        velocity.X = horizontal.X;
        velocity.Z = horizontal.Z;
        return velocity;
    }

    /// <summary>Normal air jumps face input; long jumps face their constrained travel.</summary>
    public static Vector3 FacingDirection(Vector3 input, Vector3 velocity, bool grounded,
        bool jumpAccepted, bool wasSliding, MovementState state)
    {
        Vector3 direction = Vector3.Zero;
        if (state == MovementState.Normal && !wasSliding)
            direction = grounded && !jumpAccepted ? velocity : input;
        else if (state == MovementState.LongJump && !grounded && input.LengthSquared() > .0001f)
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
