
using System.Collections.Generic;
using Godot;

public partial class ThirdPersonCamera : SpringArm3D
{
	[Export]
	public float MouseSensitivity { get; set; } = 0.15f;

	[Export]
	public float MinPitch { get; set; } = -60f;

	[Export]
	public float MaxPitch { get; set; } = 30f;

	/// <summary>Closer to his body than this, he is not drawn, so the view is never from inside him. His shadow stays.</summary>
	[Export(PropertyHint.Range, "0,3,0.05")]
	public float HideBodyDistance { get; set; } = 1f;

	private const float ShowBodyMargin = 0.2f;
	private const float BodyBottom = 0.2f;
	private const float BodyTop = 1.5f;

	/// <summary>True while the camera is too close to draw the frog.</summary>
	public bool BodyHidden { get; private set; }

	private readonly List<(GeometryInstance3D Mesh, GeometryInstance3D.ShadowCastingSetting Shadow)> _body = [];
	private Node3D _player;
	private Camera3D _camera;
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
		_player = GetParent().GetParent<Node3D>();
		_camera = GetNode<Camera3D>("Camera3D");
		foreach (Node mesh in _player.GetNode("VisualRoot").FindChildren("*", "GeometryInstance3D", true, false))
			_body.Add(((GeometryInstance3D)mesh, ((GeometryInstance3D)mesh).CastShadow));
	}

	public override void _Process(double delta)
	{
		Vector3 camera = _camera.GlobalPosition;
		Vector3 body = _player.GlobalPosition;
		body.Y = Mathf.Clamp(camera.Y, body.Y + BodyBottom, body.Y + BodyTop);
		// Showing him again takes a little more room than hiding him, so he does not flicker at the edge.
		float limit = HideBodyDistance + (BodyHidden ? ShowBodyMargin : 0f);
		bool hide = HideBodyDistance > 0f && _camera.Current && camera.DistanceTo(body) < limit;
		if (hide == BodyHidden)
			return;

		BodyHidden = hide;
		foreach (var (mesh, shadow) in _body)
			mesh.CastShadow = hide ? GeometryInstance3D.ShadowCastingSetting.ShadowsOnly : shadow;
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
