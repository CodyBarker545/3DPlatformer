using Godot;

public class TongueSwingTests
{
    private const float Tick = 1f / 60;
    private static readonly TongueSwing.Settings Tuning = new(
        Gravity: 28, Pump: 14, Brake: 10, TurnSpeed: 60, MaximumAngle: 80, MaximumSpeed: 19, CatchTime: 0.12f, CatchTurn: 360,
        Straighten: 4, TuckSpeed: 6, Length: 2, LetOutSpeed: 12, Shortest: 2.5f, Longest: 8.5f, ReelIn: 5, ReelOut: 6, ReelWeight: 0.35f);
    private static readonly Vector3 Way = Vector3.Forward; // -Z

    private static Vector3 At(float degrees, float length) => new(0, -Mathf.Cos(Mathf.DegToRad(degrees)) * length,
        -Mathf.Sin(Mathf.DegToRad(degrees)) * length); // Positive is ahead.

    private static TongueSwing Start(float degrees, float length, Vector3 velocity, TongueSwing.Settings? tuning = null)
    {
        var swing = new TongueSwing();
        swing.Begin(At(degrees, length), velocity, Way, tuning ?? Tuning);
        return swing;
    }

    private static float Ahead(TongueSwing swing) => -swing.Offset.Z;

    // Speed and height together: he trades one for the other, as in any jump, but the tongue takes nothing.
    private static float Energy(TongueSwing swing) => swing.Velocity.LengthSquared() * 0.5f + Tuning.Gravity * swing.Offset.Y;

    private static void Advance(TongueSwing swing, int ticks, Vector3 wish = default, float reel = 0, TongueSwing.Settings? tuning = null)
    {
        for (int i = 0; i < ticks; i++)
            swing.Step(Tick, float.PositiveInfinity, float.PositiveInfinity, wish, reel, tuning ?? Tuning);
    }

    [Theory]
    [InlineData(-10, 5)]   // Rising jump toward it.
    [InlineData(-10, -8)]  // Falling past.
    [InlineData(-17, 5.8)] // Long jump.
    public void Catch_KeepsAllHisSpeed(float forward, float up)
    {
        var velocity = new Vector3(0, up, forward);
        TongueSwing swing = Start(-40, 6, velocity);
        Assert.Equal(velocity.Length(), swing.Velocity.Length(), 3);
        float energy = Energy(swing);
        for (int i = 0; i < 12; i++)
        {
            Advance(swing, 1);
            Assert.True(Energy(swing) >= energy * (energy > 0 ? 0.97f : 1.03f), $"tick {i}: {Energy(swing)}, was {energy}");
        }
    }

    // Every way to meet a hook. The old rules threw him round by up to 137 degrees, stopped him level with the hook,
    // and gave a shot from close by 12 m/s away from the hook in a single tick.
    [Theory]
    [InlineData(0, -4, 4.5, 0, 3, -10)]   // A running jump.
    [InlineData(0, -4, 5, 0, 9, -10)]     // Rising.
    [InlineData(0, -2.5, 6, 0, 9, -12)]   // Off the last hook.
    [InlineData(0, -4, 4, 0, -12, 1.5)]   // Falling and drifting off.
    [InlineData(0, -5, 0, 0, -14, 0)]     // Straight down under it.
    [InlineData(0, -6, 0, 0, 9, 0)]       // Straight up under it.
    [InlineData(0, -4, -4, 0, -10, -8)]   // Past it and falling.
    [InlineData(0, -3, 5, 0, 0, 8)]       // Moving away.
    [InlineData(0, 0.3, 6, 0, 0, -10)]    // Level with it.
    [InlineData(0, 3, 4, 0, 0, -10)]      // Over it, and down onto it.
    [InlineData(0, 4, 3, 0, -12, -3)]     // Dropping past it from above.
    [InlineData(4, -4, 0, 0, 0, -10)]     // Beside it.
    [InlineData(3, -4, 3, 7, 0, -7)]      // On the diagonal.
    [InlineData(0, -1.7, 1.2, 0, 0, -10)] // 2 m away.
    [InlineData(0, -2.5, 1.8, 0, 0, -10)] // 3 m away.
    public void Catch_NeverYanksHim(float x, float y, float z, float vx, float vy, float vz)
    {
        TongueSwing.Settings real = Tuning with { Length = 6.5f };
        var swing = new TongueSwing();
        var before = new Vector3(vx, vy, vz);
        swing.Begin(new Vector3(x, y, z), before, Way, real);
        Vector3 place = swing.Offset, last = before;
        for (int i = 0; i < 30; i++)
        {
            Advance(swing, 1, tuning: real);
            Vector3 moved = (swing.Offset - place) / Tick;
            Assert.True(moved.DistanceTo(last) < 5f, $"tick {i}: {last} became {moved}");
            Assert.True(moved.DistanceTo(swing.Velocity) < 4f, $"tick {i}: moves {moved}, says {swing.Velocity}");
            if (i == 2)
                Assert.True(Mathf.RadToDeg(before.AngleTo(moved)) < 40f, $"thrown round from {before} to {moved}");
            (place, last) = (swing.Offset, moved);
        }
    }

