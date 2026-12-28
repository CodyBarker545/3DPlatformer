using Godot;

/// <summary>Gameplay movement, independent of scene nodes and animation playback.</summary>
public sealed class PlayerMovement
{
    public enum MovementState
    {
        Normal, Crouching, Sliding, LongJump, LedgeCatch, LedgeHang, LedgeClimb,
        TurnaroundSkid, SideSomersault, AirDash
    }

    public readonly record struct Settings(
        float MoveSpeed, float Acceleration, float Deceleration, float JumpVelocity,
        float Gravity, float AirAcceleration, float SlideFriction, float SlideMinimumEntrySpeed,
        float SlideMinimumExitSpeed, float SlideSteeringDegrees,
        float LongJumpHorizontalSpeed, float LongJumpVerticalVelocity,
        float LongJumpSteeringDegrees, float LongJumpMaximumSteeringAngle,
        float LongJumpGravityScale,
        float CoyoteTime = 0.12f, float FallGravityMultiplier = 1.4f,
        float AirDeceleration = 10f,
        float SkidMinimumSpeed = 4.5f, float SkidReversalDot = -0.65f,
        float SkidDeceleration = 18f, float SkidMinimumDuration = 0.12f,
        float SkidMaximumDuration = 0.35f, float SomersaultVerticalVelocity = 13.5f,
        float SomersaultHorizontalSpeed = 5.5f, float SomersaultAirAcceleration = 8f,
        float AirDashSpeed = 17f, float AirDashDuration = 0.26f, float AirDashDownwardSpeed = 2.5f,
        float WallKickBraking = 55f, float WallReturnAcceleration = 8f, float LongJumpSlopeLift = 1f, float LongJumpSlopeLiftLimit = 8f,
        float FlightDrag = 3f)
    {
        public float SomersaultSpeedLimit => Mathf.Clamp(SomersaultHorizontalSpeed, 0f, Mathf.Max(0f, MoveSpeed));
    }

    public MovementState State { get; private set; }
    public bool JumpAccepted { get; private set; }
    public float CoyoteRemaining => _coyoteRemaining;
    public bool FacingTurnaround { get; private set; }
    public float SkidDirectionDot { get; private set; }
    public bool SkidEligible { get; private set; }
    public float SkidElapsed { get; private set; }

    private float _coyoteRemaining;
    private Vector3 _longJumpDirection;
    private Vector3 _skidTravelDirection;
    private bool _airDashUsed;
    private float _airDashRemaining;
    private Vector3 _kickedWall;

    /// <summary>True from a wall kick until landing, a ledge, a tongue pull or another wall.</summary>
    public bool IsLeavingWall => _kickedWall != Vector3.Zero;

    /// <summary>Call after a kick, with the wall's horizontal direction pointing out into the open.</summary>
    public void BeginWallKick(Vector3 outward) => _kickedWall = outward;
    public void EndWallKick() => _kickedWall = Vector3.Zero;

    private bool _flying;

    /// <summary>Call as he lets go of a hook. Until he lands, dashes or does another move, extra speed only fades slowly.</summary>
    public void BeginFlight() => _flying = true;
    public void EndFlight() => _flying = false;
    public bool IsFlying => _flying;

