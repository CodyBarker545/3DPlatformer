using Xunit;
using static CoffeeMachineBrain;

public class CoffeeMachineBrainTests
{
    private const float Tick = 1f / 60;
    private static readonly Settings Temper = new(10f, 1f, 3f, 1.1f);

    private static List<(Mood Mood, float At)> Play(CoffeeMachineBrain brain, float seconds, float distance, bool canSee = true)
    {
        var seen = new List<(Mood, float)>();
        for (int i = 1; i <= seconds * 60; i++)
            if (brain.Step(distance, canSee, Tick, Temper))
                seen.Add((brain.Current, i * Tick));
        return seen;
    }

    [Theory]
    [InlineData(10.1f, true)]
    [InlineData(3f, false)]
    public void StaysIdle_WhenTheFrogIsFarOrHidden(float distance, bool canSee) =>
        Assert.Empty(Play(new CoffeeMachineBrain(), 5f, distance, canSee));

    [Fact]
    public void BoilsRunsAndBursts_Once()
    {
        var brain = new CoffeeMachineBrain();
        var seen = Play(brain, 10f, 5f);
        Assert.Equal([Mood.Boil, Mood.Chase, Mood.Burst], seen.Select(s => s.Mood));
        Assert.InRange(seen[2].At - seen[1].At, 2.95f, 3.05f);
    }

    [Fact]
    public void StillBursts_WhenTheFrogGetsAway()
    {
        var brain = new CoffeeMachineBrain();
        brain.Step(5f, true, Tick, Temper);
        Assert.Equal([Mood.Chase, Mood.Burst], Play(brain, 6f, 40f, false).Select(s => s.Mood));
    }

    [Fact]
    public void BurstsAtOnce_WhenItCatchesHim_ButNotWhileItOnlyBoils()
    {
        var brain = new CoffeeMachineBrain();
        var seen = Play(brain, 5f, 0.5f);
        Assert.Equal(Mood.Burst, seen[2].Mood);
        Assert.InRange(seen[2].At, 1f, 1.1f);
    }

    [Fact]
    public void IsOnlyHot_OnceItRuns()
    {
        var brain = new CoffeeMachineBrain();
        Assert.False(brain.IsHot);
        brain.Step(5f, true, Tick, Temper);
        Assert.False(brain.IsHot);
        Play(brain, 1.1f, 5f);
        Assert.True(brain.IsHot);
    }

    [Fact]
    public void Light_SetsItOff_ButNeverDelaysIt()
    {
        var idle = new CoffeeMachineBrain();
        idle.Light(0.15f);
        Assert.InRange(Play(idle, 2f, 40f)[0].At, 0.1f, 0.2f);

        var nearlyDone = new CoffeeMachineBrain();
        Play(nearlyDone, 3.95f, 5f);
        nearlyDone.Light(0.5f);
        Assert.InRange(Play(nearlyDone, 2f, 5f)[0].At, 0f, 0.15f);
    }
}