    [Theory]
    [InlineData(-85)]
    [InlineData(-92)]
    public void LevelWithTheHook_StillSwingsDownAndAcross(float degrees)
    {
        TongueSwing swing = Start(degrees, 5.5f, Way * 10);
        float slowest = float.PositiveInfinity;
        for (int i = 0; i < 90 && Ahead(swing) < 0; i++)
        {
            Advance(swing, 1);
            slowest = Mathf.Min(slowest, swing.Velocity.Length());
        }
        Assert.True(Ahead(swing) >= 0f && slowest > 9f, $"at {swing.Offset}, slowest {slowest}");
    }

    [Theory]
    [InlineData(0, -14)] // Dropping onto the tongue.
    [InlineData(0, 0)]
    public void StraightUnderTheHook_NothingPushesHimSideways(float forward, float up)
    {
        TongueSwing swing = Start(0, 5, new Vector3(0, up, forward));
        Advance(swing, 300);
        Assert.InRange(swing.Angle, 0, 1);
        Assert.InRange(swing.Velocity.Length(), 0, 0.3f);
    }

    [Fact]
    public void ArrivingBesideIt_SwingsTheWayHeFlew()
    {
        var swing = new TongueSwing();
        swing.Begin(new Vector3(3, -4, 3), Way * 10, Vector3.Right, Tuning);
        Assert.Equal(1f, swing.Heading.Dot(Way), 3);
        Advance(swing, 300);
        Assert.True(Mathf.Abs(swing.Offset.X) < 0.6f, swing.Offset.ToString());
    }

    [Fact]
    public void Catch_TurnsHimWithoutAJerk()
    {
        TongueSwing swing = Start(-45, 6, new Vector3(0, 5, -10));
        Vector3 place = swing.Offset, velocity = swing.Velocity;
        for (int i = 0; i < 20; i++)
        {
            swing.Step(Tick, float.PositiveInfinity, float.PositiveInfinity, Vector3.Zero, 0, Tuning);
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
            swing.Step(Tick, float.PositiveInfinity, float.PositiveInfinity, Vector3.Zero, 0, Tuning);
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
            swing.Step(Tick, float.PositiveInfinity, float.PositiveInfinity, Vector3.Zero, 0, Tuning);
            Assert.True(swing.Velocity.Length() >= speed - 0.05f || Ahead(swing) >= 0);
            speed = swing.Velocity.Length();
        }
    }

    private static float Reach(TongueSwing swing, int ticks, Vector3 wish = default)
    {
        float most = 0f;
        for (int i = 0; i < ticks; i++)
        {
            Advance(swing, 1, wish);
            Assert.InRange(swing.Angle, 0, Tuning.MaximumAngle + 5);
            most = Mathf.Max(most, swing.Angle);
        }
        return most;
    }

    [Theory]
    [InlineData(-25, 6)]
    [InlineData(-50, 7.5)]
    [InlineData(-30, 3)]
    public void WithNoSteering_ASwingNeitherGrowsNorDies(float degrees, float length)
    {
        TongueSwing swing = Start(degrees, length, Vector3.Zero);
        Advance(swing, 60 * 15);
        Assert.InRange(Reach(swing, 300), -degrees - 3, -degrees + 2);
    }

