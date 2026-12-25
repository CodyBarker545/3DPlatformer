using Xunit;
using static FaceChoice;
using Body = PlayerController.PlayerAnimationState;

public class FaceChoiceTests
{
    private const float Tick = 1f / 60f;
    private static readonly Settings Tuning = new(0.6f, 30f);
    private static readonly Situation Standing = new(Body.Locomotion, false, false, true, false, false, true, false, false);
    private static readonly Situation Running = Standing with { Resting = false };

    private static Face Run(FaceChoice choice, Situation now, float seconds)
    {
        for (int tick = 0; tick < (int)System.MathF.Round(seconds / Tick); tick++)
            choice.Advance(now, Tick, Tuning);
        return choice.Current;
    }

    [Theory]
    [InlineData(Body.Locomotion, Face.Determined)]
    [InlineData(Body.JumpStart, Face.Determined)]
    [InlineData(Body.AirDash, Face.Determined)]
    [InlineData(Body.CrouchIdle, Face.Determined)]
    [InlineData(Body.JumpRise, Face.Wheee)]
    [InlineData(Body.SideSomersault, Face.Wheee)]
    [InlineData(Body.Falling, Face.Neutral)]
    [InlineData(Body.Flourish, Face.BigGrin)]
    public void EachMoveHasItsFace(Body body, Face face) =>
        Assert.Equal(face, Run(new FaceChoice(), Running with { Body = body }, 0.1f));

    [Fact]
    public void WorriesOnlyOnALongDrop()
    {
        var choice = new FaceChoice();
        Assert.Equal(Face.Neutral, Run(choice, Running with { Body = Body.Falling }, 0.5f));
        Assert.Equal(Face.Worried, Run(choice, Running with { Body = Body.Falling }, 0.2f));
        Assert.Equal(Face.Panic, Run(choice, Running with { Body = Body.Falling, Panicking = true }, 2f));
        Assert.Equal(Face.BigGrin, Run(new FaceChoice(), Running with { Body = Body.Falling, LongJump = true }, 0.3f));
    }

    [Fact]
    public void EnjoysTheSwingAndTheLeapWithoutAGulp()
    {
        var choice = new FaceChoice();
        Situation swinging = Running with { Body = Body.Falling, Swinging = true, TongueHome = false };
        Assert.Equal(Face.Wheee, Run(choice, swinging, 2f));
        Situation leaping = Running with { Body = Body.Falling, Leaping = true };
        Assert.Equal(Face.BigGrin, Run(choice, leaping, 0.1f));
        Assert.Equal(Face.Panic, Run(choice, leaping with { Panicking = true }, 2f));
    }

    [Fact]
    public void BlinksOnceOnLanding()
    {
        var choice = new FaceChoice();
        Run(choice, Running with { Body = Body.Falling }, 0.2f);
        Assert.Equal(Face.Blink, Run(choice, Running with { Body = Body.Landing }, 0.2f));
        Assert.Equal(Face.Neutral, Run(choice, Running with { Body = Body.Landing }, 0.2f));
    }

    [Fact]
    public void GulpsOnlyAfterAPull()
    {
        var choice = new FaceChoice();
        Assert.Equal(Face.Determined, Run(choice, Running with { Shooting = true, TongueHome = false }, 0.1f));
        Assert.Equal(Face.Determined, Run(choice, Running, 0.1f));
        Run(choice, Running with { Shooting = true, TongueHome = false }, 0.1f);
        Assert.Equal(Face.Strain, Run(choice, Running with { Pulling = true, TongueHome = false }, 0.3f));
        Assert.Equal(Face.Gulp, Run(choice, Running, 1f));
        Assert.Equal(Face.Determined, Run(choice, Running, 0.5f));
    }

    [Fact]
    public void ANewShotCutsAGulpShort()
    {
        var choice = new FaceChoice();
        Run(choice, Running with { Pulling = true, TongueHome = false }, 0.1f);
        Assert.Equal(Face.Gulp, Run(choice, Running, 0.2f));
        Assert.Equal(Face.Determined, Run(choice, Running with { Shooting = true, TongueHome = false }, Tick));
    }

    [Fact]
    public void SkidSurpriseCarriesIntoTheRunButNotAJump()
    {
        var choice = new FaceChoice();
        Run(choice, Running with { Body = Body.TurnaroundSkid }, 0.2f);
        Assert.Equal(Face.Surprised, Run(choice, Running, 0.5f));
        Assert.Equal(Face.Determined, Run(choice, Running with { Body = Body.JumpStart }, Tick));
    }

    [Fact]
    public void YawnsThenDozesUntilMoved()
    {
        var choice = new FaceChoice();
        Assert.Equal(Face.LookAround, Run(choice, Standing, 29f));
        Assert.Equal(Face.LookAround, Run(choice, Standing with { Dancing = true, Body = Body.Locomotion }, 2f));
        Assert.Equal(Face.Yawn, Run(choice, Standing, 1f));
        Assert.Equal(Face.Sleepy, Run(choice, Standing, 4f));
        Assert.True(choice.Asleep);
        Assert.Equal(Face.Determined, Run(choice, Running, Tick));
        Assert.False(choice.Asleep);
    }

    [Theory]
    [InlineData(Face.BigGrin)]
    [InlineData(Face.Wheee)]
    [InlineData(Face.LookAround)]
    public void LoopsStayInsideTheirSpan(Face face)
    {
        var choice = new FaceChoice();
        Situation now = Standing with { Body = face switch { Face.BigGrin => Body.Flourish, Face.Wheee => Body.JumpRise, _ => Body.Locomotion } };
        (float from, float to) = Span(face);
        for (int tick = 0; tick < 1200; tick++)
        {
            choice.Advance(now, Tick, Tuning);
            Assert.Equal(face, choice.Current);
            Assert.InRange(choice.Time, from, to);
        }
    }

    [Theory]
    [InlineData(SwingStruggle.Beat.Kick, Face.Whoa)]
    [InlineData(SwingStruggle.Beat.Grab, Face.Strain)]
    [InlineData(SwingStruggle.Beat.GrabLeft, Face.Strain)]
    [InlineData(SwingStruggle.Beat.GrabRight, Face.Strain)]
    [InlineData(SwingStruggle.Beat.Look, Face.Gulp)]
    [InlineData(SwingStruggle.Beat.Limp, Face.Dizzy)]
    public void HisFaceFollowsTheFightOnAHook(SwingStruggle.Beat beat, Face expected)
    {
        Situation hanging = Running with { Body = Body.Falling, Swinging = true, TongueHome = false, Beat = beat };
        Assert.Equal(expected, Run(new FaceChoice(), hanging, 1f));
    }

    [Fact]
    public void APullIsWhoaThenOuch()
    {
        var choice = new FaceChoice();
        Situation pulled = Running with { Body = Body.Falling, Pulling = true, Fighting = true, TongueHome = false };
        Assert.Equal(Face.Whoa, Run(choice, pulled, 0.2f));
        Assert.Equal(Face.Strain, Run(choice, pulled with { Tugging = true }, 0.2f));
        Assert.Equal(Face.Ouch, Run(choice, Running with { WallSliding = true, Squashed = true }, 0.05f));
    }
}
