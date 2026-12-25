using Godot;

public class TongueSwingTests
{
    private const float Tick = 1f / 60;
    private static readonly TongueSwing.Settings Tuning = new(28, 55, 30, 80, 19, 0.07f, 2, 6, 2, 12);
    private static readonly Vector3 Way = Vector3.Forward; // -Z

    private static Vector3 At(float degrees, float length) => new(0, -Mathf.Cos(Mathf.DegToRad(degrees)) * length,
        -Mathf.Sin(Mathf.DegToRad(degrees)) * length); // Positive is ahead.

    private static TongueSwing Start(float degrees, float length, Vector3 velocity)
    {
        var swing = new TongueSwing();
        swing.Begin(At(degrees, length), velocity, Way);
        return swing;
    }

    private static float Ahead(TongueSwing swing) => -swing.Offset.Z;

    [Theory]
    [InlineData(-10, 5)]   // Rising jump toward it.
    [InlineData(-10, -8)]  // Falling past.
    [InlineData(-17, 5.8)] // Long jump.
    public void Catch_KeepsAllHisSpeed(float forward, float up)
    {
        var velocity = new Vector3(0, up, forward);
        TongueSwing swing = Start(-40, 6, velocity);
        Assert.Equal(velocity.Length(), swing.Velocity.Length(), 3);
        for (int i = 0; i < 12; i++)
        {
            swing.Step(Tick, float.PositiveInfinity, float.PositiveInfinity, Tuning);
            Assert.True(swing.Velocity.Length() >= velocity.Length() - 0.1f, $"tick {i}: {swing.Velocity.Length()}");
        }
    }

    [Fact]
    public void Catch_TurnsHimWithoutAJerk()
    {
        TongueSwing swing = Start(-45, 6, new Vector3(0, 5, -10));
        Vector3 place = swing.Offset, velocity = swing.Velocity;
        for (int i = 0; i < 20; i++)
        {
            swing.Step(Tick, float.PositiveInfinity, float.PositiveInfinity, Tuning);
            Assert.True(swing.Offset.DistanceTo(place) < 0.35f);
            Assert.True(swing.Velocity.DistanceTo(velocity) < 3.5f, $"tick {i}: {swing.Velocity.DistanceTo(velocity)}");
            (place, velocity) = (swing.Offset, swing.Velocity);
        }
    }

    [Fact]
    public void LeapingUpAtTheNextHook_StillGoesForward()
    {
        TongueSwing swing = Start(-68, 7, new Vector3(0, 9, -12));
        for (int i = 0; i < 45; i++)
            swing.Step(Tick, float.PositiveInfinity, float.PositiveInfinity, Tuning);
        Assert.InRange(swing.Angle, 0, 75);
        Assert.True(Ahead(swing) > 0f, $"still behind at {swing.Offset}");
    }

    [Fact]
    public void NeverSlowsInTheBottomHalfOnTheWayDown()
    {
        TongueSwing swing = Start(-50, 6, new Vector3(0, 0, -10));
        float speed = swing.Velocity.Length();
        while (Ahead(swing) < 0)
        {
            swing.Step(Tick, float.PositiveInfinity, float.PositiveInfinity, Tuning);
            Assert.True(swing.Velocity.Length() >= speed - 0.05f || Ahead(swing) >= 0);
            speed = swing.Velocity.Length();
        }
    }

    [Theory]
    [InlineData(0, 6)]
    [InlineData(-25, 6)]
    [InlineData(-50, 7.5)]
    [InlineData(-30, 3)]
    public void FromStandstill_CrossesAndKeepsSwinging(float degrees, float length)
    {
        TongueSwing swing = Start(degrees, length, Vector3.Zero);
        float late = 0f, back = 0f;
        for (int i = 0; i < 60 * 20; i++)
        {
            swing.Step(Tick, float.PositiveInfinity, float.PositiveInfinity, Tuning);
            Assert.InRange(swing.Angle, 0, Tuning.MaximumAngle + 3);
            if (i < 60 * 10)
                continue;
            late = Mathf.Max(late, Mathf.Sign(Ahead(swing)) * swing.Angle);
            back = Mathf.Min(back, Mathf.Sign(Ahead(swing)) * swing.Angle);
        }
        Assert.InRange(late, 45, 65);
        Assert.InRange(back, -65, -45);
    }

    [Theory]
    [InlineData(3)]
    [InlineData(7)]
    public void FastEntry_NeverGoesOverTheTop(float length)
    {
        TongueSwing swing = Start(-30, length, new Vector3(0, 6, -17));
        for (int i = 0; i < 600; i++)
        {
            swing.Step(Tick, float.PositiveInfinity, float.PositiveInfinity, Tuning);
            Assert.InRange(swing.Angle, 0, 88);
        }
    }

