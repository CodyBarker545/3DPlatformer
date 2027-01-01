using Godot;
using Xunit;
using static SwivelBrain;

public class SwivelBrainTests
{
    private const float Tick = 1f / 60;
    private static readonly Settings Round = new(10f, 0.7f, 3f, 2f);

    [Theory]
    [InlineData(10.1f, true)]
    [InlineData(3f, false)]
    public void StaysIdle_WhenTheFrogIsFarOrHidden(float distance, bool canSee)
    {
        var brain = new SwivelBrain();
        for (int i = 0; i < 300; i++)
            Assert.False(brain.Step(distance, canSee, Tick, Round));
    }

    [Fact]
    public void GoesRound_AndIsOnlyOpenWhenDizzy()
    {
        var brain = new SwivelBrain();
        var seen = new List<(Mood, bool)>();
        for (int i = 0; i < 60 * 7; i++)
            if (brain.Step(5f, true, Tick, Round))
                seen.Add((brain.Current, brain.CanBeHurt));
        Assert.Equal([(Mood.WindUp, false), (Mood.Spin, false), (Mood.Dizzy, true), (Mood.WindUp, false)], seen.Take(4));
    }

    [Fact]
    public void FinishesTheRound_ThenIdles_WhenTheFrogLeaves()
    {
        var brain = new SwivelBrain();
        brain.Step(5f, true, Tick, Round);
        var seen = new List<Mood>();
        for (int i = 0; i < 60 * 7; i++)
            if (brain.Step(30f, true, Tick, Round))
                seen.Add(brain.Current);
        Assert.Equal([Mood.Spin, Mood.Dizzy, Mood.Idle], seen);
    }

    [Fact]
    public void HittingTheFrog_EndsTheSpin()
    {
        var brain = new SwivelBrain();
        while (brain.Current != Mood.Spin)
            brain.Step(5f, true, Tick, Round);
        brain.HitFrog(Round);
        Assert.Equal(Mood.Dizzy, brain.Current);
        Assert.Equal(0f, brain.Pace);
    }

    [Fact]
    public void Rebound_TurnsItAwayFromTheWall_AndStaysLevel()
    {
        Vector3 off = Rebound(new Vector3(0.6f, 0f, -0.8f), new Vector3(0f, 0.3f, 1f));
        Assert.True(off.IsEqualApprox(new Vector3(0.6f, 0f, 0.8f)));
        var leaving = new Vector3(0f, 0f, 1f);
        Assert.Equal(leaving, Rebound(leaving, new Vector3(0f, 0f, 1f)));
    }
}
