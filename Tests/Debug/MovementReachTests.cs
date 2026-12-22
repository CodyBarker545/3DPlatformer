using Godot;
using Xunit;
using static MovementReach;

/// <summary>Expected values were measured by driving the real player in Godot on 21 December 2026.</summary>
public class MovementReachTests
{
    private static readonly PlayerMovement.Settings Settings = new(
        10f, 55f, 65f, 10f, 24f, 55f, 12f, 4f, 0.75f, 60f, 17f, 5.8f, 60f, 35f, 0.75f);
    private static readonly MovementReach.WallKick Kick = new(12.5f, 9f, 0.15f);

    [Theory]
    [InlineData(Launch.Jump, 2.17f, 7.89f, 10.00f)]
    [InlineData(Launch.LongJump, 0.98f, 10.42f, 10.44f)]
    [InlineData(Launch.WallKick, 3.36f, 9.58f, 11.97f)]
    public void MatchesMeasuredArcs(Launch launch, float height, float distance, float withDash)
    {
        Arc arc = Predict(launch, Settings, Kick, 35f);
        Assert.InRange(arc.Height, height - 0.1f, height + 0.1f);
        Assert.InRange(arc.Distance, distance - 0.1f, distance + 0.1f);
        float dash = BestDashDistance(launch, Settings, Kick, 35f);
        Assert.InRange(dash, withDash - 0.15f, withDash + 0.15f);
    }

    [Theory]
    [InlineData(Launch.Jump, 5.42f)]
    [InlineData(Launch.LongJump, 8.90f)]
    [InlineData(Launch.WallKick, 5.10f)]
    public void TongueStartsFromTheMeasuredMouth(Launch launch, float mouth) =>
        Assert.InRange(TongueReach(Predict(launch, Settings, Kick, 35f), 0.5f, 10f), mouth + 9.85f, mouth + 10.15f);

    [Fact]
    public void NoGravityStillEnds() =>
        Assert.True(float.IsFinite(Predict(Launch.Jump, Settings with { Gravity = 0f }, Kick, 35f).Distance));
}
