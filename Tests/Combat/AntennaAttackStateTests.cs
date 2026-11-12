using System.Numerics;

public class AntennaAttackStateTests
{
    static void Step(AntennaAttackState state, bool held, double delta, bool edge=false, double cooldown=.45, double windup=.06, double recovery=.2) =>
        state.Step(held,edge,delta,cooldown,windup,recovery);
    [Fact] public void PressStartsLeanThenEmitsExactlyOnceAtWindup()
    {
        var s=new AntennaAttackState(); Step(s,true,.016);
        Assert.True(s.StartedThisStep); Assert.False(s.EmitThisStep);
        Step(s,true,.03); Assert.InRange(s.LeanWeight,.4f,.6f);
        Step(s,true,.03); Assert.True(s.EmitThisStep); Assert.Equal(1,s.LeanWeight);
        Step(s,true,.016); Assert.False(s.EmitThisStep);
    }
    [Theory] [InlineData(30)] [InlineData(60)] [InlineData(120)]
    public void HoldingNeverRepeatsAfterCooldown(int fps)
    {
        var s=new AntennaAttackState();int starts=0,emits=0;
        for(int i=0;i<fps*4;i++)
        {
            Step(s,true,1d/fps);
            if(s.StartedThisStep)starts++;
            if(s.EmitThisStep)emits++;
        }
        Assert.Equal(1,starts);Assert.Equal(1,emits);Assert.False(s.IsActive);Assert.Equal(0,s.LeanWeight);
    }
    [Fact] public void TapReleasedBeforeNextPhysicsTickIsAccepted()
    {
        var s=new AntennaAttackState();Step(s,false,.016,true);
        Assert.True(s.StartedThisStep);Step(s,false,.06);Assert.True(s.EmitThisStep);
    }
    [Fact] public void QuickReleaseStillCompletesTheAttackAndRecovery()
    {
        var s=new AntennaAttackState();Step(s,true,0);Step(s,false,.06);
        Assert.True(s.EmitThisStep);Step(s,false,.1);Assert.InRange(s.LeanWeight,.4f,.6f);
        Step(s,false,.1);Assert.False(s.IsActive);Assert.Equal(0,s.LeanWeight);
    }
    [Fact] public void BusyPressIsDiscardedAndNeverQueued()
    {
        var s=new AntennaAttackState();Step(s,true,0);Step(s,false,.1);Step(s,true,.1);
        Assert.False(s.StartedThisStep);
        Step(s,true,1);Assert.False(s.StartedThisStep);Assert.False(s.EmitThisStep);
        Step(s,true,1);Assert.False(s.StartedThisStep);
        Step(s,false,.01);Step(s,true,.01);Assert.True(s.StartedThisStep);
    }
    [Fact] public void PressDuringCooldownAfterRecoveryIsIgnored()
    {
        var s=new AntennaAttackState();Step(s,true,0);Step(s,false,.3);
        Assert.False(s.IsActive);Assert.True(s.CooldownRemaining>0);
        Step(s,true,.01);Assert.False(s.StartedThisStep);
        Step(s,true,.2);Assert.False(s.StartedThisStep);
    }
    [Fact] public void FreshPressAtCooldownBoundaryStartsNextAttack()
    {
        var s=new AntennaAttackState();Step(s,true,0);Step(s,false,.44);
        Step(s,true,.01);Assert.True(s.StartedThisStep);
    }
    [Fact] public void ZeroCooldownStillRespectsAnimationRecovery()
    {
        var s=new AntennaAttackState();Step(s,true,0,cooldown:0);
        Assert.InRange(s.CooldownRemaining,.259,.261);
        Step(s,false,.1,cooldown:0);Step(s,true,.01,cooldown:0);Assert.False(s.StartedThisStep);
    }
    [Fact] public void LargeStepCrossesEmissionOnlyOnce()
    {
        var s=new AntennaAttackState();Step(s,true,0);Step(s,false,10);
        Assert.True(s.EmitThisStep);Assert.False(s.IsActive);
        Step(s,false,10);Assert.False(s.EmitThisStep);
    }
    [Fact] public void IdleAndNegativeDeltaCannotStartOrAdvanceAttack()
    {
        var s=new AntennaAttackState();Step(s,false,10);Assert.False(s.IsActive);
        Step(s,true,0);Step(s,true,-1);Assert.Equal(0,s.Age);Assert.False(s.EmitThisStep);
    }
    [Fact] public void ZeroWindupEmitsOnPress()
    {
        var s=new AntennaAttackState();Step(s,true,0,windup:0);Assert.True(s.EmitThisStep);
    }
    [Theory] [InlineData(0,0,1)] [InlineData(90,1,0)] [InlineData(180,0,-1)] [InlineData(270,-1,0)]
    public void DirectionUsesCharacterFacing(float yaw,float x,float z)
    {
        float a=yaw*MathF.PI/180;
        var actual=AntennaAttackState.FacingForward(new(MathF.Sin(a),.5f,MathF.Cos(a)));
        Assert.InRange(Vector3.Distance(actual,new Vector3(x,0,z)),0,.00001f);
    }
    [Fact] public void VerticalHeadLeanDoesNotPointIntoGround()
    {
        Assert.Equal(Vector3.UnitZ,AntennaAttackState.FacingForward(new(0,-1,1)));
        Assert.Equal(Vector3.UnitZ,AntennaAttackState.FacingForward(Vector3.Zero));
    }
    [Theory] [InlineData(2.5f,2.2f)] [InlineData(1,1)] [InlineData(4,3)]
    public void WidthAndRangeDetermineSharedConeAngle(float range,float width)
    {
        float a=AntennaAttackState.HalfAngle(range,width)*MathF.PI/180;
        Assert.InRange(MathF.Abs(2*range*MathF.Tan(a)-width),0,.00001f);
    }
}
