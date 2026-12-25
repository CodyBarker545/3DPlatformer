using System;
using System.Collections.Generic;
using Xunit;

public class TongueStruggleTests
{
    private const float Tick = 1f / 60f;

    private static List<SwingStruggle.Beat> Hang(SwingStruggle fight, int ticks, float frenzy = 1f)
    {
        var beats = new List<SwingStruggle.Beat>();
        for (int tick = 0; tick < ticks; tick++)
        {
            fight.Advance(true, 40f * MathF.Sin(tick * 0.05f), 10f * MathF.Cos(tick * 0.05f), Tick, frenzy);
            if (beats.Count == 0 || beats[^1] != fight.Current)
                beats.Add(fight.Current);
        }
        return beats;
    }

    [Fact]
    public void ALongHangGoesThroughEveryBeatAndPanicsBetweenThem()
    {
        List<SwingStruggle.Beat> beats = Hang(new SwingStruggle(), 1200);
        Assert.Equal(SwingStruggle.Beat.Kick, beats[0]);
        Assert.Equal(6, new HashSet<SwingStruggle.Beat>(beats).Count);
        for (int i = 0; i < beats.Count; i++)
            Assert.Equal(i % 2 == 0, beats[i] == SwingStruggle.Beat.Kick);
        for (int i = 3; i < beats.Count; i += 2)
            Assert.NotEqual(beats[i - 2], beats[i]);
    }

    [Fact]
    public void ResetMakesTheNextSwingsTheSameAgain()
    {
        var fight = new SwingStruggle();
        List<SwingStruggle.Beat> first = Hang(fight, 900);
        fight.Advance(false, 0f, 0f, Tick, 1f);
        List<SwingStruggle.Beat> second = Hang(fight, 900);
        Assert.NotEqual(first, second);
        fight.Reset();
        Assert.Equal(first, Hang(fight, 900));
    }

    [Fact]
    public void NoFrenzyLeavesHimCalm()
    {
        var fight = new SwingStruggle();
        Hang(fight, 600, 0f);
        Assert.Equal(0f, fight.Legs + fight.Arms + fight.Look + fight.Limp + fight.LeftHand + fight.RightHand);
        Assert.Equal(0f, fight.Twist, 5);
    }

    [Fact]
    public void BothHandsLetGoAfterTheSwing()
    {
        var fight = new SwingStruggle();
        while (fight.LeftHand < 1f)
            fight.Advance(true, 0f, 5f, Tick, 1f);
        for (int tick = 0; tick < 10; tick++)
            fight.Advance(false, 0f, 0f, Tick, 1f);
        Assert.Equal(0f, fight.LeftHand + fight.RightHand);
    }

    [Fact]
    public void PullsTakeTurnsAndALongOneChanges()
    {
        var drag = new PullStruggle();
        var ways = new List<PullStruggle.Way>();
        for (int pull = 0; pull < 4; pull++)
        {
            for (int tick = 0; tick < 15; tick++)
                drag.Advance(true, false, Tick, 1f, 1f);
            ways.Add(drag.To);
            drag.Advance(false, false, Tick, 1f, 1f);
        }
        Assert.Equal([PullStruggle.Way.Brake, PullStruggle.Way.Bolt, PullStruggle.Way.Tug, PullStruggle.Way.Brake], ways);
        for (int tick = 0; tick < 45; tick++)
        {
            drag.Advance(true, false, Tick, 1f, 1f);
            float all = drag.Share(PullStruggle.Way.Brake) + drag.Share(PullStruggle.Way.Bolt) + drag.Share(PullStruggle.Way.Tug);
            Assert.Equal(1f, all, 4);
        }
        Assert.Equal(PullStruggle.Way.Tug, drag.To);
    }

    [Theory]
    [InlineData(true)]
    [InlineData(false)]
    public void OnlyAWallFlattensHimAndHeSpringsBack(bool wall)
    {
        var drag = new PullStruggle();
        for (int tick = 0; tick < 15; tick++)
            drag.Advance(true, false, Tick, 1f, 0.75f);
        float most = 0f;
        for (int tick = 0; tick < 60; tick++)
        {
            drag.Advance(false, wall, Tick, 1f, 0.75f);
            most = MathF.Max(most, drag.Squash);
        }
        Assert.Equal(wall, most > 0.3f);
        Assert.True(most < 0.9f);
        Assert.Equal(0f, drag.Squash);
    }

    [Fact]
    public void HeLeansBackUnlessHauledDownward()
    {
        Assert.Equal(-0.5f, PullStruggle.Lean(0f, 0.5f), 5);
        foreach (float pitch in new[] { 0.3f, 0.7f, 1.5f })
            Assert.InRange(PullStruggle.Lean(pitch, 0.5f), -0.5f, -0.1f);
        // Upright, or the tongue runs through his lap.
        foreach (float pitch in new[] { -0.6f, -1f, -1.5f })
            Assert.InRange(PullStruggle.Lean(pitch, 0.5f), 0f, 0.75f);
    }
}
