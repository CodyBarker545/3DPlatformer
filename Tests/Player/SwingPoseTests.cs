using Godot;
using Xunit;

public class SwingPoseTests
{
    private const float Tick = 1f / 60f;
    private static readonly SwingPose.Settings Settings = new(0.05f, 0.08f, 36f, 0.3f, 0.07f, 0.22f, 0.26f, 3.5f);

    // A real pendulum, so angle and speed belong together. Returns the pose after this many seconds from -angle.
    private static SwingPose Swing(float seconds, float from = -55f)
    {
        var pose = new SwingPose();
        float angle = Mathf.DegToRad(from), turn = 0f;
        for (float time = 0f; time < seconds; time += Tick)
        {
            turn -= 28f / 6.5f * Mathf.Sin(angle) * Tick;
            angle += turn * Tick;
            pose.Advance(true, false, Mathf.RadToDeg(angle), turn * 6.5f, 0f, Tick, Settings);
        }
        return pose;
    }

    [Fact]
    public void LegsStreamBehindThenFloatAhead()
    {
        Assert.True(Swing(0.5f).Legs < -0.6f); // On the way down.
        Assert.True(Swing(1.45f).Legs > 0.6f); // Up the far side.
        Assert.True(Swing(3f).Legs < 0f); // Back where he began.
    }

    [Fact]
    public void LegsNeverSwingFurtherThanTheirLimit()
    {
        for (float time = 0.1f; time < 6f; time += 0.1f)
            Assert.InRange(Swing(time, -80f).Legs, -1.25f, 1.25f);
    }

    [Fact]
    public void TheCatchStretchesHimForAMomentOnly()
    {
        Assert.True(Swing(0.06f).Catch > 0.9f); // It is held for 0.07 seconds.
        Assert.InRange(Swing(0.1f).Stretch, 0.1f, 0.3f);
        Assert.Equal(0f, Swing(0.4f).Catch);
        Assert.InRange(Swing(0.6f).Stretch, -0.05f, 0.08f);
    }

    [Fact]
    public void AWeakLeapStillShowsTheStarThenTucksAndHandsOver()
    {
        SwingPose pose = Swing(1f);
        float rise = 1f, full = 0f;
        int ticks = 0;
        for (; ticks < 120 && (ticks < 5 || pose.LeapWeight > 0f); ticks++)
        {
            pose.Advance(false, true, 0f, 0f, rise -= 0.5f, Tick, Settings);
            full = Mathf.Max(full, pose.LeapWeight);
        }
        Assert.Equal(1f, full);
        Assert.InRange(ticks * Tick, 0.35f, 0.75f);
        Assert.Equal(0f, pose.Weight);
        Assert.Equal(0f, pose.Stretch, 2);
    }

    [Fact]
    public void HeHangsInTheStarWhileHeShootsUp()
    {
        SwingPose pose = Swing(1f);
        for (int i = 0; i < 60; i++)
            pose.Advance(false, true, 0f, 0f, 10f, Tick, Settings);
        Assert.Equal(1f, pose.LeapWeight);
        Assert.Equal(SwingPose.StarEnds, pose.LeapTime);
    }

    [Fact]
    public void AnythingElseEndsTheLeapQuickly()
    {
        SwingPose pose = Swing(1f);
        for (int i = 0; i < 10; i++)
            pose.Advance(false, true, 0f, 0f, 10f, Tick, Settings);
        for (int i = 0; i < 6; i++)
            pose.Advance(false, false, 0f, 0f, 0f, Tick, Settings);
        Assert.Equal(0f, pose.LeapWeight);
    }

    [Fact]
    public void HighUpHisBodyDroopsUnderTheTongue()
    {
        Assert.Equal(27f, Mathf.RadToDeg(SwingPose.Lean(Mathf.DegToRad(30f), 0.9f, 0.85f)), 2);
        Assert.InRange(Mathf.RadToDeg(SwingPose.Lean(Mathf.DegToRad(80f), 0.9f, 0.85f)), 36f, 50f);
    }

    [Fact]
    public void TheHatIsOpenWithinThreeTicksAndShutsAgain()
    {
        var hat = new HatFlip();
        for (int i = 0; i < 3; i++)
            hat.Advance(2f, Tick);
        Assert.True(hat.Angle > 1.2f);
        for (int i = 0; i < 20; i++)
        {
            hat.Advance(2f, Tick);
            Assert.True(hat.Angle < 2.5f);
        }
        for (int i = 0; i < 45; i++)
        {
            hat.Advance(0f, Tick);
            Assert.True(hat.Angle >= 0f);
        }
        Assert.Equal(0f, hat.Angle);
    }
}
