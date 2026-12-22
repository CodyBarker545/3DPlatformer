using Xunit;

public class IdleFlourishTests
{
    private const float Tick = 0.25f;

    private static bool Rest(IdleFlourish flourish, float seconds, float delay = 2f, float duration = 1f)
    {
        bool playing = flourish.IsPlaying;
        for (float time = 0f; time < seconds; time += Tick)
            playing = flourish.Advance(true, Tick, delay, duration);
        return playing;
    }

    [Fact]
    public void PlaysOnceAfterDelayThenWaitsAgain()
    {
        var flourish = new IdleFlourish();
        Assert.False(Rest(flourish, 1.75f));
        Assert.True(Rest(flourish, 0.25f));
        Assert.True(Rest(flourish, 0.75f));
        Assert.False(Rest(flourish, 0.25f));
        Assert.False(Rest(flourish, 1.75f));
        Assert.True(Rest(flourish, 0.25f));
    }

    [Fact]
    public void ActivityCancelsAndRestartsTheWait()
    {
        var flourish = new IdleFlourish();
        Assert.True(Rest(flourish, 2f));
        Assert.False(flourish.Advance(false, Tick, 2f, 1f));
        Assert.False(Rest(flourish, 1.75f));
        Assert.True(Rest(flourish, 0.25f));
    }

    [Fact]
    public void ZeroDelayTurnsItOff() => Assert.False(Rest(new IdleFlourish(), 10f, delay: 0f));

    [Fact]
    public void LeavingTheGroundDuringAFlourishFalls() =>
        Assert.Equal(PlayerController.PlayerAnimationState.Falling, PlayerController.SelectAnimationState(
            PlayerController.PlayerAnimationState.Flourish, false, false));
}
