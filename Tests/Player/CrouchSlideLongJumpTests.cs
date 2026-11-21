using Godot;
using Xunit;
using static PlayerMovement;

public class CrouchSlideLongJumpTests
{
    private static readonly Settings Tuning = new(
        8.5f, 55, 65, 10, 24, 55, 12, 4, 0.75f, 60, 17, 5.8f, 60, 35, 0.75f);
    private const float Tick = 1f / 60;
    private static readonly Vector3 Forward = new(0, 0, -1);

    private static Vector3 Step(PlayerMovement motor, Vector3 velocity,
        bool grounded = true, bool crouch = false, bool jump = false,
        Vector3? direction = null, float delta = Tick) =>
        motor.Step(velocity, direction ?? Forward, grounded, crouch, jump, delta, Tuning);

    private static (PlayerMovement motor, Vector3 velocity) Slide(float speed = 8.5f)
    {
        var motor = new PlayerMovement();
        return (motor, Step(motor, Forward * speed, crouch: true));
    }

    private static (PlayerMovement motor, Vector3 velocity) LongJump()
    {
        var (motor, velocity) = Slide();
        return (motor, Step(motor, velocity, crouch: true, jump: true));
    }

    [Fact]
    public void StationaryCrouch_BlocksRunningUntilReleased()
    {
        var motor = new PlayerMovement();
        Vector3 velocity = Step(motor, Vector3.Zero, crouch: true);
        Assert.Equal(MovementState.Crouching, motor.State);
        for (int i = 0; i < 60; i++)
            velocity = Step(motor, velocity, crouch: true);
        Assert.Equal(Vector3.Zero, velocity);
        velocity = Step(motor, velocity);
        Assert.Equal(MovementState.Normal, motor.State);
        Assert.True(velocity.Z < 0);
    }

    [Fact]
    public void BelowSlideEntrySpeed_CrouchesAndBrakes()
    {
        var motor = new PlayerMovement();
        Vector3 result = Step(motor, Forward * 3, crouch: true);
        Assert.Equal(MovementState.Crouching, motor.State);
        Assert.InRange(result.Length(), 0, 2.999f);
    }

    [Fact]
    public void SlideEntry_PreservesMomentumDespiteOppositeInput()
    {
        var motor = new PlayerMovement();
        Vector3 incoming = new(3, 0, -7);
        Vector3 result = Step(motor, incoming, crouch: true, direction: -Forward);
        Assert.Equal(MovementState.Sliding, motor.State);
        Assert.Equal(incoming, result);
    }

    [Fact]
    public void Slide_DeceleratesWithConfiguredFriction()
    {
        var (motor, velocity) = Slide();
        Vector3 result = Step(motor, velocity, crouch: true, direction: Vector3.Zero, delta: 0.25f);
        Assert.Equal(5.5f, result.Length(), 4);
        Assert.True(Tuning.SlideFriction < Tuning.Deceleration);
    }

    [Fact]
    public void SlideSteering_IsRateLimitedAndAddsNoSpeed()
    {
        var (motor, velocity) = Slide();
        Vector3 result = Step(motor, velocity, crouch: true, direction: -Forward);
        Assert.InRange(Forward.AngleTo(result.Normalized()), 0, Mathf.DegToRad(1.01f));
        Assert.True(result.Length() < velocity.Length());
        Assert.True(result.Z < 0);
    }

    [Fact]
    public void SlideRelease_PreservesVelocityThenResumesNormalBraking()
    {
        var (motor, velocity) = Slide();
        Vector3 result = Step(motor, velocity, direction: Vector3.Zero);
        Assert.Equal(MovementState.Normal, motor.State);
        Assert.Equal(velocity, result);
        Assert.True(Step(motor, result, direction: Vector3.Zero).Length() < result.Length());
    }

    [Fact]
    public void Slide_SlowsIntoCrouchWhileShiftHeld()
    {
        var (motor, velocity) = Slide();
        for (int i = 0; i < 180; i++)
            velocity = Step(motor, velocity, crouch: true);
        Assert.Equal(MovementState.Crouching, motor.State);
        Assert.Equal(Vector3.Zero, velocity);
    }

    [Fact]
    public void RepeatedSlideEntry_DoesNotStackSpeed()
    {
        var (motor, velocity) = Slide();
        float startingSpeed = velocity.Length();
        for (int i = 0; i < 20; i++)
        {
            velocity = Step(motor, velocity);
            velocity = Step(motor, velocity, crouch: true);
        }
        Assert.True(velocity.Length() <= startingSpeed);
    }

    [Fact]
    public void LongJump_UsesSlideDirectionAndFixedLaunchSpeeds()
    {
        var (motor, velocity) = Slide(20);
        Vector3 result = Step(motor, velocity, crouch: true, jump: true, direction: Vector3.Right);
        Assert.Equal(MovementState.LongJump, motor.State);
        Assert.True(motor.JumpAccepted);
        Assert.Equal(new Vector3(0, Tuning.LongJumpVerticalVelocity, -Tuning.LongJumpHorizontalSpeed), result);
    }

