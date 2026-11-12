using System.Numerics;

public class DreamPulseConeTests
{
    static readonly Vector3 Apex = Vector3.Zero;
    static readonly Vector3 Axis = -Vector3.UnitZ;
    static bool Hit(float x, float z, float radius = 0, float reach = 5) =>
        DreamPulseCone.IntersectsSphere(new Vector3(x,0,z),radius,Apex,Axis,reach,25);

    [Fact] public void DirectlyInFrontIsInside() => Assert.True(Hit(0,-3));
    [Fact] public void BehindApexIsOutsideEvenWithOverlappingRadius() => Assert.False(Hit(0,1,2));
    [Fact] public void PointBeyondMaximumRangeIsOutside() => Assert.False(Hit(0,-5.01f));
    [Fact] public void RangeBoundaryIsInclusive() => Assert.True(Hit(0,-5));
    [Fact] public void AngleBoundaryIsInclusive() => Assert.True(Hit(3*MathF.Tan(25*MathF.PI/180),-3));
    [Fact] public void JustInsideAngleHits() => Assert.True(Hit(3*MathF.Tan(24.9f*MathF.PI/180),-3));
    [Fact] public void JustOutsideAngleMisses() => Assert.False(Hit(3*MathF.Tan(25.1f*MathF.PI/180),-3));
    [Fact] public void VolumeCanOverlapWhenItsCenterIsOutsideCone() => Assert.True(Hit(1.5f,-3,.2f));
    [Fact] public void VolumeOutsideConeMisses() => Assert.False(Hit(1.8f,-3,.1f));
    [Fact] public void CapVolumeOverlapCountsButNotEntirelyBeyondRange()
    {
        Assert.True(Hit(0,-5.1f,.2f));
        Assert.False(Hit(0,-5.3f,.2f));
    }
    [Fact] public void ApexAndZeroRangeAreHandled()
    {
        Assert.True(Hit(0,0));
        Assert.False(Hit(0,0,0,0));
        Assert.False(DreamPulseCone.IntersectsSphere(Vector3.Zero,1,Apex,Vector3.Zero,5,25));
    }
    [Fact] public void AxisNeedNotBeUnitLength()
    {
        Assert.True(DreamPulseCone.IntersectsSphere(new(0,0,-3),0,Apex,Axis*10,5,25));
    }
    [Theory]
    [InlineData(0)] [InlineData(90)] [InlineData(180)] [InlineData(270)]
    public void TranslatedAndRotatedConeKeepsItsGeometry(float yaw)
    {
        var rotation=Quaternion.CreateFromAxisAngle(Vector3.UnitY,yaw*MathF.PI/180);
        var apex=new Vector3(12,4,-9);
        var axis=Vector3.Transform(Axis,rotation);
        Assert.True(DreamPulseCone.IntersectsSphere(apex+axis*3,.1f,apex,axis,5,25));
        Assert.False(DreamPulseCone.IntersectsSphere(apex-axis*3,.1f,apex,axis,5,25));
    }
    [Theory]
    [InlineData(30)] [InlineData(60)] [InlineData(120)]
    public void ExpansionMatchesVisualEaseAndReachesMaximumAtDuration(int fps)
    {
        float previous=0;
        for(int i=0;i<=fps;i++)
        {
            float reach=DreamPulseCone.Reach(5,(double)i/fps,.25f);
            Assert.InRange(reach,previous,5);
            previous=reach;
        }
        Assert.Equal(5,DreamPulseCone.Reach(5,.25,.25f));
        Assert.Equal(5,DreamPulseCone.Reach(5,10,.25f));
        Assert.Equal(3.75f,DreamPulseCone.Reach(5,.125,.25f));
    }
    [Fact] public void TargetIsOnlyReachableAfterWaveExpands()
    {
        Assert.False(Hit(0,-4,0,DreamPulseCone.Reach(5,.1,.25f)));
        Assert.True(Hit(0,-4,0,DreamPulseCone.Reach(5,.2,.25f)));
    }
    [Fact] public void NegativeTimeDoesNotReverseExpansion()
    {
        Assert.Equal(DreamPulseCone.Reach(5,0,.25f),DreamPulseCone.Reach(5,-1,.25f));
        Assert.Equal(0,DreamPulseCone.Reach(0,1,.25f));
    }
    [Fact] public void MultipleTargetsAreIndependentAndDuplicateCollidersDoNotRepeatDamage()
    {
        var shot=new ShotHitRegistry();
        Assert.True(shot.TryRegister(10));
        Assert.True(shot.TryRegister(20));
        Assert.False(shot.TryRegister(10));
        Assert.True(shot.Contains(20));
        Assert.Equal(2,shot.Count);
    }
    [Fact] public void SeparateShotsCanHitTheSameTarget()
    {
        Assert.True(new ShotHitRegistry().TryRegister(10));
        Assert.True(new ShotHitRegistry().TryRegister(10));
    }
}
