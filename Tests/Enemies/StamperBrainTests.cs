using Xunit;
using static StamperBrain;

public class StamperBrainTests
{
    private const float Tick = 1f / 60;
    private static readonly Settings Beat = new(10f, 0.8f, 0.18f, 1f, 0.3f, 0.9f);

    [Theory]
    [InlineData(10.1f, true)]
    [InlineData(3f, false)]
    public void StaysBored_WhenTheFrogIsFarOrHidden(float distance, bool canSee)
    {
        var brain = new StamperBrain();
        for (int i = 0; i < 300; i++)
            Assert.False(brain.Step(distance, canSee, Tick, Beat));
    }

    [Fact]
    public void KeepsTheBeat_AndIsOnlyOpenAfterTheSlam()
    {
        var brain = new StamperBrain();
        var seen = new List<(Mood, bool)>();
        for (int i = 0; i < 60 * 4; i++)
            if (brain.Step(5f, true, Tick, Beat))
                seen.Add((brain.Current, brain.CanBeHurt));
        Assert.Equal([(Mood.Raise, false), (Mood.Slam, false), (Mood.Hang, true), (Mood.Drop, true), (Mood.Rest, true), (Mood.Raise, false)], seen.Take(6));
    }

    [Fact]
    public void ShowsOffOnce_AfterHittingTheFrog_ThenSlamsAgain()
    {
        var brain = new StamperBrain();
        while (brain.Current != Mood.Hang)
            brain.Step(5f, true, Tick, Beat);
        brain.HitFrog(Beat);
        Assert.Equal(Mood.Hang, brain.Current); // He lands first.
        while (brain.Current != Mood.Rest)
            brain.Step(5f, true, Tick, Beat);
        int ticks = 0;
        for (; brain.Current == Mood.Rest; ticks++)
        {
            Assert.True(brain.IsCrowing && brain.CanBeHurt);
            brain.Step(5f, true, Tick, Beat);
        }
        Assert.InRange(ticks * Tick, Beat.CrowTime - 0.05f, Beat.CrowTime + 0.05f);
        Assert.False(brain.IsCrowing);
    }

    [Fact]
    public void FinishesTheSlam_ThenGetsBored_WhenTheFrogLeaves()
    {
        var brain = new StamperBrain();
        brain.Step(5f, true, Tick, Beat);
        var seen = new List<Mood>();
        for (int i = 0; i < 60 * 4; i++)
            if (brain.Step(30f, true, Tick, Beat))
                seen.Add(brain.Current);
        Assert.Equal([Mood.Slam, Mood.Hang, Mood.Drop, Mood.Rest, Mood.Bored], seen);
    }

    [Theory]
    [InlineData(4.1f, 0f, true)]
    [InlineData(4.1f, 0.6f, false)]   // Jumped over it.
    [InlineData(4.1f, -0.9f, true)]   // A step down: the ring goes through his chest.
    [InlineData(4.1f, -2f, false)]    // A floor below: it passes over his head.
    [InlineData(4.3f, 0f, false)]     // Not there yet.
    [InlineData(3.9f, 0f, false)]     // Already past.
    public void WaveCatches_WhoeverTheRingPassesThrough(float distance, float feet, bool caught) =>
        Assert.Equal(caught, StamperBrain.WaveCatches(4f, 4.15f, distance, feet, 0.5f));
}
