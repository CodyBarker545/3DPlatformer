using static PlayerController;

public class FallingAnimationStateTests
{
    [Theory]
    [InlineData(PlayerAnimationState.Locomotion)]
    [InlineData(PlayerAnimationState.JumpStart)]
    [InlineData(PlayerAnimationState.JumpRise)]
    public void Descent_EntersFallingWithoutWaitingForClipCompletion(PlayerAnimationState current)
    {
        Assert.Equal(PlayerAnimationState.Falling,
            SelectAnimationState(current, jumpAccepted: false, isGrounded: false,
                jumpStartComplete: false, verticalVelocity: -0.1001f));
    }

    [Theory]
    [InlineData(PlayerAnimationState.JumpStart, -0.1f)]
    [InlineData(PlayerAnimationState.JumpStart, -0.05f)]
    [InlineData(PlayerAnimationState.JumpStart, 0f)]
    [InlineData(PlayerAnimationState.JumpRise, -0.1f)]
    [InlineData(PlayerAnimationState.JumpRise, -0.05f)]
    [InlineData(PlayerAnimationState.JumpRise, 0f)]
    public void ApexDeadband_HoldsCurrentState(PlayerAnimationState current, float velocity)
    {
        Assert.Equal(current,
            SelectAnimationState(current, jumpAccepted: false, isGrounded: false,
                jumpStartComplete: true, verticalVelocity: velocity));
    }

    [Theory]
    [InlineData(-5f)]
    [InlineData(-0.05f)]
    [InlineData(0f)]
    [InlineData(0.05f)]
    public void Falling_DoesNotFlickerWhenVelocityFluctuates(float velocity)
    {
        Assert.Equal(PlayerAnimationState.Falling,
            SelectAnimationState(PlayerAnimationState.Falling,
                jumpAccepted: false, isGrounded: false,
                jumpStartComplete: true, verticalVelocity: velocity));
    }

    [Fact]
    public void GroundContact_OverridesFalling()
    {
        Assert.Equal(PlayerAnimationState.Locomotion,
            SelectAnimationState(PlayerAnimationState.Falling,
                jumpAccepted: false, isGrounded: true, verticalVelocity: -10f));
    }

    [Fact]
    public void NewAcceptedJump_AfterGroundContactCanStartAgain()
    {
        Assert.Equal(PlayerAnimationState.JumpStart,
            SelectAnimationState(PlayerAnimationState.Locomotion,
                jumpAccepted: true, isGrounded: false, verticalVelocity: 9f));
    }
}