    /// <summary>Slippery ground moves him by itself. Until it lets go he counts as sliding.</summary>
    public void SetChute(bool on) => State = on ? MovementState.Sliding : MovementState.Normal;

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
        FacingTurnaround = SkidEligible = false;
        SkidElapsed = 0f;
        _airDashRemaining = 0f;
        EndWallKick();
        EndFlight();
    }

    public void UpdateFloorContact(bool grounded)
    {
        if (grounded)
        {
            RechargeAirDash();
            EndWallKick();
            EndFlight();
        }
        if ((State == MovementState.TurnaroundSkid && !grounded)
            || (State == MovementState.SideSomersault && grounded))
        {
            State = MovementState.Normal;
            FacingTurnaround = SkidEligible = false;
        }
    }

    public void CancelAirDash()
    {
        if (State == MovementState.AirDash)
            State = MovementState.Normal;
        _airDashRemaining = 0f;
    }

    public void RechargeAirDash()
    {
        CancelAirDash();
        _airDashUsed = false;
    }

    public Vector3 Step(Vector3 velocity, Vector3 wishDirection, bool grounded,
        bool crouchHeld, bool jumpPressed, float delta, Settings settings, float airControl = 1f,
        Vector3 dashDirection = default, Vector3 floorNormal = default)
    {
        JumpAccepted = false;
        delta = Mathf.Max(0f, delta);
        Vector3 horizontal = new(velocity.X, 0f, velocity.Z);
        bool enteredSlide = false;
        UpdateFloorContact(grounded);
        SkidEligible = false;
        SkidDirectionDot = horizontal.Normalized().Dot(wishDirection);

        if (grounded)
        {
            // Landing on a slope while still rising leaves upward speed behind. Godot neither clears it nor
            // snaps to the floor while it lasts, so braking uphill would lift him off every few ticks.
            velocity.Y = Mathf.Min(velocity.Y, 0f);
            _coyoteRemaining = Mathf.Max(0f, settings.CoyoteTime);
            if (State == MovementState.LongJump)
                State = MovementState.Normal;

            if (!crouchHeld && State is (MovementState.Normal or MovementState.TurnaroundSkid)
                && TryTurnaroundSkid(ref velocity, horizontal, wishDirection, jumpPressed, delta, settings))
                return velocity;

            if (crouchHeld)
                FacingTurnaround = false;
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
            FacingTurnaround = false;
            _coyoteRemaining = Mathf.Max(0f, _coyoteRemaining - delta);
            if (!_airDashUsed && dashDirection != Vector3.Zero && settings.AirDashDuration > 0f
                && settings.AirDashSpeed > 0f && !(jumpPressed && _coyoteRemaining > 0f))
            {
                _airDashUsed = true;
                EndFlight();
                _airDashRemaining = settings.AirDashDuration - delta;
                _coyoteRemaining = 0f;
                State = MovementState.AirDash;
                return dashDirection.Normalized() * settings.AirDashSpeed
                    + Vector3.Up * Mathf.Min(velocity.Y, -Mathf.Max(0f, settings.AirDashDownwardSpeed));
            }

            float gravityScale = State == MovementState.LongJump
                ? settings.LongJumpGravityScale : 1f;
            float fallScale = velocity.Y < 0f ? settings.FallGravityMultiplier : 1f;
            velocity.Y -= settings.Gravity * Mathf.Max(0f, gravityScale)
                * Mathf.Max(0f, fallScale) * delta;
            if (State == MovementState.AirDash)
            {
                if (_airDashRemaining > 0.0001f)
                {
                    _airDashRemaining -= delta;
                    return velocity;
                }
                CancelAirDash();
            }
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
            velocity = SlopeLaunch(_longJumpDirection, floorNormal, settings)
                + Vector3.Up * settings.LongJumpVerticalVelocity;
            JumpAccepted = true;
            _coyoteRemaining = 0f;
            return velocity;
        }

        if (jumpPressed && State != MovementState.SideSomersault && (grounded || _coyoteRemaining > 0f))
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
        else if (State == MovementState.SideSomersault)
        {
            float speedLimit = settings.SomersaultSpeedLimit;
            if (wishDirection.LengthSquared() > 0.0001f)
            {
                horizontal = horizontal.MoveToward(wishDirection * speedLimit,
                    Mathf.Max(0f, settings.SomersaultAirAcceleration) * delta);
            }
            horizontal = horizontal.LimitLength(speedLimit);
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
        else if (_flying && !grounded)
        {
            // Steering turns him and pulling back brakes him as usual, but speed above his run only fades.
            float fading = Mathf.Max(0f, horizontal.Length() - Mathf.Max(0f, settings.FlightDrag) * delta);
            horizontal += wishDirection * settings.AirAcceleration * airControl * delta;
            horizontal = horizontal.LimitLength(wishDirection.LengthSquared() > 0.0001f
                ? Mathf.Max(settings.MoveSpeed, fading) : fading);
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
            if (!grounded && IsLeavingWall)
            {
                // Steering along or away from the wall is untouched. Slowing down has its own limit,
                // and once stopped he only drifts back.
                float outward = velocity.X * _kickedWall.X + velocity.Z * _kickedWall.Z;
                float slowest = outward > 0f
                    ? Mathf.Max(0f, outward - Mathf.Max(0f, settings.WallKickBraking) * delta)
                    : outward - Mathf.Max(0f, settings.WallReturnAcceleration) * delta;
                horizontal += _kickedWall * Mathf.Max(0f, slowest - horizontal.Dot(_kickedWall));
            }
        }

        velocity.X = horizontal.X;
        velocity.Z = horizontal.Z;
        return velocity;
    }

    /// <summary>
    /// The long jump's run-up speed, aimed up the slope he is on so the slope cannot catch him. Steep slopes cost
    /// speed instead of adding height past the limit. Flat and downhill launches stay level.
    /// </summary>
    private static Vector3 SlopeLaunch(Vector3 direction, Vector3 floorNormal, Settings settings)
    {
        float speed = settings.LongJumpHorizontalSpeed;
        float rise = floorNormal.Y > 0.01f ? -floorNormal.Dot(direction) / floorNormal.Y : 0f;
        rise *= Mathf.Max(0f, settings.LongJumpSlopeLift);
        if (rise <= 0.001f)
            return direction * speed;
        Vector3 launch = (direction + Vector3.Up * rise).Normalized() * speed;
        return launch * Mathf.Min(1f, Mathf.Max(0f, settings.LongJumpSlopeLiftLimit) / launch.Y);
    }

    private bool TryTurnaroundSkid(ref Vector3 velocity, Vector3 horizontal, Vector3 wishDirection,
        bool jumpPressed, float delta, Settings settings)
    {
        float speed = horizontal.Length();
        bool reversing = SkidDirectionDot < settings.SkidReversalDot;
        if (State == MovementState.TurnaroundSkid)
        {
            bool stillTurning = _skidTravelDirection.Dot(wishDirection) < settings.SkidReversalDot;
            float minimumDuration = Mathf.Min(settings.SkidMinimumDuration, settings.SkidMaximumDuration);
            SkidEligible = stillTurning && SkidElapsed < settings.SkidMaximumDuration
                && (SkidElapsed < minimumDuration || speed >= settings.SkidMinimumSpeed);
            if (!SkidEligible)
            {
                State = MovementState.Normal;
                // Keep facing into the turn while normal acceleration finishes the reversal.
                FacingTurnaround = stillTurning && horizontal.Dot(wishDirection) < 0f;
                return false;
            }
        }
        else
        {
            FacingTurnaround &= reversing;
            SkidEligible = reversing && !FacingTurnaround && speed >= settings.SkidMinimumSpeed
                && settings.SkidMaximumDuration > 0f;
            if (!SkidEligible)
                return false;
            _skidTravelDirection = horizontal.Normalized();
            SkidElapsed = 0f;
        }

        if (jumpPressed)
        {
            State = MovementState.SideSomersault;
            velocity = wishDirection * settings.SomersaultSpeedLimit + Vector3.Up * settings.SomersaultVerticalVelocity;
            JumpAccepted = true;
            FacingTurnaround = false;
            _coyoteRemaining = 0f;
        }
        else
        {
            State = MovementState.TurnaroundSkid;
            FacingTurnaround = true;
            SkidElapsed += delta;
            Vector3 braked = horizontal.MoveToward(Vector3.Zero, Mathf.Max(0f, settings.SkidDeceleration) * delta);
            velocity = new Vector3(braked.X, velocity.Y, braked.Z);
        }
        return true;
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
        else if (state == MovementState.TurnaroundSkid || (state == MovementState.SideSomersault && jumpAccepted))
            direction = input;
        else if (state is MovementState.SideSomersault or MovementState.AirDash)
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
