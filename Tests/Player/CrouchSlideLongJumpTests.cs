using Godot;
using Xunit;
using static PlayerMovement;

public class CrouchSlideLongJumpTests
{
    private static readonly Settings Tuning = new(
        8.5f, 55, 65, 10, 24, 55, 7, 0.1f, 12, 4, 0.75f, 60, 11, 7, 60, 35, 0.8f);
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
        Assert.Equal(new Vector3(0, 7, -11), result);
    }

    [Theory]
    [InlineData(false)]
    [InlineData(true)]
    public void WithoutSlide_SpaceUsesExistingNormalJump(bool crouch)
    {
        var motor = new PlayerMovement();
        Vector3 result = Step(motor, Vector3.Zero, crouch: crouch, jump: true);
        Assert.Equal(10, result.Y);
        Assert.Equal(MovementState.Normal, motor.State);
        Assert.True(motor.JumpAccepted);
    }

    [Fact]
    public void WalkingOffSlide_DoesNotAllowLongJump()
    {
        var (motor, velocity) = Slide();
        Vector3 result = Step(motor, velocity, grounded: false, crouch: true, jump: true);
        Assert.Equal(MovementState.Normal, motor.State);
        Assert.Equal(Tuning.AirJumpVelocity, result.Y);
        Assert.True(motor.AirJumpUsed);
        Assert.True(new Vector2(result.X, result.Z).Length() < 1);
    }

    [Fact]
    public void LongJump_AllowsOneDoubleJumpThenRejectsFurtherJumps()
    {
        var (motor, velocity) = LongJump();
        velocity = Step(motor, velocity, grounded: false, crouch: true, jump: true);
        Assert.True(motor.JumpAccepted);
        Assert.True(motor.AirJumpUsed);
        Assert.Equal(MovementState.Normal, motor.State);
        Assert.Equal(Tuning.AirJumpVelocity, velocity.Y);
        Assert.InRange(new Vector2(velocity.X, velocity.Z).Length(), 0, 1.1f);
        for (int i = 0; i < 10; i++)
        {
            float previousY = velocity.Y;
            velocity = Step(motor, velocity, grounded: false, crouch: true, jump: true);
            Assert.False(motor.JumpAccepted);
            Assert.True(velocity.Y < previousY);
            Assert.Equal(MovementState.Normal, motor.State);
            Assert.InRange(new Vector2(velocity.X, velocity.Z).Length(), 0, 1.1f);
        }
        Step(motor, velocity, grounded: true);
        Assert.False(motor.AirJumpUsed);
        velocity = Step(motor, Vector3.Zero, grounded: false, jump: true);
        Assert.True(motor.JumpAccepted);
        Assert.Equal(Tuning.AirJumpVelocity, velocity.Y);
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
        Assert.Equal(11, horizontal.Length(), 3);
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
        Assert.InRange(-result.Z, 8.5f, 11);
        Assert.False(motor.AirJumpUsed);
        result = Step(motor, result, jump: true);
        Assert.True(motor.JumpAccepted);
        Assert.Equal(10, result.Y);
    }

    [Fact]
    public void ExistingDoubleJump_StillBrakesAndOnlyWorksOnceUntilLanding()
    {
        var motor = new PlayerMovement();
        Vector3 velocity = Step(motor, Forward * 8.5f, jump: true);
        velocity = Step(motor, velocity, grounded: false, jump: true);
        Assert.True(motor.JumpAccepted);
        Assert.Equal(7, velocity.Y);
        // Existing air acceleration brakes toward the reduced target before
        // the double-jump impulse removes 90% of the remaining momentum.
        Assert.InRange(-velocity.Z, 0.7f, 0.85f);
        velocity = Step(motor, velocity, grounded: false, jump: true);
        Assert.False(motor.JumpAccepted);
        Assert.True(velocity.Y < 7);
        Step(motor, velocity, grounded: true);
        Assert.False(motor.AirJumpUsed);
    }

    [Fact]
    public void LongJump_HasLowerApexAndLongerIdealRangeThanNormalJump()
    {
        float gravity = Tuning.Gravity * Tuning.LongJumpGravityScale;
        float longApex = Tuning.LongJumpVerticalVelocity * Tuning.LongJumpVerticalVelocity / (2 * gravity);
        float normalApex = Tuning.JumpVelocity * Tuning.JumpVelocity / (2 * Tuning.Gravity);
        float longRange = Tuning.LongJumpHorizontalSpeed * 2 * Tuning.LongJumpVerticalVelocity / gravity;
        float normalRange = Tuning.MoveSpeed * 2 * Tuning.JumpVelocity / Tuning.Gravity;
        Assert.True(longApex < normalApex);
        Assert.True(longRange > normalRange);
    }
}
