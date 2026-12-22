using static PlayerController;

public class LandingAnimationStateTests
{
    [Theory]
    [InlineData(false, false, false)]
    [InlineData(false, true, true)]
    [InlineData(true, false, false)]
    [InlineData(true, true, false)]
    public void LandingDetection_RequiresAirborneToGroundedEdge(
        bool previous, bool current, bool expected)
    {
        Assert.Equal(expected, HasJustLanded(previous, current));
    }

    [Theory]
    [InlineData(PlayerAnimationState.JumpStart)]
    [InlineData(PlayerAnimationState.JumpRise)]
    [InlineData(PlayerAnimationState.Falling)]
    public void Contact_InterruptsAnyAirborneClip(PlayerAnimationState current)
    {
        Assert.Equal(PlayerAnimationState.Landing,
            SelectAnimationState(current, false, true,
                jumpStartComplete: false, justLanded: true));
    }

    [Theory]
    [InlineData(10f, true, true, true)]
    [InlineData(10f, true, false, false)]   // Still fading in: leaving now would cut.
    [InlineData(10f, false, true, false)]   // Letting go of the stick plays the whole landing.
    [InlineData(1f, true, true, false)]
    public void MovingLanding_RunsOut(float speed, bool moving, bool shown, bool expected)
        => Assert.Equal(expected, LandingRunsOut(speed, moving, 10f, shown));

    [Fact]
    public void ContinuedGroundContact_DoesNotRetriggerLanding()
    {
        Assert.False(HasJustLanded(true, true));
        Assert.Equal(PlayerAnimationState.Landing,
            SelectAnimationState(PlayerAnimationState.Landing, false, true));
        Assert.Equal(PlayerAnimationState.Locomotion,
            SelectAnimationState(PlayerAnimationState.Landing, false, true,
                landingComplete: true));
        Assert.Equal(PlayerAnimationState.Locomotion,
            SelectAnimationState(PlayerAnimationState.Locomotion, false, true));
    }

    [Fact]
    public void LedgeFall_EntersFallingThenLandingOnContact()
    {
        var state = SelectAnimationState(PlayerAnimationState.Locomotion,
            false, false, verticalVelocity: -1f);
        Assert.Equal(PlayerAnimationState.Falling, state);
        state = SelectAnimationState(state, false, true,
            justLanded: HasJustLanded(false, true));
        Assert.Equal(PlayerAnimationState.Landing, state);
    }

    [Fact]
    public void NormalJumpSequence_PlaysLandingBeforeLocomotion()
    {
        var state = SelectAnimationState(PlayerAnimationState.Locomotion,
            true, false, verticalVelocity: 9f);
        Assert.Equal(PlayerAnimationState.JumpStart, state);
        state = SelectAnimationState(state, false, false, true, 3f);
        Assert.Equal(PlayerAnimationState.JumpRise, state);
        state = SelectAnimationState(state, false, false, verticalVelocity: -1f);
        Assert.Equal(PlayerAnimationState.Falling, state);
        state = SelectAnimationState(state, false, true, justLanded: true);
        Assert.Equal(PlayerAnimationState.Landing, state);
        state = SelectAnimationState(state, false, true, landingComplete: false);
        Assert.Equal(PlayerAnimationState.Landing, state);
        state = SelectAnimationState(state, false, true, landingComplete: true);
        Assert.Equal(PlayerAnimationState.Locomotion, state);
    }

    [Fact]
    public void AcceptedJump_ImmediatelyInterruptsLanding()
    {
        Assert.Equal(PlayerAnimationState.JumpStart,
            SelectAnimationState(PlayerAnimationState.Landing,
                true, false, verticalVelocity: 9f));
    }

    [Theory]
    [InlineData(-1f)]
    [InlineData(0f)]
    [InlineData(1f)]
    public void LosingGroundContact_ImmediatelyInterruptsLanding(float velocity)
    {
        Assert.Equal(PlayerAnimationState.Falling,
            SelectAnimationState(PlayerAnimationState.Landing,
                false, false, verticalVelocity: velocity));
    }
}