    [Theory]
    [InlineData(false, true)]
    [InlineData(false, false)]
    [InlineData(true, false)]
    public void WithoutDirectionalCrouchOrSlide_SpaceUsesExistingNormalJump(bool crouch, bool moving)
    {
        var motor = new PlayerMovement();
        Vector3 result = Step(motor, Vector3.Zero, crouch: crouch, jump: true,
            direction: moving ? Forward : Vector3.Zero);
        Assert.Equal(10, result.Y);
        Assert.Equal(MovementState.Normal, motor.State);
        Assert.True(motor.JumpAccepted);
    }

    [Fact]
    public void CrouchJump_FromRestLaunchesAndFacesTheInputDirection()
    {
        var motor = new PlayerMovement();
        Vector3 velocity = Step(motor, Vector3.Zero, crouch: true);
        Vector3 result = Step(motor, velocity, crouch: true, jump: true, direction: Vector3.Right);
        Assert.Equal(MovementState.LongJump, motor.State);
        Assert.True(motor.JumpAccepted);
        Assert.Equal(new Vector3(Tuning.LongJumpHorizontalSpeed, Tuning.LongJumpVerticalVelocity, 0), result);
        Assert.Equal(new Vector3(Tuning.LongJumpHorizontalSpeed, 0, 0),
            FacingDirection(Vector3.Right, result, true, true, false, motor.State));
    }

    [Fact]
    public void WalkingOffSlide_DoesNotAllowLongJump()
    {
        var (motor, velocity) = Slide();
        for (int i = 0; i < 10; i++)
            velocity = Step(motor, velocity, grounded: false, crouch: true);
        Vector3 result = Step(motor, velocity, grounded: false, crouch: true, jump: true);
        Assert.Equal(MovementState.Normal, motor.State);
        Assert.False(motor.JumpAccepted);
        Assert.True(result.Y < velocity.Y);
    }

    [Fact]
    public void LongJump_RejectsAnAirborneJumpAndKeepsItsMomentum()
    {
        var (motor, velocity) = LongJump();
        Vector3 result = Step(motor, velocity, grounded: false, crouch: true, jump: true);
        Assert.False(motor.JumpAccepted);
        Assert.Equal(MovementState.LongJump, motor.State);
        Assert.True(result.Y < velocity.Y);
        Assert.Equal(velocity.Z, result.Z);
    }

    [Fact]
    public void LongJumpAirSteering_IsRateLimitedAndStaysInLaunchCone()
    {
        var (motor, velocity) = LongJump();
        Vector3 first = Step(motor, velocity, grounded: false, direction: -Forward);
        Vector3 firstHorizontal = new(first.X, 0, first.Z);
        Assert.InRange(Forward.AngleTo(firstHorizontal.Normalized()), 0, Mathf.DegToRad(1.01f));
        for (int i = 0; i < 100; i++)
            velocity = Step(motor, velocity, grounded: false, direction: -Forward);
        Vector3 horizontal = new(velocity.X, 0, velocity.Z);
        Assert.InRange(Forward.AngleTo(horizontal.Normalized()), 0, Mathf.DegToRad(35.01f));
        Assert.Equal(Tuning.LongJumpHorizontalSpeed, horizontal.Length(), 3);
    }

    [Fact]
    public void LongJump_NoInputKeepsMomentumAndWallCollisionDoesNotRestoreSpeed()
    {
        var (motor, velocity) = LongJump();
        velocity.Z = -3;
        Vector3 result = Step(motor, velocity, grounded: false, direction: Vector3.Zero);
        Assert.Equal(-3, result.Z);
        Assert.Equal(0, result.X);
    }

    [Fact]
    public void LongJump_LandsWithControllableMomentumAndRestoresJump()
    {
        var (motor, velocity) = LongJump();
        velocity.Y = 0;
        Vector3 result = Step(motor, velocity);
        Assert.Equal(MovementState.Normal, motor.State);
        Assert.InRange(-result.Z, Tuning.MoveSpeed, Tuning.LongJumpHorizontalSpeed);
        result = Step(motor, result, jump: true);
        Assert.True(motor.JumpAccepted);
        Assert.Equal(10, result.Y);
    }

    [Fact]
    public void NormalJump_RejectsASecondAirborneJump()
    {
        var motor = new PlayerMovement();
        Vector3 velocity = Step(motor, Forward * Tuning.MoveSpeed, jump: true);
        Vector3 result = Step(motor, velocity, grounded: false, jump: true);
        Assert.False(motor.JumpAccepted);
        Assert.True(result.Y < velocity.Y);
        Assert.Equal(velocity.Z, result.Z);
    }

    [Fact]
    public void LongJump_HasLowerApexAndLongerRangeThanNormalJump()
    {
        var (longMotor, launch) = LongJump();
        var normalMotor = new PlayerMovement();
        var normalLaunch = Step(normalMotor, Forward * Tuning.MoveSpeed, jump: true);
        var (longApex, longRange) = MeasureFlight(longMotor, launch);
        var (normalApex, normalRange) = MeasureFlight(normalMotor, normalLaunch);
        Assert.True(longApex < normalApex * 0.55f);
        Assert.True(longRange > normalRange * 1.2f);
    }

    private static (float apex, float range) MeasureFlight(PlayerMovement motor, Vector3 velocity)
    {
        Vector3 position = velocity * Tick;
        float apex = position.Y;
        while (position.Y > 0)
        {
            velocity = Step(motor, velocity, grounded: false);
            position += velocity * Tick;
            apex = Mathf.Max(apex, position.Y);
        }
        return (apex, -position.Z);
    }
}
