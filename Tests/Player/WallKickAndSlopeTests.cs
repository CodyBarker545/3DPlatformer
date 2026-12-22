using Godot;
using Xunit;
using static PlayerMovement;

public class WallKickAndSlopeTests
{
    private static readonly Settings Tuning = new(
        10, 55, 65, 10, 24, 55, 12, 4, 0.75f, 60, 17, 5.8f, 60, 35, 0.75f);
    private const float Tick = 1f / 60;
    private static readonly Vector3 Out = Vector3.Left;

    private static Vector3 Air(PlayerMovement motor, Vector3 velocity, Vector3 wish) =>
        motor.Step(velocity, wish, false, false, false, Tick, Tuning);

    private static Vector3 LongJump(Vector3 floorNormal, Settings settings)
    {
        var motor = new PlayerMovement();
        Vector3 velocity = motor.Step(Vector3.Forward * 10, Vector3.Forward, true, true, false, Tick, settings);
        return motor.Step(velocity, Vector3.Forward, true, true, true, Tick, settings, floorNormal: floorNormal);
    }

    private static Vector3 Uphill(float degrees) =>
        new(0, Mathf.Cos(Mathf.DegToRad(degrees)), Mathf.Sin(Mathf.DegToRad(degrees)));

    [Fact]
    public void ReturnToKickedWall_IsWeakAfterStopping()
    {
        var motor = new PlayerMovement();
        motor.BeginWallKick(Out);
        Vector3 velocity = Air(motor, Vector3.Zero, -Out);
        Assert.Equal(Tuning.WallReturnAcceleration * Tick, velocity.X, 4);
    }

    [Fact]
    public void BrakingAfterKick_StopsAtZeroBeforeTheReturnBegins()
    {
        var motor = new PlayerMovement();
        motor.BeginWallKick(Out);
        Vector3 velocity = Air(motor, Out * 0.5f, -Out);
        Assert.Equal(0f, velocity.X, 4);
    }

    [Fact]
    public void SteeringAlongOrAwayFromKickedWall_IsNormal()
    {
        var kicked = new PlayerMovement();
        kicked.BeginWallKick(Out);
        var free = new PlayerMovement();
        foreach (Vector3 wish in new[] { Vector3.Forward, Vector3.Back, Out })
            Assert.Equal(Air(free, Out * 5, wish), Air(kicked, Out * 5, wish));
    }

    [Fact]
    public void LandingLedgeOrPull_EndsTheWeakReturn()
    {
        var motor = new PlayerMovement();
        motor.BeginWallKick(Out);
        motor.UpdateFloorContact(true);
        Assert.False(motor.IsLeavingWall);
        motor.BeginWallKick(Out);
        motor.SetLedgeState(MovementState.LedgeCatch);
        Assert.False(motor.IsLeavingWall);
        motor.BeginWallKick(Out);
        motor.ResetAirborneMovement();
        Assert.False(motor.IsLeavingWall);
    }

    [Fact]
    public void LongJump_OnFlatAndDownhill_IsUnchanged()
    {
        var expected = new Vector3(0, 5.8f, -17);
        Assert.Equal(expected, LongJump(default, Tuning));
        Assert.Equal(expected, LongJump(Vector3.Up, Tuning));
        Assert.Equal(expected, LongJump(Uphill(-20), Tuning));
    }

    [Theory]
    [InlineData(10)]
    [InlineData(20)]
    [InlineData(30)]
    [InlineData(44)]
    public void LongJump_Uphill_LeavesTheSlopeAtTheFlatLaunchSpeed(float degrees)
    {
        Vector3 launch = LongJump(Uphill(degrees), Tuning);
        float slopeRise = -launch.Z * Mathf.Tan(Mathf.DegToRad(degrees));
        Assert.Equal(Tuning.LongJumpVerticalVelocity, launch.Y - slopeRise, 3);
        Assert.InRange(launch.Y, 5.8f, 5.8f + Tuning.LongJumpSlopeLiftLimit + 0.001f);
    }

    [Fact]
    public void LongJump_WithoutSlopeLift_LaunchesLevel() =>
        Assert.Equal(new Vector3(0, 5.8f, -17), LongJump(Uphill(20), Tuning with { LongJumpSlopeLift = 0 }));

    [Fact]
    public void GroundedStep_DropsLeftoverUpwardSpeed()
    {
        var motor = new PlayerMovement();
        Vector3 velocity = motor.Step(new Vector3(0, 5.8f, -17), Vector3.Forward, true, true, false, Tick, Tuning);
        Assert.Equal(0f, velocity.Y);
        Assert.Equal(-17f, velocity.Z);
    }
}
