using Godot;
using Xunit;
using static StaplerBrain;

public class StaplerBrainTests
{
    private const float Tick = 1f / 60;
    private static readonly Settings Beat = new(10f, 0.5f, 0.35f, 1.5f, 3);

    // Every hop lasts one second here.
    private static List<Mood> Play(StaplerBrain brain, float seconds, float distance = 5f, bool canSee = true)
    {
        var seen = new List<Mood>();
        int air = 0;
        for (int i = 0; i < seconds * 60; i++)
        {
            air = brain.Current == Mood.Hop ? air + 1 : 0;
            if (brain.Step(distance, canSee, air == 0 || air > 60, Tick, Beat))
                seen.Add(brain.Current);
        }
        return seen;
    }

    [Theory]
    [InlineData(10.1f, true)]
    [InlineData(3f, false)]
    public void StaysIdle_WhenTheFrogIsFarOrHidden(float distance, bool canSee) =>
        Assert.Empty(Play(new StaplerBrain(), 5f, distance, canSee));

    [Fact]
    public void HopsThreeTimes_ThenRests_AndStartsAgain() =>
        Assert.Equal([Mood.Crouch, Mood.Hop, Mood.Snap, Mood.Crouch, Mood.Hop, Mood.Snap, Mood.Crouch, Mood.Hop, Mood.Rest,
            Mood.Crouch, Mood.Hop, Mood.Snap], Play(new StaplerBrain(), 10f).Take(12));

    [Fact]
    public void LosesInterest_AfterTheHop_WhenTheFrogLeaves()
    {
        var brain = new StaplerBrain();
        brain.Step(5f, true, true, Tick, Beat);
        Assert.Equal([Mood.Hop, Mood.Snap, Mood.Idle], Play(brain, 5f, 30f));
    }

    [Fact]
    public void RestsNext_AfterHittingTheFrogInTheAir()
    {
        var brain = new StaplerBrain();
        while (brain.Current != Mood.Hop)
            brain.Step(5f, true, true, Tick, Beat);
        brain.HitFrog(Beat);
        Assert.Equal(Mood.Hop, brain.Current); // It lands first.
        Assert.Equal(Mood.Rest, Play(brain, 2f)[0]);
    }

    [Fact]
    public void BitesTheTongue_OnlyBeforeItIsDown()
    {
        var brain = new StaplerBrain();
        var seen = new Dictionary<Mood, bool>();
        int air = 0;
        for (int i = 0; i < 600; i++)
        {
            air = brain.Current == Mood.Hop ? air + 1 : 0;
            brain.Step(5f, true, air == 0 || air > 60, Tick, Beat);
            seen[brain.Current] = brain.StopsTongue;
        }
        Assert.True(seen[Mood.Crouch] && seen[Mood.Hop]);
        Assert.False(seen[Mood.Snap] || seen[Mood.Rest]);
    }

    [Fact]
    public void HopTravel_LeadsARunner_AndKeepsToItsReach()
    {
        Assert.True(HopTravel(new Vector3(0f, 2f, 4f), new Vector3(3f, 5f, 0f), 1f, 0.5f, 7f).IsEqualApprox(new Vector3(1.5f, 0f, 4f)));
        Assert.Equal(7f, HopTravel(new Vector3(0f, 0f, 20f), Vector3.Zero, 1f, 0.5f, 7f).Length(), 3);
    }
}
