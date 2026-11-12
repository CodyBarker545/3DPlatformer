
using Xunit;
using Godot;

public class CameraRelativeMovementTests
{
    private const float Speed = 7.0f;

    [Fact]
    public void NoInput_ReturnsZero()
    {
        Vector3 result =
            PlayerController.CalculateCameraRelativeMovement(
                Vector2.Zero,
                Vector3.Right,
                Vector3.Forward,
                Speed
            );

        Assert.Equal(Vector3.Zero, result);
    }

    [Fact]
    public void Forward_UsesCameraDirection()
    {
        Vector3 result =
            PlayerController.CalculateCameraRelativeMovement(
                new Vector2(0, -1),
                Vector3.Right,
                Vector3.Forward,
                Speed
            );

        Assert.Equal(new Vector3(0, 0, -7), result);
    }

    [Fact]
    public void RotatedCamera_ChangesMovementDirection()
    {
        Vector3 result =
            PlayerController.CalculateCameraRelativeMovement(
                new Vector2(0, -1),
                Vector3.Back,
                Vector3.Right,
                Speed
            );

        Assert.Equal(new Vector3(7, 0, 0), result);
    }

    [Fact]
    public void DiagonalMovement_DoesNotExceedSpeed()
    {
        Vector3 result =
            PlayerController.CalculateCameraRelativeMovement(
                new Vector2(1, -1),
                Vector3.Right,
                Vector3.Forward,
                Speed
            );

        Assert.True(
            Mathf.IsEqualApprox(result.Length(), Speed)
        );
    }

    [Fact]
    public void CameraTilt_DoesNotCauseVerticalMovement()
    {
        Vector3 result =
            PlayerController.CalculateCameraRelativeMovement(
                new Vector2(0, -1),
                Vector3.Right,
                new Vector3(0, -0.5f, -1),
                Speed
            );

        Assert.Equal(0f, result.Y);
        Assert.Equal(-7f, result.Z);
    }
}
