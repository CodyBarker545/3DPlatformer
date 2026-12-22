using Xunit;
using static ClockerBrain;

public class ClockerBrainTests
{
    private const float Tick = 1f / 60;
    private static readonly Settings Tuning = new(6f, 11f, 0.6f, 0.7f, 1.5f);

    private static ClockerBrain After(float seconds, float distance, bool canSee = true, ClockerBrain? brain = null)
    {
        brain ??= new ClockerBrain();
        for (float time = 0f; time < seconds; time += Tick)
            brain.Step(distance, canSee, Tick, Tuning);
        return brain;
    }

    [Theory]
    [InlineData(6.1f, true)]
    [InlineData(2f, false)]
    public void KeepsMoping_WhenTheFrogIsFarOrHidden(float distance, bool canSee) =>
        Assert.Equal(Mood.Mope, After(5f, distance, canSee).Current);

    [Fact]
    public void IsStartledBeforeHeRushes()
    {
        var brain = new ClockerBrain();
        Assert.True(brain.Step(5f, true, Tick, Tuning));
        Assert.Equal(Mood.Startled, brain.Current);
        Assert.Equal(Mood.Startled, After(0.5f, 5f, brain: brain).Current);
        Assert.Equal(Mood.Rush, After(0.2f, 5f, brain: brain).Current);
    }

    [Fact]
    public void KeepsRushingPastSightRange_ThenGivesUp()
    {
        ClockerBrain brain = After(1f, 5f);
        Assert.Equal(Mood.Rush, After(1f, 10f, brain: brain).Current);
        Assert.Equal(Mood.Mope, After(Tick, 11.5f, brain: brain).Current);
    }

    [Fact]
    public void ForgetsAFrogHeCannotSee()
    {
        ClockerBrain brain = After(1f, 5f);
        Assert.Equal(Mood.Rush, After(1f, 5f, canSee: false, brain: brain).Current);
        Assert.Equal(Mood.Mope, After(0.7f, 5f, canSee: false, brain: brain).Current);
    }

    [Fact]
    public void PausesAfterABump_ThenRushesAgain()
    {
        ClockerBrain brain = After(1f, 5f);
        brain.Bumped(Tuning);
        Assert.Equal(Mood.Recover, After(0.5f, 2f, brain: brain).Current);
        Assert.Equal(Mood.Rush, After(0.3f, 2f, brain: brain).Current);
    }

    [Theory]
    [InlineData(1.3f, -8f, true)]   // Falling onto him
    [InlineData(1.3f, 3f, false)]   // Rising past him
    [InlineData(0.2f, -8f, false)]  // Falling beside him
    [InlineData(0f, 0f, false)]     // Walking into him
    public void OnlyFallingFromAboveIsAStomp(float feet, float speed, bool expected) =>
        Assert.Equal(expected, IsStomp(feet, 0f, 1.2f, speed));
}
