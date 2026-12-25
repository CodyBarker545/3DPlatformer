using System;
using Godot;
using Xunit;

public class HatFlopTests
{
    private static readonly HatFlop.Settings Usual = new(1f, 1f, 0.15f, 0.42f);

    // Falls for a second, lands, then stands still.
    private static (float Highest, HatFlop Hat) Drop(float rate, float strength, float after = 1.5f)
    {
        var hat = new HatFlop();
        float step = 1f / rate, high = 40f, speed = 0f, highest = 0f;
        for (float time = 0f; time < 1f + after; time += step)
        {
            bool falling = time < 1f;
            speed = falling ? speed - 33f * step : 0f;
            high += speed * step;
            hat.Advance(new HatFlop.Motion(Quaternion.Identity, new Vector3(0f, high, 0f), Vector3.Zero, false, !falling), 0f, strength, Usual, step);
            highest = MathF.Max(highest, hat.Lift);
        }
        return (highest, hat);
    }

    [Fact]
    public void Falling_lifts_it_no_farther_than_the_strap()
    {
        Assert.InRange(Drop(60f, 1f).Highest, 0.08f, Usual.Reach);
        Assert.InRange(Drop(60f, 1.5f).Highest, 0.08f, Usual.Reach);
    }

    [Theory]
    [InlineData(15f)]
    [InlineData(30f)]
    [InlineData(144f)]
    public void The_frame_rate_hardly_changes_it(float rate) =>
        Assert.InRange(Drop(rate, 1f).Highest, Drop(60f, 1f).Highest - 0.02f, Drop(60f, 1f).Highest + 0.02f);

    [Fact]
    public void It_comes_to_a_complete_rest()
    {
        HatFlop hat = Drop(60f, 1f).Hat;
        Assert.True(hat.AtRest);
        Assert.Equal(Transform3D.Identity, hat.Seat());
    }

    [Fact]
    public void Off_means_nothing_moves() => Assert.Equal(0f, Drop(60f, 0f).Highest);

    [Fact]
    public void A_teleport_and_a_ride_do_not_stir_it()
    {
        var hat = new HatFlop();
        var ride = new Vector3(6f, 0f, 0f);
        Vector3 at = Vector3.Zero;
        for (int tick = 0; tick < 60; tick++)
        {
            at += tick == 30 ? new Vector3(50f, 9f, 0f) : ride / 60f;
            hat.Advance(new HatFlop.Motion(Quaternion.Identity, at, ride, false, true), 0f, 1f, Usual, 1f / 60f);
            Assert.True(hat.AtRest);
        }
    }

    [Fact]
    public void A_quick_turn_leaves_the_hat_behind()
    {
        var hat = new HatFlop();
        float yaw = 0f;
        for (int tick = 0; tick < 5; tick++, yaw += 0.2f)
            hat.Advance(new HatFlop.Motion(new Quaternion(Vector3.Up, yaw), Vector3.Zero, Vector3.Zero, false, false), 0f, 1f, Usual, 1f / 60f);
        Assert.True(hat.Tilt.Y < -0.1f);
    }

    [Fact]
    public void A_flat_hat_keeps_its_shape_and_a_bent_one_turns_up_its_brim()
    {
        Vector3 back = new(0f, 0.88f, -0.28f), crown = new(0f, 1.18f, 0f);
        Assert.Equal(back, default(HatBend).Move(back));
        Assert.True(new HatBend(1f, 0f, 0f, 0f, 0f).Move(back).Y > back.Y + 0.04f);
        Assert.Equal(crown, new HatBend(1f, 1f, 1f, 1f, 0f).Move(crown));
        Assert.True(new HatBend(0f, 0f, 0f, 0f, 1f).Move(crown).Y < crown.Y - 0.05f);
    }

    [Fact]
    public void The_strap_stops_the_thrown_hat_and_it_closes_again()
    {
        var flip = new HatFlip();
        float widest = 0f;
        for (int tick = 0; tick < 14; tick++)
        {
            flip.Throw(2.6f, 2.9f, 1f, 1f / 60f);
            widest = MathF.Max(widest, flip.Angle);
        }
        Assert.InRange(widest, 2.62f, 2.9f);
        float slap = 0f;
        for (int tick = 0; tick < 60; tick++)
        {
            flip.Throw(0f, 2.9f, 1f, 1f / 60f);
            slap = MathF.Max(slap, flip.Slap);
        }
        Assert.True(slap > 5f);
        Assert.Equal(0f, flip.Angle);
    }
}
