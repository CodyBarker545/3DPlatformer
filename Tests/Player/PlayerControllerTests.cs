
using Xunit;
using Godot;

public class PlayerControllerTests
{
    [Fact]
    public void Movement_WithNoInput_ReturnsZero()
    {
        Vector3 result =
            PlayerController.CalculateMovement(
                Vector2.Zero, 7.0f);

        Assert.Equal(Vector3.Zero, result);
    }

    [Fact]
    public void Movement_Forward_UsesCorrectSpeed()
    {
        Vector3 result =
            PlayerController.CalculateMovement(
                new Vector2(0, -1), 7.0f);

        Assert.Equal(new Vector3(0, 0, -7), result);
    }

    [Fact]
    public void Movement_Diagonal_DoesNotExceedSpeed()
    {
        Vector3 result =
            PlayerController.CalculateMovement(
                new Vector2(1, -1), 7.0f);

        Assert.True(
            Mathf.IsEqualApprox(result.Length(), 7.0f)
        );
    }

    [Fact]
    public void Gravity_ReducesVerticalVelocity()
    {
        float result =
            PlayerController.CalculateGravity(
                0.0f, 24.0f, 0.5f);

        Assert.Equal(-12.0f, result);
    }


    // TEST 5: S moves the character backward (+Z).
    [Fact]
    public void Movement_Backward_UsesCorrectSpeed()
    {
        Vector3 result =
            PlayerController.CalculateMovement(
                new Vector2(0, 1), 7.0f);

        Assert.Equal(new Vector3(0, 0, 7), result);
    }

    // TEST 6: A moves the character left (-X).
    [Fact]
    public void Movement_Left_UsesCorrectSpeed()
    {
        Vector3 result =
            PlayerController.CalculateMovement(
                new Vector2(-1, 0), 7.0f);

        Assert.Equal(new Vector3(-7, 0, 0), result);
    }

    // TEST 7: D moves the character right (+X).
    [Fact]
    public void Movement_Right_UsesCorrectSpeed()
    {
        Vector3 result =
            PlayerController.CalculateMovement(
                new Vector2(1, 0), 7.0f);

        Assert.Equal(new Vector3(7, 0, 0), result);
    }

    // TEST 8: Releasing movement input produces zero movement.
    [Fact]
    public void Movement_ReleasedInput_ReturnsZero()
    {
        Vector3 result =
            PlayerController.CalculateMovement(
                Vector2.Zero, 7.0f);

        Assert.Equal(Vector3.Zero, result);
    }

    // TEST 9: Gravity reduces upward velocity.
    [Fact]
    public void Gravity_SlowsUpwardMovement()
    {
        float result =
            PlayerController.CalculateGravity(
                9.0f, 24.0f, 0.1f);

        Assert.InRange(result, 6.599f, 6.601f);
    }

    // TEST 10: Gravity accelerates downward movement.
    [Fact]
    public void Gravity_AcceleratesFalling()
    {
        float result =
            PlayerController.CalculateGravity(
                -5.0f, 24.0f, 0.5f);

        Assert.Equal(-17.0f, result);
    }

    [Fact]
    public void Acceleration_GraduallyIncreasesVelocity()
    {
        float result = PlayerController.CalculateVelocityAxis(
            0f, 7f, 25f, 0.1f
        );

        Assert.Equal(2.5f, result, 3);
    }

    [Fact]
    public void Deceleration_GraduallyStopsPlayer()
    {
        float result = PlayerController.CalculateVelocityAxis(
            7f, 0f, 30f, 0.1f
        );

        Assert.Equal(4f, result, 3);
    }

    [Fact]
    public void Acceleration_DoesNotOvershootTarget()
    {
        float result = PlayerController.CalculateVelocityAxis(
            6f, 7f, 25f, 0.1f
        );

        Assert.Equal(7f, result, 3);
    }

}

