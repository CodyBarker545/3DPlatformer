
using Godot;

public partial class ThirdPersonCamera : SpringArm3D
{
	[Export]
	public float MouseSensitivity { get; set; } = 0.15f;

	[Export]
	public float MinPitch { get; set; } = -60f;

	[Export]
	public float MaxPitch { get; set; } = 30f;

	private float _pitch = -15f;

	public override void _Ready()
	{
		GD.Print("ThirdPersonCamera initialized!");
		Input.MouseMode = Input.MouseModeEnum.Captured;

		_pitch = RotationDegrees.X;
	}

	public override void _UnhandledInput(InputEvent @event)
	{
		if (@event is InputEventMouseMotion mouseMotion
			&& Input.MouseMode == Input.MouseModeEnum.Captured)
		{
			RotateY(Mathf.DegToRad(
				-mouseMotion.Relative.X * MouseSensitivity
			));

			_pitch -= mouseMotion.Relative.Y * MouseSensitivity;

			_pitch = Mathf.Clamp(
				_pitch,
				MinPitch,
				MaxPitch
			);

			RotationDegrees = new Vector3(
				_pitch,
				RotationDegrees.Y,
				0
			);
		}

		if (@event.IsActionPressed("ui_cancel"))
		{
			Input.MouseMode = Input.MouseModeEnum.Visible;
		}

		if (@event is InputEventMouseButton mouseButton
			&& mouseButton.Pressed
			&& mouseButton.ButtonIndex == MouseButton.Left
			&& Input.MouseMode != Input.MouseModeEnum.Captured)
		{
			Input.MouseMode = Input.MouseModeEnum.Captured;
			GetViewport().SetInputAsHandled();
		}
	}
}
