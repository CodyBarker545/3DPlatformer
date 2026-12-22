using Godot;
using Xunit;

public class TonguePoseTests
{
    private const float Tick = 1f / 60f;
    private static readonly TonguePose.Settings Settings = new(0.03f, 0.34f, 0.14f, 0.07f, 0.1f, 1.2f);

    private static void Run(TonguePose pose, int ticks, bool pulling, float distance = 10f)
    {
        for (int tick = 0; tick < ticks; tick++)
            pose.Advance(false, pulling, distance, Tick, Settings);
    }

    [Fact]
    public void ShotShowsOnItsFirstTickAndIsFullOnTheSecond()
    {
        var pose = new TonguePose();
        pose.Advance(true, false, 0f, Tick, Settings);
        Assert.True(pose.ShotWeight > 0.5f);
        Run(pose, 1, false);
        Assert.Equal(1f, pose.ShotWeight);
    }

    [Fact]
    public void ShotFadesOutByItsDuration()
    {
        var pose = new TonguePose();
        pose.Advance(true, false, 0f, Tick, Settings);
        Run(pose, 21, false);
        Assert.Equal(0f, pose.ShotWeight);
        Assert.Equal(0f, pose.PullWeight);
    }

    [Fact]
    public void AnotherShotRestartsTheReaction()
    {
        var pose = new TonguePose();
        pose.Advance(true, false, 0f, Tick, Settings);
        Run(pose, 15, false);
        pose.Advance(true, false, 0f, Tick, Settings);
        Assert.Equal(Tick, pose.ShotTime, 5);
    }

    [Fact]
    public void PullReplacesTheShot()
    {
        var pose = new TonguePose();
        pose.Advance(true, false, 0f, Tick, Settings);
        Run(pose, 2, false);
        Run(pose, 9, true);
        Assert.Equal(0f, pose.ShotWeight);
        Assert.Equal(1f, pose.PullWeight);
    }

    [Fact]
    public void PullIsGoneWhenTheBodyArrives()
    {
        var pose = new TonguePose();
        Run(pose, 10, true);
        Run(pose, 1, true, 0.6f);
        Assert.Equal(0.5f, pose.PullWeight, 3);
        Run(pose, 1, true, 0f);
        Assert.Equal(0f, pose.PullWeight);
        Run(pose, 1, false, 0f);
        Assert.Equal(0f, pose.PullWeight);
    }

    [Fact]
    public void ACutPullFadesFromWhatWasShown()
    {
        var pose = new TonguePose();
        Run(pose, 10, true);
        Run(pose, 1, true, 0.6f);
        Run(pose, 1, false);
        Assert.InRange(pose.PullWeight, 0.01f, 0.5f);
        Run(pose, 6, false);
        Assert.Equal(0f, pose.PullWeight);
    }

    [Theory]
    [InlineData(0f, 0f, 0f)]
    [InlineData(60f, 0f, 0f)]
    [InlineData(100f, 0f, 35f)]
    [InlineData(-180f, 30f, -115f)]
    [InlineData(180f, 90f, 0f)]
    public void BodyTurnsOnlyPastWhatTheHeadCanReach(float yaw, float pitch, float expected)
    {
        float turn = Mathf.Abs(Mathf.RadToDeg(TonguePose.BodyYaw(Aim(yaw, pitch), Mathf.DegToRad(65f))));
        Assert.Equal(Mathf.Abs(expected), turn, 1);
    }

    [Theory]
    [InlineData(0f, 0f)]
    [InlineData(40f, 85f)]
    [InlineData(65f, -80f)]
    [InlineData(180f, 0f)]
    public void HeadTurnEndsExactlyOnTheTarget(float yaw, float pitch)
    {
        Vector3 aim = Aim(yaw, pitch);
        Assert.True((TonguePose.ShortestTurn(aim) * Vector3.Back).DistanceTo(aim) < 0.001f);
    }

    [Theory]
    [InlineData(20f, 60f, 60f)]
    [InlineData(20f, -30f, -30f)]
    [InlineData(20f, -70f, -35f)]
    [InlineData(0f, -90f, -35f)]
    public void LooksDownOnlySoFar(float yaw, float pitch, float expected)
    {
        Vector3 limited = TonguePose.LimitDown(Aim(yaw, pitch), Mathf.DegToRad(35f));
        Assert.Equal(1f, limited.Length(), 3);
        Assert.Equal(expected, Mathf.RadToDeg(Mathf.Asin(limited.Y)), 1);
    }

    private static Vector3 Aim(float yaw, float pitch)
    {
        float y = Mathf.DegToRad(yaw), p = Mathf.DegToRad(pitch);
        return new Vector3(Mathf.Sin(y) * Mathf.Cos(p), Mathf.Sin(p), Mathf.Cos(y) * Mathf.Cos(p));
    }

    [Fact]
    public void LeanFollowsTheTargetPitch()
    {
        float quarter = MathF.PI / 2f;
        Assert.Equal(0f, TonguePose.Lean(quarter, 0.65f, 1.4f), 5);
        Assert.Equal(quarter * 0.65f, TonguePose.Lean(0f, 0.65f, 1.4f), 5);
        Assert.Equal(1.4f, TonguePose.Lean(-quarter, 0.65f, 1.4f), 5);
    }
}
