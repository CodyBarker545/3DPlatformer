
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
	private Vector3 _standingOffset;
	private Vector3 _ledgeOffset;

	public override void _Ready()
	{
		Input.MouseMode = Input.MouseModeEnum.Captured;

		_pitch = RotationDegrees.X;
		_standingOffset = Position;
		if (GetParent().GetParent() is CollisionObject3D player)
			AddExcludedObject(player.GetRid());
	}

	public void SetLedgeFocus(Vector3 outward, float weight)
	{
		Vector3 worldOffset = (outward * 0.16f + Vector3.Down * 0.28f) * weight;
		_ledgeOffset = ((Node3D)GetParent()).GlobalBasis.Inverse() * worldOffset;
	}

	public override void _PhysicsProcess(double delta)
	{
		float blend = 1f - Mathf.Exp(-14f * (float)delta);
		Position = Position.Lerp(_standingOffset + _ledgeOffset, blend);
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
				Mathf.Max(MinPitch, MaxPitch)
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
