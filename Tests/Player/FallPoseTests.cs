using Xunit;

public class FallPoseTests
{
    private const float Tick = 1f / 60f;

    // Falls for real, so the drop and the time belong together.
    private static FallPose Drop(float metres)
    {
        var pose = new FallPose();
        float speed = 0f;
        while (pose.Dropped < metres)
        {
            speed = System.MathF.Max(speed - 30f * Tick, -35f);
            pose.Advance(true, speed, Tick, 6f, 18f);
        }
        return pose;
    }

    [Fact]
    public void AnOrdinaryJumpNeverPanics() => Assert.Equal(0f, Drop(4f).Panic);

    [Fact]
    public void HePanicsMoreTheFurtherHeFalls()
    {
        Assert.InRange(Drop(9f).Panic, 0.05f, 0.5f);
        Assert.InRange(Drop(14f).Panic, 0.5f, 0.95f);
        Assert.Equal(1f, Drop(19f).Panic);
        Assert.Equal(1f, Drop(9f).Paddle);
    }

    [Theory]
    [InlineData(false, -10f)] // Landed, hanging, sliding down a wall or pulled by the tongue.
    [InlineData(true, 4f)] // Bounced back up.
    public void HeCalmsDownAtOnce(bool falling, float speed)
    {
        FallPose pose = Drop(19f);
        pose.Advance(falling, speed, Tick, 6f, 18f);
        Assert.Equal((0f, 0f, 0f), (pose.Dropped, pose.Paddle, pose.Panic));
    }
}
