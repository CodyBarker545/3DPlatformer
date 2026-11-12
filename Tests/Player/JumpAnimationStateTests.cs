using static PlayerController;

public class JumpAnimationStateTests
{
    [Theory]
    [InlineData(PlayerAnimationState.Locomotion)]
    [InlineData(PlayerAnimationState.JumpStart)]
    public void AcceptedJump_EntersJumpStart(PlayerAnimationState current)
    {
        Assert.Equal(PlayerAnimationState.JumpStart,
            SelectAnimationState(current, jumpAccepted: true, isGrounded: false));
    }

    [Fact]
    public void WalkingOffLedge_DoesNotStartJumpAnimation()
    {
        Assert.Equal(PlayerAnimationState.Locomotion,
            SelectAnimationState(PlayerAnimationState.Locomotion,
                jumpAccepted: false, isGrounded: false));
    }

    [Fact]
    public void AirborneWithoutAcceptedJump_KeepsJumpStart()
    {
        Assert.Equal(PlayerAnimationState.JumpStart,
            SelectAnimationState(PlayerAnimationState.JumpStart,
                jumpAccepted: false, isGrounded: false));
    }

    [Theory]
    [InlineData(PlayerAnimationState.Locomotion, false)]
    [InlineData(PlayerAnimationState.JumpStart, false)]
    [InlineData(PlayerAnimationState.JumpStart, true)]
    public void Landing_AlwaysReturnsToLocomotion(
        PlayerAnimationState current, bool jumpAccepted)
    {
        Assert.Equal(PlayerAnimationState.Locomotion,
            SelectAnimationState(current, jumpAccepted, isGrounded: true));
    }
}