    [Fact]
    public void SidewaysWobble_SettlesIntoAFlatArc()
    {
        var swing = new TongueSwing();
        swing.Begin(At(-35, 6) + Vector3.Right * 2f, new Vector3(0, 0, -10), Way);
        for (int i = 0; i < 180; i++)
            swing.Step(Tick, float.PositiveInfinity, float.PositiveInfinity, Tuning);
        Assert.True(Mathf.Abs(swing.Offset.X) < 0.5f, swing.Offset.ToString());
    }

    [Fact]
    public void LowHook_LiftsHimClearOfTheFloor()
    {
        TongueSwing swing = Start(-40, 7, new Vector3(0, 0, -10));
        for (int i = 0; i < 90; i++)
            swing.Step(Tick, 5, float.PositiveInfinity, Tuning);
        Assert.InRange(swing.Offset.Length(), 4.9f, 5.1f);
    }

    [Fact]
    public void ShotFromCloseBy_LetsOutAndGainsSpeed()
    {
        TongueSwing shortOne = Start(-40, 3, new Vector3(0, 0, -11)), longOne = Start(-40, 3, new Vector3(0, 0, -11));
        float fastShort = 0f, fastLong = 0f;
        for (int i = 0; i < 40; i++)
        {
            shortOne.Step(Tick, float.PositiveInfinity, float.PositiveInfinity, Tuning);
            longOne.Step(Tick, float.PositiveInfinity, float.PositiveInfinity, Tuning with { Length = 6.5f });
            fastShort = Mathf.Max(fastShort, shortOne.Velocity.Length());
            fastLong = Mathf.Max(fastLong, longOne.Velocity.Length());
        }
        Assert.InRange(shortOne.Offset.Length(), 2.3f, 3.3f);
        Assert.InRange(longOne.Offset.Length(), 6.2f, 6.7f);
        Assert.True(fastLong > fastShort + 2f, $"{fastShort} against {fastLong}");
    }

    [Fact]
    public void LettingOut_NeverPutsHimOnTheFloor()
    {
        TongueSwing swing = Start(-20, 3, Vector3.Zero);
        float lowest = swing.Offset.Y - 1f;
        for (int i = 0; i < 90; i++)
        {
            swing.Step(Tick, -lowest, swing.Offset.Y - lowest, Tuning with { Length = 6.5f });
            Assert.True(swing.Offset.Y > lowest - 0.1f, swing.Offset.ToString());
        }
    }

    [Fact]
    public void AWall_StopsTheTongueLettingOut()
    {
        TongueSwing swing = Start(10, 4, new Vector3(0, 0, -10));
        swing.Bounce(Vector3.Back, 0.35f);
        for (int i = 0; i < 60; i++)
            swing.Step(Tick, float.PositiveInfinity, float.PositiveInfinity, Tuning with { Length = 6.5f });
        Assert.InRange(swing.Offset.Length(), 3.3f, 4.6f);
    }

    [Fact]
    public void Wall_ThrowsHimBackALittle()
    {
        TongueSwing swing = Start(10, 6, new Vector3(0, 0, -10));
        swing.Bounce(Vector3.Back, 0.35f);
        Assert.InRange(swing.Velocity.Z, 2f, 4f);
        swing.Bounce(Vector3.Back, 0.35f); // Already leaving.
        Assert.InRange(swing.Velocity.Z, 2f, 4f);
    }

    [Fact]
    public void LettingGo_KeepsHisSpeedAndAlwaysRises()
    {
        Assert.Equal(new Vector3(0, 9, -11), TongueSwing.LetGo(new Vector3(0, 6, -11), 3, 6));
        Assert.Equal(new Vector3(0, 6, -11), TongueSwing.LetGo(new Vector3(0, -8, -11), 3, 6));
    }

    private static readonly PlayerMovement.Settings Ground = new(
        10, 55, 65, 10, 24, 55, 12, 4, 0.75f, 60, 17, 5.8f, 60, 35, 0.75f);

    [Fact]
    public void Flight_FadesSlowlyUntilHeLands()
    {
        var motor = new PlayerMovement();
        motor.BeginFlight();
        Vector3 velocity = Way * 15;
        for (int i = 0; i < 30; i++)
            velocity = motor.Step(velocity, Way, false, false, false, Tick, Ground);
        Assert.Equal(13.5f, -velocity.Z, 1);
        // Pulling back brakes as in any jump.
        Vector3 braked = motor.Step(velocity, -Way, false, false, false, Tick, Ground);
        Assert.Equal(55f * Tick, velocity.DistanceTo(braked with { Y = velocity.Y }), 2);

        motor.UpdateFloorContact(true);
        velocity = motor.Step(Way * 15, Way, false, false, false, Tick, Ground);
        Assert.Equal(15 - 55 * Tick, -velocity.Z, 2);
    }
}
