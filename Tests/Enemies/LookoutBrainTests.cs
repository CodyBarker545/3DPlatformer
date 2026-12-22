using Xunit;
using static LookoutBrain;

public class LookoutBrainTests
{
    private const float Tick = 1f / 60;
    private static readonly Settings Tuning = new(12f, 16f, 0.7f, 1.5f);

    private static LookoutBrain After(float seconds, float distance, bool canSee = true, LookoutBrain? brain = null)
    {
        brain ??= new LookoutBrain();
        for (float time = 0f; time < seconds; time += Tick)
            brain.Step(distance, canSee, Tick, Tuning);
        return brain;
    }

    [Theory]
    [InlineData(12.1f, true)]
    [InlineData(3f, false)]
    public void KeepsDozing_WhenTheFrogIsFarOrHidden(float distance, bool canSee) =>
        Assert.Equal(Mood.Doze, After(5f, distance, canSee).Current);

    [Fact]
    public void IsStartledOnce_ThenWatches()
    {
        var brain = new LookoutBrain();
        Assert.True(brain.Step(11f, true, Tick, Tuning));
        Assert.Equal(Mood.Startled, brain.Current);
        Assert.False(brain.Step(11f, true, Tick, Tuning));
        Assert.Equal(Mood.Startled, After(0.5f, 11f, brain: brain).Current);
        Assert.Equal(Mood.Watch, After(0.3f, 11f, brain: brain).Current);
        Assert.Equal(Mood.Watch, After(5f, 2f, brain: brain).Current);
    }

    [Fact]
    public void WatchesPastSightRange_ThenDozesOff()
    {
        LookoutBrain brain = After(1f, 11f);
        Assert.Equal(Mood.Watch, After(1f, 15f, brain: brain).Current);
        Assert.Equal(Mood.Doze, After(Tick, 16.5f, brain: brain).Current);
    }

    [Fact]
    public void ForgetsAFrogHeCannotSee()
    {
        LookoutBrain brain = After(1f, 5f);
        Assert.Equal(Mood.Watch, After(1f, 5f, canSee: false, brain: brain).Current);
        Assert.Equal(Mood.Doze, After(0.7f, 5f, canSee: false, brain: brain).Current);
    }

    [Fact]
    public void ATouchStartlesHimAgain()
    {
        LookoutBrain brain = After(1f, 5f);
        brain.Startle(Tuning);
        Assert.Equal(Mood.Startled, After(0.5f, 1f, brain: brain).Current);
        Assert.Equal(Mood.Watch, After(0.3f, 1f, brain: brain).Current);
    }
}
