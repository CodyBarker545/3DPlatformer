using static PlayerController;

public class JumpRiseAnimationStateTests
{
    [Theory]
    [InlineData(false, 3f, PlayerAnimationState.JumpStart)]
    [InlineData(true, 3f, PlayerAnimationState.JumpRise)]
    [InlineData(true, 0.001f, PlayerAnimationState.JumpRise)]
    [InlineData(true, 0f, PlayerAnimationState.JumpStart)]
    [InlineData(true, -3f, PlayerAnimationState.Falling)]
    public void JumpStart_RequiresCompletionAndPositiveVelocity(
        bool complete, float velocity, PlayerAnimationState expected)
    {
        Assert.Equal(expected, SelectAnimationState(PlayerAnimationState.JumpStart,
            jumpAccepted: false, isGrounded: false,
            jumpStartComplete: complete, verticalVelocity: velocity));
    }

    [Theory]
    [InlineData(3f, PlayerAnimationState.JumpRise)]
    [InlineData(0f, PlayerAnimationState.JumpRise)]
    [InlineData(-3f, PlayerAnimationState.Falling)]
    public void JumpRise_HoldsUntilDescent(float velocity, PlayerAnimationState expected)
    {
        Assert.Equal(expected,
            SelectAnimationState(PlayerAnimationState.JumpRise,
                jumpAccepted: false, isGrounded: false,
                jumpStartComplete: true, verticalVelocity: velocity));
    }

    [Theory]
    [InlineData(3f, PlayerAnimationState.Locomotion)]
    [InlineData(-3f, PlayerAnimationState.Falling)]
    public void LedgeFall_CannotEnterJumpRise(float velocity, PlayerAnimationState expected)
    {
        Assert.Equal(expected,
            SelectAnimationState(PlayerAnimationState.Locomotion,
                jumpAccepted: false, isGrounded: false,
                jumpStartComplete: true, verticalVelocity: velocity));
    }

    [Theory]
    [InlineData(PlayerAnimationState.JumpStart)]
    [InlineData(PlayerAnimationState.JumpRise)]
    public void Landing_OverridesAirborneAnimation(PlayerAnimationState current)
    {
        Assert.Equal(PlayerAnimationState.Locomotion,
            SelectAnimationState(current, jumpAccepted: false, isGrounded: true,
                jumpStartComplete: true, verticalVelocity: 3f));
    }
}
