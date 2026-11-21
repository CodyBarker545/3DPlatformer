using Godot;
using static PlayerMovement;

public class AirControlTests
{
    static readonly Settings Tuning = new(8.5f,55,65,10,24,55,12,4,.75f,60,11,7,60,35,.8f);
    [Fact] public void AirborneFacingUsesInputDespiteOppositeMomentum()
    {
        Assert.Equal(Vector3.Left,FacingDirection(Vector3.Left,Vector3.Right*8.5f,false,false,false,MovementState.Normal));
    }
    [Fact] public void NoAirInputKeepsFacingInsteadOfChasingBrakingVelocity()
    {
        Assert.Equal(Vector3.Zero,FacingDirection(Vector3.Zero,Vector3.Right,false,false,false,MovementState.Normal));
    }
    [Fact] public void JumpLaunchCanTurnTowardThePressedDirection()
    {
        Assert.Equal(Vector3.Left,FacingDirection(Vector3.Left,Vector3.Right,true,true,false,MovementState.Normal));
    }
    [Fact] public void GroundTurningStillFollowsVelocity()
    {
        Assert.Equal(Vector3.Right,FacingDirection(Vector3.Left,Vector3.Right,true,false,false,MovementState.Normal));
    }
    [Fact] public void SlidesAndCrouchingDoNotGainUnrelatedFacingChanges()
    {
        Assert.Equal(Vector3.Zero,FacingDirection(Vector3.Left,Vector3.Right,true,false,true,MovementState.Sliding));
        Assert.Equal(Vector3.Zero,FacingDirection(Vector3.Left,Vector3.Right,true,false,false,MovementState.Crouching));
    }
    [Fact] public void LongJumpFacingMatchesItsPhysicallySteeredMomentum()
    {
        var travel = new Vector3(.2f,0,-.98f);
        Assert.Equal(travel,FacingDirection(Vector3.Left,travel,false,false,false,MovementState.LongJump));
        Assert.Equal(Vector3.Zero,FacingDirection(Vector3.Zero,travel,false,false,false,MovementState.LongJump));
    }
    [Theory] [InlineData(1,0)] [InlineData(-1,0)] [InlineData(0,1)] [InlineData(0,-1)]
    public void MovementButtonsSteerAnOrdinaryAirborneJump(float x,float z)
    {
        var motor=new PlayerMovement();
        var wish=new Vector3(x,0,z);
        var result=motor.Step(new Vector3(0,5,0),wish,false,false,false,.2f,Tuning);
        Assert.Equal(x*8.5f,result.X,4);Assert.Equal(z*8.5f,result.Z,4);
        Assert.Equal(.2f,result.Y,4); // Vertical motion remains gravity only.
        Assert.Equal(wish,FacingDirection(wish,result,false,false,false,motor.State));
    }
    [Theory] [InlineData(5)] [InlineData(-5)]
    public void OppositeInputReversesAirTravelDuringRiseOrFall(float vertical)
    {
        var motor = new PlayerMovement();
        var unsteeredMotor = new PlayerMovement();
        var result = new Vector3(8.5f, vertical, 0);
        var unsteered = new Vector3(0, vertical, 0);
        const float tick = 1f / 60;
        for (int i = 0; i < 20; i++)
        {
            result = motor.Step(result, Vector3.Left, false, false, false, tick, Tuning);
            unsteered = unsteeredMotor.Step(unsteered, Vector3.Zero, false, false, false, tick, Tuning);
        }
        Assert.Equal(-Tuning.MoveSpeed, result.X, 3);
        Assert.Equal(unsteered.Y, result.Y, 3);
    }
    [Fact] public void CameraRelativeButtonsSupplyTheSameFacingInAir()
    {
        var wish=PlayerController.CalculateCameraRelativeMovement(new Vector2(0,-1),Vector3.Back,Vector3.Right,1);
        Assert.Equal(Vector3.Right,FacingDirection(wish,Vector3.Left,false,false,false,MovementState.Normal));
    }
    [Fact] public void VerticalVelocityCannotTiltCharacterFacing()
    {
        Assert.Equal(Vector3.Right,FacingDirection(Vector3.Right,new Vector3(0,10,0),false,false,false,MovementState.Normal));
    }
}
