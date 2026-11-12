using Xunit;
using static PlayerController;

public class CrouchAnimationStateTests
{
    [Fact]
    public void Crouch_StartsEntryThenHoldsIdle()
    {
        Assert.Equal(PlayerAnimationState.CrouchEnter,
            SelectAnimationState(PlayerAnimationState.Locomotion, false, true, crouchRequested: true));
        Assert.Equal(PlayerAnimationState.CrouchEnter,
            SelectAnimationState(PlayerAnimationState.CrouchEnter, false, true, crouchRequested: true));
        Assert.Equal(PlayerAnimationState.CrouchIdle,
            SelectAnimationState(PlayerAnimationState.CrouchEnter, false, true,
                crouchRequested: true, crouchTransitionComplete: true));
        Assert.Equal(PlayerAnimationState.CrouchIdle,
            SelectAnimationState(PlayerAnimationState.CrouchIdle, false, true, crouchRequested: true));
    }

    [Theory]
    [InlineData(PlayerAnimationState.CrouchEnter)]
    [InlineData(PlayerAnimationState.CrouchIdle)]
    [InlineData(PlayerAnimationState.CrouchExit)]
    public void ReleasingCrouch_PlaysExitUntilComplete(PlayerAnimationState state)
    {
        Assert.Equal(PlayerAnimationState.CrouchExit, SelectAnimationState(state, false, true));
        Assert.Equal(PlayerAnimationState.Locomotion,
            SelectAnimationState(PlayerAnimationState.CrouchExit, false, true, crouchTransitionComplete: true));
    }

    [Fact]
    public void CrouchingDuringExit_ReversesBackToEntry()
    {
        Assert.Equal(PlayerAnimationState.CrouchEnter,
            SelectAnimationState(PlayerAnimationState.CrouchExit, false, true, crouchRequested: true));
    }

    [Theory]
    [InlineData(PlayerAnimationState.CrouchEnter)]
    [InlineData(PlayerAnimationState.CrouchIdle)]
    [InlineData(PlayerAnimationState.CrouchExit)]
    public void Jump_ImmediatelyInterruptsCrouch(PlayerAnimationState state)
    {
        Assert.Equal(PlayerAnimationState.JumpStart,
            SelectAnimationState(state, true, false, verticalVelocity: 10, crouchRequested: true));
    }

    [Theory]
    [InlineData(PlayerAnimationState.CrouchEnter)]
    [InlineData(PlayerAnimationState.CrouchIdle)]
    [InlineData(PlayerAnimationState.CrouchExit)]
    public void LossOfGround_ImmediatelyInterruptsCrouch(PlayerAnimationState state)
    {
        Assert.Equal(PlayerAnimationState.Falling,
            SelectAnimationState(state, false, false, verticalVelocity: 0, crouchRequested: true));
    }

    [Fact]
    public void Landing_CompletesBeforeEnteringCrouch()
    {
        Assert.Equal(PlayerAnimationState.Landing,
            SelectAnimationState(PlayerAnimationState.Falling, false, true, justLanded: true, crouchRequested: true));
        Assert.Equal(PlayerAnimationState.Landing,
            SelectAnimationState(PlayerAnimationState.Landing, false, true, crouchRequested: true));
        Assert.Equal(PlayerAnimationState.CrouchEnter,
            SelectAnimationState(PlayerAnimationState.Landing, false, true,
                landingComplete: true, crouchRequested: true));
    }
}
