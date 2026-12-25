using Godot;
using Xunit;

public class TongueRecoilTests
{
    private const float Tick = 1f / 60f;
    private static readonly Vector3 Level = Vector3.Forward;

    private static TongueRecoil Shot(int ticks, bool airborne = false, Vector3? aim = null)
    {
        var recoil = new TongueRecoil();
        recoil.Advance(true, aim ?? Level, false, false, airborne, Tick);
        Run(recoil, ticks - 1, airborne);
        return recoil;
    }

    private static void Run(TongueRecoil recoil, int ticks, bool airborne = false, bool caught = false)
    {
        for (int i = 0; i < ticks; i++)
            recoil.Advance(false, Level, caught, false, airborne, Tick);
    }

    [Fact]
    public void KicksOnTheFirstTickAndIsNearlyFullOnTheFourth()
    {
        Assert.True(Shot(1).Kick.Length() > 0.2f);
        Assert.True(Shot(4).Kick.Length() > 0.85f);
        Assert.True(Shot(4).Kick.Dot(Level) > 0.85f);
    }

    [Fact]
    public void ArmsAndLegsArriveAfterTheBody()
    {
        TongueRecoil recoil = Shot(2);
        Assert.True(recoil.Limbs.Length() < recoil.Kick.Length() - 0.15f);
    }

    [Fact]
    public void SwingsPastZeroOnTheWayBackAndThenRests()
    {
        TongueRecoil recoil = Shot(5);
        float furthest = 1f;
        for (int i = 0; i < 50; i++)
        {
            Run(recoil, 1);
            furthest = Mathf.Min(furthest, recoil.Kick.Dot(Level));
        }
        Assert.InRange(furthest, -0.35f, -0.08f);
        Assert.False(recoil.Active);
        Assert.Equal(Vector3.Zero, recoil.Kick);
        Assert.Equal(Vector3.Zero, recoil.Limbs);
        Assert.Equal(Vector3.Zero, recoil.LeftStep);
    }

    [Fact]
    public void ACatchEndsItInAFewTicksWithoutABounce()
    {
        TongueRecoil recoil = Shot(5);
        Run(recoil, 6, caught: true);
        Assert.InRange(recoil.Kick.Dot(Level), -0.05f, 0.05f);
    }

    [Fact]
    public void TheTongueComingHomeGivesASmallerSecondKick()
    {
        TongueRecoil recoil = Shot(14), still = Shot(14);
        recoil.Advance(false, Level, false, true, false, Tick);
        still.Advance(false, Level, false, false, false, Tick);
        Run(recoil, 1);
        Run(still, 1);
        Assert.InRange(recoil.Kick.Dot(Level) - still.Kick.Dot(Level), 0.1f, 0.5f);
    }

    [Fact]
    public void AnotherShotGoesOnFromWhereHeIsAndNeverPilesUp()
    {
        TongueRecoil recoil = Shot(6);
        for (int shot = 0; shot < 12; shot++)
        {
            Vector3 aim = shot % 2 == 0 ? Vector3.Up : Vector3.Right;
            for (int i = 0; i < 6; i++)
            {
                Vector3 kick = recoil.Kick, limbs = recoil.Limbs, step = recoil.LeftStep;
                float side = recoil.Side;
                recoil.Advance(i == 0, aim, false, false, false, Tick);
                Assert.True(recoil.Kick.DistanceTo(kick) < 0.65f);
                Assert.True(recoil.Limbs.DistanceTo(limbs) < 0.65f);
                Assert.True(recoil.LeftStep.DistanceTo(step) < 0.6f);
                Assert.True(Mathf.Abs(recoil.Side - side) < 0.5f);
                Assert.True(recoil.Kick.Length() < 1.2f);
            }
        }
    }

    [Fact]
    public void HeStepsOneFootAtATimeAndAwayFromTheShot()
    {
        TongueRecoil recoil = Shot(3);
        Assert.True(Mathf.Abs(recoil.LeftStep.Y - recoil.RightStep.Y) > 0.2f);
        Run(recoil, 6);
        Assert.True(recoil.LeftStep.Dot(Level) < -0.4f);
        Assert.True(recoil.RightStep.Dot(Level) < -0.4f);
    }

    [Fact]
    public void KnowsTheAirFromTheGround()
    {
        Assert.Equal(1f, Shot(1, airborne: true).Air);
        TongueRecoil landing = Shot(1, airborne: true);
        Run(landing, 2);
        Assert.InRange(landing.Air, 0.3f, 0.9f);
        Run(landing, 4);
        Assert.Equal(0f, landing.Air);
    }
}
