public class CameraBoomTests
{
    private const float Tick = 1f / 60f;
    private static readonly CameraBoom.Settings Tuning = new(14f, 2.5f, 0.2f, 12f);

    private static CameraBoom At(float distance)
    {
        var boom = new CameraBoom();
        boom.Snap(distance, 0f);
        return boom;
    }

    private static void Run(CameraBoom boom, float distance, float seconds)
    {
        for (int i = 0; i < (int)System.MathF.Round(seconds / Tick); i++)
            boom.Advance(distance, 0f, 0f, Tick, Tuning);
    }

    [Fact]
    public void MovesInFasterThanItMovesOut()
    {
        CameraBoom inward = At(5f), outward = At(1f);
        Run(inward, 1f, 0.2f);
        Run(outward, 5f, 0.2f);
        Assert.True(5f - inward.Distance > 2f * (outward.Distance - 1f));
    }

    [Fact]
    public void WaitsAfterMovingInThenGoesAllTheWayBack()
    {
        CameraBoom boom = At(5f);
        boom.Stop(2f, 0f, Tuning.OutDelay);
        Run(boom, 5f, 0.15f);
        Assert.Equal(2f, boom.Distance);
        Run(boom, 5f, 4f);
        Assert.Equal(5f, boom.Distance);
    }

    [Fact]
    public void AnObstacleStopsItAtOnce()
    {
        CameraBoom boom = At(5f);
        boom.Stop(1.5f, 0.3f, Tuning.OutDelay);
        Assert.Equal((1.5f, 0.3f), (boom.Distance, boom.Slide));
    }

    [Fact]
    public void ThePlayersOwnLookIsNotDelayed()
    {
        CameraBoom boom = At(5f);
        boom.Advance(5f, 0.4f, 0.4f, 0f, Tuning);
        Assert.Equal(0.4f, boom.Slide);
    }

    [Theory]
    [InlineData(0f, 0.5f)]
    [InlineData(2.2f, 0f)]
    [InlineData(5f, 0f)]
    public void RisesOnlyWhenSqueezed(float distance, float expected) =>
        Assert.Equal(expected, CameraBoom.Rise(distance, 2.2f, 0.5f), 3);

    [Fact]
    public void ZeroRangeNeverRises() => Assert.Equal(0f, CameraBoom.Rise(0f, 0f, 0.5f));
}
