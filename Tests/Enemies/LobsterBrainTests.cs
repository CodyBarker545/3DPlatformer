using Godot;
using Xunit;
using static LobsterBrain;

public class LobsterBrainTests
{
    private const float Tick = 1f / 60;
    private static readonly Settings Beat = new(1.4f, 3.2f, 2.4f, 1.2f, 1.4f, 1f, 1.1f, 0.8f, 0.2f, 0f);

    private static LobsterBrain Awake(int hits = 0)
    {
        var brain = new LobsterBrain();
        brain.Wake(Beat);
        for (int i = 0; i < hits; i++)
        {
            Until(brain, Mood.Stuck);
            Assert.True(brain.TakeHit(Beat));
        }
        return brain;
    }

    private static void Until(LobsterBrain brain, Mood mood)
    {
        for (int i = 0; i < 60 * 60 && brain.Current != mood; i++)
            brain.Step(Tick, Beat);
        Assert.Equal(mood, brain.Current);
    }

    private static float Lasts(LobsterBrain brain, Mood mood)
    {
        Until(brain, mood);
        int ticks = 0;
        for (; brain.Current == mood; ticks++)
            brain.Step(Tick, Beat);
        return ticks * Tick;
    }

    [Fact]
    public void WaitsForTheFrog()
    {
        var brain = new LobsterBrain();
        for (int i = 0; i < 600; i++)
            Assert.False(brain.Step(Tick, Beat));
        brain.Wake(Beat);
        Assert.Equal(Mood.Rest, brain.Current);
    }

    [Theory]
    [InlineData(0, new[] { Mood.Aim, Mood.Slam, Mood.Stuck, Mood.PullOut, Mood.Rest, Mood.SweepWarn, Mood.Sweep, Mood.Rest, Mood.Aim })]
    [InlineData(1, new[] { Mood.SnapWarn, Mood.Snap, Mood.Rest, Mood.PotsWarn, Mood.Pots, Mood.SweepWarn, Mood.Sweep, Mood.Rest, Mood.Aim, Mood.Slam, Mood.Stuck, Mood.PullOut, Mood.Rest, Mood.SnapWarn, Mood.Snap, Mood.PotsWarn })]
    [InlineData(2, new[] { Mood.SweepWarn, Mood.Sweep, Mood.Rest, Mood.SnapWarn, Mood.Snap, Mood.PotsWarn, Mood.Pots, Mood.SweepWarn, Mood.Sweep, Mood.Rest, Mood.Aim, Mood.Slam, Mood.Stuck })]
    public void EachRoundHasItsOwnMoves(int hits, Mood[] expected)
    {
        var brain = Awake(hits); // After a hit the first move comes with no rest before it.
        var seen = new List<Mood>();
        for (int i = 0; i < 60 * 60 && seen.Count < expected.Length; i++)
            if (brain.Step(Tick, Beat))
                seen.Add(brain.Current);
        Assert.Equal(expected, seen);
    }

    [Fact]
    public void OnlyTheStuckClawCanBeHurt()
    {
        var brain = Awake();
        for (int i = 0; i < 60 * 20; i++)
        {
            brain.Step(Tick, Beat);
            if (brain.Current != Mood.Stuck)
                Assert.False(brain.TakeHit(Beat));
        }
        Assert.Equal(0, brain.Hits);
    }

    [Fact]
    public void ThreeHitsBeatHim_AndTheLastRoundCostsAClaw()
    {
        Assert.False(Awake(1).HasLostClaw);
        var brain = Awake(2);
        Assert.True(brain.HasLostClaw);
        Assert.Equal(2, brain.Round);
        Until(brain, Mood.Stuck);
        brain.TakeHit(Beat);
        Assert.Equal(Mood.Beaten, brain.Current);
        Assert.False(brain.Step(100f, Beat));
        brain.Reset();
        Assert.Equal((Mood.Waiting, 0, 0), (brain.Current, brain.Hits, brain.Round));
    }