    [Fact]
    public void SteeringForward_BuildsUpASwingFromNothing()
    {
        TongueSwing swing = Start(0, 6.5f, Vector3.Zero);
        Assert.InRange(Reach(swing, 90, Way), 35, 65);
        Assert.InRange(Reach(swing, 60 * 12, Way), 65, 83);
    }

    [Fact]
    public void SteeringAlongHisMotion_SpeedsHimUp_AndAgainstItSlowsAndReversesHim()
    {
        float free = Across(Vector3.Zero), with = Across(Way), against = Across(-Way);
        Assert.True(with > free + 2f && against < free - 1.5f, $"{against}, {free}, {with}");

        // Held on, it stops him this side of where he would have turned, and sends him back.
        TongueSwing braked = Start(0, 6.5f, Way * 10), alone = Start(0, 6.5f, Way * 10);
        Assert.True(Reach(braked, 60, -Way) < Reach(alone, 60) - 8f);
        Assert.True(braked.Velocity.Z > 3f, braked.Velocity.ToString());

        static float Across(Vector3 wish)
        {
            TongueSwing swing = Start(-45, 6.5f, Vector3.Zero);
            while (Ahead(swing) < 0f)
                Advance(swing, 1, wish);
            return swing.Velocity.Length();
        }
    }

    [Fact]
    public void SteeringSideways_BendsTheSwingWithoutAJumpOrLostSpeed()
    {
        TongueSwing swing = Start(-60, 6.5f, Vector3.Zero), alone = Start(-60, 6.5f, Vector3.Zero);
        Vector3 last = swing.Velocity;
        for (int i = 0; i < 180; i++)
        {
            Advance(swing, 1, Vector3.Left);
            Advance(alone, 1);
            Assert.True(swing.Velocity.DistanceTo(last) < 1.5f, $"tick {i}: {last} became {swing.Velocity}");
            if (i == 30)
            {
                Assert.InRange(Mathf.RadToDeg(swing.Heading.AngleTo(Way)), 5, 35);
                Assert.InRange(swing.Velocity.Length() - alone.Velocity.Length(), -0.5f, 2f); // The turning itself moves him too.
            }
            last = swing.Velocity;
        }
        Assert.InRange(Mathf.RadToDeg(swing.Heading.AngleTo(Vector3.Left)), 0, 15);
    }

    [Fact]
    public void Reeling_StaysWithinItsLimits()
    {
        TongueSwing swing = Start(-40, 6.5f, Vector3.Zero);
        Advance(swing, 30);
        float before = swing.Offset.Length();
        Advance(swing, 30, reel: -1);
        Assert.InRange(before - swing.Offset.Length(), 1.5f, 2.6f);
        Advance(swing, 120, reel: -1);
        Assert.InRange(swing.Offset.Length(), 2.4f, 2.7f);
        Advance(swing, 60);
        Assert.InRange(swing.Offset.Length(), 2.4f, 2.7f); // Stays where he left it.
        Advance(swing, 180, reel: 1);
        Assert.InRange(swing.Offset.Length(), 8.3f, 8.55f);
    }

    [Fact]
    public void ReelingOut_StopsClearOfTheFloor()
    {
        TongueSwing swing = Start(-30, 4, Vector3.Zero);
        for (int i = 0; i < 240; i++)
        {
            swing.Step(Tick, 6, swing.Offset.Y + 6, Vector3.Zero, 1, Tuning);
            Assert.True(swing.Offset.Y > -6.1f, swing.Offset.ToString());
        }
        Assert.InRange(swing.Offset.Length(), 5.8f, 6.1f);
    }

