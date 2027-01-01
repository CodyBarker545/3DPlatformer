using Godot;
using Xunit;
using static DeskFanBrain;

public class DeskFanBrainTests
{
    private const float Tick = 1f / 60;
    private static readonly Settings Round = new(11f, 0.8f, 4.5f, 1.5f);

    private static List<(Mood Mood, bool Covered)> Play(DeskFanBrain brain, float seconds, float distance, bool canSee = true)
    {
        var seen = new List<(Mood, bool)>();
        for (int i = 0; i < seconds * 60; i++)
            if (brain.Step(distance, canSee, Tick, Round))
                seen.Add((brain.Current, brain.CoversFront));
        return seen;
    }

    [Theory]
    [InlineData(11.1f, true)]
    [InlineData(3f, false)]
    public void StaysIdle_WhenTheFrogIsFarOrHidden(float distance, bool canSee) =>
        Assert.Empty(Play(new DeskFanBrain(), 5f, distance, canSee));

    [Fact]
    public void GoesRound_AndItsFrontIsOnlyCoveredWhileItSpins() =>
        Assert.Equal([(Mood.WindUp, true), (Mood.Blow, true), (Mood.Droop, false), (Mood.WindUp, true)],
            Play(new DeskFanBrain(), 9f, 5f).Take(4));

    [Fact]
    public void FinishesTheRound_ThenIdles_WhenTheFrogLeaves()
    {
        var brain = new DeskFanBrain();
        brain.Step(5f, true, Tick, Round);
        Assert.Equal([Mood.Blow, Mood.Droop, Mood.Idle], Play(brain, 9f, 30f).Select(s => s.Mood));
    }

    [Fact]
    public void TheWindSwells_AndOnlyBlowsInTheBlow()
    {
        var brain = new DeskFanBrain();
        float most = 0f;
        for (int i = 0; i < 60 * 8; i++)
        {
            brain.Step(5f, true, Tick, Round);
            if (brain.Current != Mood.Blow)
                Assert.Equal(0f, brain.Strength);
            most = Mathf.Max(most, brain.Strength);
        }
        Assert.Equal(1f, most);
    }

    [Theory]
    [InlineData(0f, 0f, -5f, true)]
    [InlineData(0f, 4f, -5f, true)]    // Height does not count.
    [InlineData(2f, 0f, -5f, true)]    // 22 degrees.
    [InlineData(3f, 0f, -5f, false)]   // 31 degrees.
    [InlineData(0f, 0f, 5f, false)]
    [InlineData(0f, 2f, 0f, false)]    // Right above it.
    public void InFront_IsWithinTheAngle(float x, float y, float z, bool inFront) =>
        Assert.Equal(inFront, InFront(new Vector3(x, y, z), Vector3.Forward, 25f));

    [Fact]
    public void Falloff_IsFullNearBy_AndNothingAtTheEnd()
    {
        Assert.Equal(1f, Falloff(3f, 11f));
        Assert.InRange(Falloff(8.25f, 11f), 0.49f, 0.51f);
        Assert.Equal(0f, Falloff(12f, 11f));
    }
}