    [Fact]
    public void WarningsGetShorterEachRound_AndTheChanceAfterTheFirst()
    {
        Assert.Equal(1.4f, Lasts(Awake(), Mood.Aim), 0.04f);
        Assert.Equal(0.84f, Lasts(Awake(2), Mood.Aim), 0.04f);
        Assert.Equal(3.2f, Lasts(Awake(), Mood.Stuck), 0.04f);
        Assert.Equal(2.4f, Lasts(Awake(1), Mood.Stuck), 0.04f);
        Assert.Equal(2.4f, Lasts(Awake(2), Mood.Stuck), 0.04f);
    }

    [Fact]
    public void NoWarningIsEverTooShortToRead()
    {
        var rushed = Beat with { AimTime = 0.1f, SweepWarnTime = 0.1f, SnapWarnTime = 0.1f, PotsWarnTime = 0.1f, Hurry = 0.4f, DoubleSlams = 1f };
        var brain = Awake(2);
        var warnings = new[] { Mood.Aim, Mood.SweepWarn, Mood.SnapWarn, Mood.PotsWarn };
        brain.Step(100f, rushed); // Out of the Hurt that still had the old times.
        float lasted = 0f;
        for (int i = 0; i < 60 * 40; i++)
        {
            Mood before = brain.Current;
            lasted += Tick;
            if (!brain.Step(Tick, rushed))
                continue;
            if (warnings.Contains(before))
                Assert.True(lasted > ShortestWarning - 0.02f, $"{before} lasted {lasted}");
            lasted = 0f;
        }
    }

    [Theory]
    [InlineData(0, false)]
    [InlineData(1, true)]
    public void ADoubleSlamComesDownTwice_ThenAlwaysJams(int hits, bool twice)
    {
        var always = Beat with { DoubleSlams = 1f };
        var brain = Awake(hits);
        var seen = new List<Mood>();
        for (int i = 0; i < 60 * 40 && brain.Current != Mood.Stuck; i++)
            if (brain.Step(Tick, always))
                seen.Add(brain.Current);
        Assert.Equal(twice ? 2 : 1, seen.Count(mood => mood == Mood.Slam));
        Assert.Equal(twice, seen.Contains(Mood.Bounce));
        Assert.Equal(Mood.Stuck, brain.Current);
    }

    [Theory]
    [InlineData(0f, 0.1f, 0.05f, true)]
    [InlineData(0f, 0.1f, 0.18f, true)]
    [InlineData(0f, 0.1f, 0.3f, false)]
    [InlineData(0.1f, 0f, -0.08f, true)]
    [InlineData(3.1f, 3.2f, -3.12f, true)] // Across the seam where the angle wraps round.
    public void SweepCatchesWhatItPasses(float before, float after, float spot, bool caught) =>
        Assert.Equal(caught, SweepPasses(before, after, spot, 0.1f));

    [Fact]
    public void MeasuresToTheArenaEdge()
    {
        Assert.Equal(23f, ToEdge(Vector2.Zero, 1f, 23f), 0.001f);
        Assert.Equal(17f, ToEdge(new Vector2(0f, 6f), 0f, 23f), 0.001f);
        Assert.Equal(29f, ToEdge(new Vector2(0f, 6f), Mathf.Pi, 23f), 0.001f);
    }

    [Fact]
    public void TheSnapNeverCarriesHimTowardTheFrog()
    {
        foreach (Vector2 stand in new[] { Vector2.Zero, new Vector2(6f, 0f), new Vector2(-3f, 4f) })
            for (float angle = 0f; angle < Mathf.Tau; angle += 0.3f)
            {
                Vector2 frog = stand + Vector2.FromAngle(angle) * 9f;
                Vector2 to = SnapTo(stand, frog, 6f);
                Assert.True(to.Length() < 6.01f);
                Assert.True((to - stand).Dot(stand - frog) > -0.01f);
            }
    }

    [Fact]
    public void AHitNearTheEdgeKnocksHimInward()
    {
        Assert.Equal(Vector2.Right, SafeKnock(new Vector2(10f, 0f), Vector2.Right, 6f, 21f));
        for (float angle = 0f; angle < Mathf.Tau; angle += 0.3f)
        {
            Vector2 frog = new(21f, 0f), landed = frog + SafeKnock(frog, Vector2.FromAngle(angle), 5.4f, 21.5f) * 5.4f;
            Assert.True(landed.Length() < 21.6f, $"{angle}: {landed}");
        }
    }
}