    [Fact]
    public void ReelingIn_CostsSpeedAndNeverLaunchesHim()
    {
        TongueSwing swing = Start(0, 6.5f, Way * 13), alone = Start(0, 6.5f, Way * 13);
        Advance(swing, 1, reel: -1);
        Advance(alone, 1);
        float last = swing.Velocity.Length();
        for (int i = 0; i < 40; i++)
        {
            Advance(swing, 1, reel: -1);
            Assert.True(swing.Velocity.Length() < 14f, $"tick {i}: {swing.Velocity.Length()}");
            Assert.True(Mathf.Abs(swing.Velocity.Length() - last) < 1.2f, $"tick {i}");
            last = swing.Velocity.Length();
        }
        // Pumping the mouse buttons is no way to gain speed for free.
        TongueSwing pumped = Start(-40, 6.5f, Vector3.Zero);
        for (int i = 0; i < 40; i++)
            Advance(pumped, 20, reel: i % 2 == 0 ? -1 : 1);
        Assert.InRange(pumped.Velocity.Length(), 0, Tuning.MaximumSpeed + 5);
    }

    [Theory]
    [InlineData(3)]
    [InlineData(7)]
    public void FastEntry_NeverGoesOverTheTop(float length)
    {
        TongueSwing swing = Start(-30, length, new Vector3(0, 6, -17));
        for (int i = 0; i < 600; i++)
        {
            swing.Step(Tick, float.PositiveInfinity, float.PositiveInfinity, Vector3.Zero, 0, Tuning);
            Assert.InRange(swing.Angle, 0, 88);
        }
    }

    [Fact]
    public void SidewaysWobble_SettlesIntoAFlatArc()
    {
        var swing = new TongueSwing();
        swing.Begin(At(-35, 6) + Vector3.Right * 2f, new Vector3(0, 0, -10), Way, Tuning);
        for (int i = 0; i < 180; i++)
            swing.Step(Tick, float.PositiveInfinity, float.PositiveInfinity, Vector3.Zero, 0, Tuning);
        Assert.True(Mathf.Abs(swing.Offset.X) < 0.5f, swing.Offset.ToString());
    }

    [Fact]
    public void LowHook_LiftsHimClearOfTheFloor()
    {
        TongueSwing swing = Start(-40, 7, new Vector3(0, 0, -10));
        for (int i = 0; i < 90; i++)
            swing.Step(Tick, 5, float.PositiveInfinity, Vector3.Zero, 0, Tuning);
        Assert.InRange(swing.Offset.Length(), 4.9f, 5.1f);
    }

    [Fact]
    public void ShotFromCloseBy_LetsOutAndGainsSpeed()
    {
        TongueSwing.Settings lets = Tuning with { Length = 6.5f };
        TongueSwing shortOne = Start(-40, 3, new Vector3(0, 0, -11)), longOne = Start(-40, 3, new Vector3(0, 0, -11), lets);
        float fastShort = 0f, fastLong = 0f;
        for (int i = 0; i < 40; i++)
        {
            Advance(shortOne, 1);
            Advance(longOne, 1, tuning: lets);
            fastShort = Mathf.Max(fastShort, shortOne.Velocity.Length());
            fastLong = Mathf.Max(fastLong, longOne.Velocity.Length());
        }
        Assert.InRange(shortOne.Offset.Length(), 2.3f, 3.3f);
        Assert.InRange(longOne.Offset.Length(), 6.2f, 6.7f);
        // He drops onto the longer tongue. It no longer shoves him out, so this is all fall, and less than it was.
        Assert.True(fastLong > fastShort + 1.5f, $"{fastShort} against {fastLong}");
    }

    [Fact]
    public void LettingOut_NeverPutsHimOnTheFloor()
    {
        TongueSwing swing = Start(-20, 3, Vector3.Zero, Tuning with { Length = 6.5f });
        float lowest = swing.Offset.Y - 1f;
        for (int i = 0; i < 90; i++)
        {
            swing.Step(Tick, -lowest, swing.Offset.Y - lowest, Vector3.Zero, 0, Tuning with { Length = 6.5f });
            Assert.True(swing.Offset.Y > lowest - 0.1f, swing.Offset.ToString());
        }
    }

    [Fact]
    public void AWall_StopsTheTongueLettingOut()
    {
        TongueSwing swing = Start(10, 4, new Vector3(0, 0, -10), Tuning with { Length = 6.5f });
        swing.Bounce(Vector3.Back, 0.35f);
        for (int i = 0; i < 60; i++)
            swing.Step(Tick, float.PositiveInfinity, float.PositiveInfinity, Vector3.Zero, 0, Tuning with { Length = 6.5f });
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
