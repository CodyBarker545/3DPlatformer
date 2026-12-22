using Godot;
using Xunit;

public class TongueShapeTests
{
    private const float Tick = 1f / 60f;
    private const float Reach = 12f;
    private static readonly TongueShape.Tuning Tuning = new(1f, 1.7f, 2f, 5.2f, 2.6f, 0.08f, 0.55f, 0.045f, 1.35f,
        0.07f, 13f, 0.012f, 3f, 0.12f, 0.08f, 0.12f);

    private static TongueShape Draw(TongueShape.Phase phase, Vector3 tip, Vector3 normal, int ticks = 1)
    {
        var shape = new TongueShape();
        for (int tick = 0; tick < ticks; tick++)
        {
            shape.Advance(phase, Tick, Tuning);
            shape.Build(tip, Vector3.Back, Vector3.Up, normal, Reach, Tuning);
        }
        return shape;
    }

    public static TheoryData<float, float, float> Tips => new()
    {
        { 0f, 0f, 12f }, { 0f, 0f, 2f }, { 0f, 12f, 0f }, { 0f, -8f, 0f }, { 3f, 4f, -5f }, { 0f, 0f, 0.3f }, { 0f, 0f, 30f }
    };

    [Theory]
    [MemberData(nameof(Tips))]
    public void StuckTipIsExactlyOnTheContactFromTheFirstTick(float x, float y, float z)
    {
        var tip = new Vector3(x, y, z);
        for (int ticks = 1; ticks < 20; ticks++)
        {
            TongueShape shape = Draw(TongueShape.Phase.Attached, tip, -tip.Normalized(), ticks);
            Assert.Equal(tip, shape.Position[TongueShape.Tip]);
            Assert.Equal(Vector3.Zero, shape.Position[0]);
        }
    }

    [Theory]
    [MemberData(nameof(Tips))]
    public void EveryBoneIsUsableInEveryStage(float x, float y, float z)
    {
        foreach (TongueShape.Phase phase in new[] { TongueShape.Phase.Extending, TongueShape.Phase.Attached, TongueShape.Phase.Retracting })
        {
            TongueShape shape = Draw(phase, new Vector3(x, y, z), Vector3.Up, 3);
            for (int bone = 0; bone < TongueShape.Bones; bone++)
            {
                Assert.True(shape.Position[bone].IsFinite());
                Assert.Equal(1f, shape.Tangent[bone].Length(), 3);
                Assert.Equal(1f, shape.Up[bone].Length(), 3);
                Assert.Equal(0f, shape.Tangent[bone].Dot(shape.Up[bone]), 3);
                Assert.True(shape.Scale[bone].X > 0f && shape.Scale[bone].Y > 0f && shape.Scale[bone].Z > 0f);
            }
        }
    }

    [Fact]
    public void RolledFrontReachesTheTipButNotPastIt()
    {
        TongueShape shape = Draw(TongueShape.Phase.Extending, new Vector3(0f, 0f, 6f), Vector3.Forward);
        float front = 0f;
        foreach (Vector3 position in shape.Position)
            front = Mathf.Max(front, position.Z);
        Assert.Equal(6f, front, 3);
        // Rolled up over itself, so the end of the tongue is above and behind the front.
        Assert.True(shape.Position[TongueShape.Tip].Z < 6f && shape.Position[TongueShape.Tip].Y > shape.Position[12].Y);
    }

    [Fact]
    public void LongerIsThinnerDownToAMinimum()
    {
        float Width(float length) => Draw(TongueShape.Phase.Attached, new Vector3(0f, 0f, length), Vector3.Forward).Scale[8].X;
        Assert.True(Width(0.5f) > Width(1f));
        Assert.Equal(Tuning.StrapMinimumWidth, Width(12f));
    }

    [Fact]
    public void MouthOpensWithTheShotAndShutsAfterTheTongueIsIn()
    {
        var shape = new TongueShape();
        shape.Advance(TongueShape.Phase.Extending, Tick, Tuning);
        Assert.True(shape.MouthOpen >= 1f);
        shape.Advance(TongueShape.Phase.Retracting, Tick, Tuning);
        int ticks = 0;
        bool openAfterTongue = false;
        while (shape.Advance(TongueShape.Phase.Idle, Tick, Tuning))
        {
            openAfterTongue |= !shape.TongueVisible && shape.MouthOpen > 0f;
            Assert.True(++ticks < 30);
        }
        Assert.True(ticks > 3 && openAfterTongue);
        Assert.Equal(0f, shape.MouthOpen);
        Assert.False(shape.TongueVisible);
        Assert.False(shape.Advance(TongueShape.Phase.Idle, Tick, Tuning));
    }

    [Fact]
    public void NewShotInterruptsTheSwallow()
    {
        TongueShape shape = Draw(TongueShape.Phase.Retracting, Vector3.Back, Vector3.Up);
        shape.Advance(TongueShape.Phase.Idle, Tick, Tuning);
        Assert.Equal(TongueShape.Stage.Swallow, shape.Current);
        shape.Advance(TongueShape.Phase.Extending, Tick, Tuning);
        Assert.Equal(TongueShape.Stage.Out, shape.Current);
        Assert.True(shape.TongueVisible && shape.MouthOpen >= 1f);
    }

    [Theory]
    [MemberData(nameof(Tips))]
    public void LeavesThroughTheLipsBeforeBendingToTheTarget(float x, float y, float z)
    {
        var tip = new Vector3(x, y, z);
        var lips = new Vector3(0f, 0.06f, 0.23f);
        foreach (TongueShape.Phase phase in new[] { TongueShape.Phase.Extending, TongueShape.Phase.Attached, TongueShape.Phase.Retracting })
        {
            var shape = new TongueShape();
            shape.Advance(phase, Tick, Tuning);
            shape.Build(tip, Vector3.Back, Vector3.Up, -tip.Normalized(), Reach, Tuning, lips);

            Assert.Equal(Vector3.Zero, shape.Position[0]);
            // The first two bones run straight out of the mouth, whatever the target.
            Assert.Equal(0f, shape.Position[1].Normalized().Cross(lips.Normalized()).Length(), 3);
            Assert.Equal(0f, shape.Position[2].Normalized().Cross(lips.Normalized()).Length(), 3);
            if (tip.Length() > 2f)
                Assert.True(shape.Position[2].DistanceTo(lips) < 0.001f);
            if (phase == TongueShape.Phase.Attached)
                Assert.Equal(tip, shape.Position[TongueShape.Tip]);
        }
    }

    [Fact]
    public void DrawingAllocatesNothing()
    {
        TongueShape shape = Draw(TongueShape.Phase.Extending, Vector3.Back * 5f, Vector3.Forward, 5);
        long before = System.GC.GetAllocatedBytesForCurrentThread();
        for (int tick = 0; tick < 200; tick++)
        {
            shape.Advance(TongueShape.Phase.Attached, Tick, Tuning);
            shape.Build(Vector3.Back * 5f, Vector3.Back, Vector3.Up, Vector3.Forward, Reach, Tuning);
        }
        Assert.Equal(before, System.GC.GetAllocatedBytesForCurrentThread());
    }
}
