using System;
using Godot;
using Xunit;

public class WoolSwingTests
{
    private static readonly WoolSwing.Settings Usual = new(1f, 1f);

    private static WoolSwing.Motion His(Vector3 at, float yaw = 0f, Vector3 carried = default, bool standing = false, float pressed = 0f)
    {
        var part = new WoolSwing.Part(new Quaternion(Vector3.Up, yaw), at);
        return new(part, part, part, carried, standing, false, 0f, pressed);
    }

    private static float Of(WoolSwing wool, SweaterBend.Shape shape) => wool.Shape[(int)shape];

    // Falls for a second, lands, then stands still.
    private static (float Fullest, WoolSwing Wool) Drop(float rate, float strength, float pressed = 0f)
    {
        var wool = new WoolSwing();
        float step = 1f / rate, high = 40f, speed = 0f, fullest = 0f;
        for (float time = 0f; time < 3.5f; time += step)
        {
            bool falling = time < 1f;
            speed = falling ? speed - 33f * step : 0f;
            high += speed * step;
            wool.Advance(His(new Vector3(0f, high, 0f), standing: !falling, pressed: pressed), strength, Usual, step);
            if (falling)
                fullest = MathF.Max(fullest, Of(wool, SweaterBend.Shape.Billow));
        }
        return (fullest, wool);
    }

    [Fact]
    public void Falling_fills_it_but_never_past_its_limit()
    {
        Assert.InRange(Drop(60f, 1f).Fullest, 0.4f, 0.85f);
        Assert.InRange(Drop(60f, 1.5f).Fullest, 0.4f, 0.85f);
    }

    [Fact]
    public void It_stays_flat_under_the_thrown_back_hat() =>
        Assert.True(Drop(60f, 1f, 1f).Fullest < 0.4f * Drop(60f, 1f).Fullest);

    [Theory]
    [InlineData(15f)]
    [InlineData(30f)]
    [InlineData(144f)]
    public void The_frame_rate_hardly_changes_it(float rate) =>
        Assert.InRange(Drop(rate, 1f).Fullest, Drop(60f, 1f).Fullest - 0.05f, Drop(60f, 1f).Fullest + 0.05f);

    [Fact]
    public void It_comes_to_a_complete_rest() => Assert.True(Drop(60f, 1f).Wool.AtRest);

    [Fact]
    public void Off_means_nothing_moves() => Assert.Equal(0f, Drop(60f, 0f).Fullest);

    [Fact]
    public void A_teleport_and_a_ride_do_not_stir_it()
    {
        var wool = new WoolSwing();
        var ride = new Vector3(6f, 0f, 0f);
        Vector3 at = Vector3.Zero;
        for (int tick = 0; tick < 60; tick++)
        {
            at += tick == 30 ? new Vector3(50f, 9f, 0f) : ride / 60f;
            wool.Advance(His(at, carried: ride, standing: true), 1f, Usual, 1f / 60f);
            Assert.True(wool.AtRest);
        }
    }

    [Fact]
    public void A_quick_turn_leaves_the_hem_behind()
    {
        var wool = new WoolSwing();
        for (int tick = 0; tick < 5; tick++)
            wool.Advance(His(Vector3.Zero, tick * 0.2f), 1f, Usual, 1f / 60f);
        Assert.True(Of(wool, SweaterBend.Shape.Twist) < -0.2f);
    }

    [Fact]
    public void Only_the_loose_part_of_the_knit_moves()
    {
        for (int shape = 0; shape < SweaterBend.Count; shape++)
        {
            var collar = new Vector3(0.08f, 0.75f, 0.02f);
            Assert.True(SweaterBend.Move((SweaterBend.Shape)shape, collar, 0f).DistanceTo(collar) < 0.00001f);
        }
        var hem = new Vector3(0f, 0.36f, -0.24f);
        Assert.True(SweaterBend.Move(SweaterBend.Shape.HemBack, hem, 0f).Z < hem.Z - 0.08f);
    }
}
