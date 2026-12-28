using System.Collections.Generic;
using Godot;

/// <summary>
/// The camera behind the frog. The player's mouse turns it, and a slide does when the mouse rests. This only chooses where along that view it stands: it moves in
/// at once for anything solid, drifts back out, slides along floors and roofs, and rises when squeezed so the frog stays in view.
/// SeeThrough clears away things that are not solid. In the open it is exactly SpringLength behind him.
/// </summary>
public partial class ThirdPersonCamera : SpringArm3D
{
	/// <summary>Metres behind him in the open. The arm's own length, listed here so F1 shows it.</summary>
	[Export(PropertyHint.Range, "3,12,0.1")]
	public float Distance { get => SpringLength; set => SpringLength = value; }

	[Export]
	public float MouseSensitivity { get; set; } = 0.15f;

	[Export]
	public float MinPitch { get; set; } = -60f;

	[Export]
	public float MaxPitch { get; set; } = 30f;

	/// <summary>Closer than this to the line from his feet to the middle of his head, he is not drawn, so the view is never from
	/// inside him. His shadow stays.</summary>
	[Export(PropertyHint.Range, "0,3,0.05")]
	public float HideBodyDistance { get; set; } = 0.55f;

	/// <summary>How fast it drifts back out once there is room. Lower is calmer.</summary>
	[Export(PropertyHint.Range, "0.5,15,0.1")]
	public float EaseOut { get; set; } = 2.5f;

	/// <summary>How fast it moves in when something is about to come between. Solid things already there never wait for this.</summary>
	[Export(PropertyHint.Range, "2,40,0.5")]
	public float EaseIn { get; set; } = 14f;

	/// <summary>Seconds it stays in before it starts to drift out.</summary>
	[Export(PropertyHint.Range, "0,1,0.05")]
	public float EaseOutDelay { get; set; } = 0.2f;

	/// <summary>Metres it rises to look over his hat when a wall is right behind him.</summary>
	[Export(PropertyHint.Range, "0,2,0.05")]
	public float SqueezeRise { get; set; } = 0.5f;

	/// <summary>It starts to rise when it is closer than this, in metres.</summary>
	[Export(PropertyHint.Range, "0.5,5,0.1")]
	public float SqueezeFrom { get; set; } = 2.2f;

	/// <summary>How far to each side it looks for walls about to come between, in metres. 0 waits until they do.</summary>
	[Export(PropertyHint.Range, "0,3,0.1")]
	public float LookAhead { get; set; } = 1.8f;

	/// <summary>Things that are not solid fade this close to the line between camera and frog, in metres. 0 turns it off.</summary>
	[Export(PropertyHint.Range, "0,2,0.05")]
	public float FadeRadius { get; set; } = 0.8f;

	/// <summary>Metres the view dips for a heavy push. 0 turns it off.</summary>
	[Export(PropertyHint.Range, "0,0.3,0.01")]
	public float CameraBump { get; set; } = 0.08f;

	private const float BumpFade = 13f, BumpSpeed = 34f, BumpEnd = 0.4f;
	private const double MouseRest = 0.6; // Seconds after the mouse moved before anything else may turn the view.
	private const float ShowBodyMargin = 0.05f;
	private const float BodyBottom = 0.2f;
	private const float HeadMiddle = 0.1f; // Above the head bone. Hat and all it is about 0.4 m round this.
	private const float SlideRate = 12f;
	private const float FloorNormal = 0.5f;
	private const float RoofNormal = -0.3f;
	private const float Skin = 0.02f;
	private const float LowInFrame = 24f, HighInFrame = 12f; // Degrees his neck may be under and over the middle of the picture when it slides.
	private const float Teleport = 3f; // Metres in one step. Nothing in play is this fast.

	/// <summary>True while the camera is too close to draw the frog.</summary>
	public bool BodyHidden { get; private set; }

	private readonly List<(GeometryInstance3D Mesh, GeometryInstance3D.ShadowCastingSetting Shadow)> _body = [];
	private readonly CameraBoom _boom = new();
	private Node3D _player;
	private Node3D _headBone;
	private Camera3D _camera;
	private Vector3 _standingOffset;
	private Vector3 _ledgeOffset;
	private PhysicsShapeQueryParameters3D _query;
	private Vector3 _lastPivot;
	private Vector3 _lastBack;
	private float _startPitch;
	private bool _snap = true;
	private float _ledgeWeight;
	private double _mouseMoved = double.NegativeInfinity;
	private double _clock;
	private float _bump, _bumpTime;

	public override void _Ready()
	{
		Input.MouseMode = Input.MouseModeEnum.Captured;

		_startPitch = RotationDegrees.X;
		_standingOffset = Position;
		_player = GetParent().GetParent<Node3D>();
		_headBone = _player.GetNode<Node3D>("VisualRoot/MouthAttachment");
		_query = new PhysicsShapeQueryParameters3D();
		if (_player is CollisionObject3D player)
		{
			AddExcludedObject(player.GetRid());
			_query.Exclude = [player.GetRid()];
		}
		_camera = GetNode<Camera3D>("Camera3D");
		foreach (Node mesh in _player.GetNode("VisualRoot").FindChildren("*", "GeometryInstance3D", true, false))
			_body.Add(((GeometryInstance3D)mesh, ((GeometryInstance3D)mesh).CastShadow));
		AddChild(new SeeThrough { Name = "SeeThrough" });
	}

	public override void _ExitTree()
	{
		_query?.Dispose();
	}

	public override void _Process(double delta)
	{
		// The mouse may have turned it since the last physics step. Follow at once, and stay out of walls.
		if (!GlobalBasis.Z.IsEqualApprox(_lastBack))
			Place(0f);
		HideBody();
	}

	private void HideBody()
	{
		Vector3 camera = _camera.GlobalPosition;
		Vector3 body = _player.GlobalPosition, head = _headBone.GlobalPosition + Vector3.Up * HeadMiddle;
		// Upside down in a somersault his head can be below the bottom of his body.
		body.Y = Mathf.Clamp(camera.Y, Mathf.Min(body.Y + BodyBottom, head.Y), Mathf.Max(body.Y + BodyBottom, head.Y));
		// Showing him again takes a little more room than hiding him, so he does not flicker at the edge.
		float limit = HideBodyDistance + (BodyHidden ? ShowBodyMargin : 0f);
		bool hide = HideBodyDistance > 0f && _camera.Current && Mathf.Min(camera.DistanceTo(body), camera.DistanceTo(head)) < limit;
		if (hide == BodyHidden)
			return;

		BodyHidden = hide;
		foreach (var (mesh, shadow) in _body)
			mesh.CastShadow = hide ? GeometryInstance3D.ShadowCastingSetting.ShadowsOnly : shadow;
	}

	public void SetLedgeFocus(Vector3 outward, float weight)
	{
		_ledgeWeight = Mathf.Clamp(weight, 0f, 1f);
		Vector3 worldOffset = (outward * 0.16f + Vector3.Down * 0.28f) * weight;
		_ledgeOffset = ((Node3D)GetParent()).GlobalBasis.Inverse() * worldOffset;
	}

	/// <summary>One quick dip and back, to feel a push. It moves the picture, not the camera, so walls do not matter.</summary>
	public void Bump(float strength) => (_bump, _bumpTime) = (strength, 0f);

	/// <summary>Swings round to look along this way, unless the player has just turned the view himself. Higher rate is quicker.</summary>
	public void Follow(Vector3 way, float rate, float delta)
	{
		if (rate <= 0f || _clock - _mouseMoved < MouseRest || new Vector2(way.X, way.Z).LengthSquared() < 4f)
			return;
		way = ((Node3D)GetParent()).GlobalBasis.Inverse() * way;
		float yaw = Mathf.LerpAngle(Rotation.Y, Mathf.Atan2(-way.X, -way.Z), 1f - Mathf.Exp(-rate * delta));
		Rotation = Rotation with { Y = yaw };
	}

	/// <summary>Turns the view to look along this way, level with how the level started. Only for putting him back somewhere.</summary>
	public void LookAlong(Vector3 way)
	{
		way.Y = 0f;
		if (way.LengthSquared() > 0.0001f)
		{
			way = ((Node3D)GetParent()).GlobalBasis.Inverse() * way;
			RotationDegrees = new Vector3(_startPitch, Mathf.RadToDeg(Mathf.Atan2(-way.X, -way.Z)), 0f);
		}
		_snap = true;
	}

	public override void _PhysicsProcess(double delta)
	{
		_clock += delta;
		float blend = 1f - Mathf.Exp(-14f * (float)delta);
		Position = Position.Lerp(_standingOffset + _ledgeOffset, blend);
		Place((float)delta);
		if (_bump > 0f)
		{
			_bumpTime += (float)delta;
			_camera.VOffset = _bumpTime < BumpEnd
				? -CameraBump * _bump * Mathf.Exp(-BumpFade * _bumpTime) * Mathf.Sin(BumpSpeed * _bumpTime) * 1.6f : 0f;
			if (_bumpTime >= BumpEnd)
				_bump = 0f;
		}
	}

	// SpringArm3D has just put the camera at the first thing it hit. This moves it to the eased place.
	private void Place(float delta)
	{
		if (_camera.TopLevel || Shape == null)
			return;
		Vector3 pivot = GlobalPosition, back = GlobalBasis.Z.Normalized();
		_query.CollisionMask = CollisionMask;

		(float distance, float slide) = Room(pivot, back);
		if (_snap || pivot.DistanceTo(_lastPivot) > Teleport)
			_boom.Snap(distance, slide);
		else
		{
			if (Mathf.IsEqualApprox(distance, SpringLength))
				distance = AheadOf(pivot, back, slide);
			_boom.Advance(distance, slide, (back.Y - _lastBack.Y) * _boom.Distance, delta,
				new CameraBoom.Settings(EaseIn, EaseOut, EaseOutDelay, SlideRate));
		}
		_snap = false;
		_lastPivot = pivot;
		_lastBack = back;

		// Easing must never leave it inside something.
		Vector3 reach = back * _boom.Distance + Vector3.Up * _boom.Slide;
		float free = Free(pivot, reach);
		if (free < 1f && !Mathf.IsEqualApprox(slide, _boom.Slide))
		{
			Vector3 slid = back * _boom.Distance + Vector3.Up * slide;
			float slidFree = Free(pivot, slid);
			if (slidFree > free)
			{
				(reach, free) = (slid, slidFree);
				_boom.Stop(_boom.Distance, slide, EaseOutDelay);
			}
		}
		if (free < 1f)
			_boom.Stop(_boom.Distance * free, _boom.Slide * free, EaseOutDelay);
		reach *= free;
		// Up first and then back, because a wall that leans in stops a straight rise behind him.
		// Not on a ledge: there the view drops to look under the lip.
		Vector3 rise = Vector3.Up * CameraBoom.Rise(reach.Length(), SqueezeFrom, SqueezeRise) * (1f - _ledgeWeight);
		Vector3 over = pivot;
		if (rise.Y > 0.001f)
		{
			over += rise * Free(pivot, rise);
			reach *= Free(over, reach);
		}
		_camera.Position = GlobalTransform.AffineInverse() * (over + reach);
	}

	// The furthest place it can stand: straight back, or along the floor or roof it meets.
	private (float Distance, float Slide) Room(Vector3 pivot, Vector3 back)
	{
		float free = Free(pivot, back * SpringLength);
		if (free >= 1f)
			return (SpringLength, 0f);
		(float, float) direct = (SpringLength * free, 0f);
		var level = new Vector3(back.X, 0f, back.Z);
		float run = level.Length(); // Cosine of the pitch.
		if (run < 0.3f)
			return direct;
		level /= run;
		Vector3 hit = pivot + back * (SpringLength * free);
		Vector3 at = hit, way = back;
		float left = SpringLength * run * (1f - free);
		for (int i = 0; i < 3 && left > 0.05f; i++)
		{
			Vector3 normal = NormalAt(at + way * 0.05f);
			if (normal.Y < FloorNormal && normal.Y > RoofNormal)
				break;
			way = level + Vector3.Up * Mathf.Clamp(-normal.Dot(level) / normal.Y, -1.5f, 1.5f);
			at += normal * Skin;
			float part = Free(at, way * left);
			at += way * left * part;
			left *= 1f - part;
		}
		// Not so far that he leaves the picture.
		float pitch = Mathf.Asin(Mathf.Clamp(-back.Y, -1f, 1f));
		bool Good(Vector3 to) => CameraBoom.InFrame((to - pivot).Dot(level), to.Y - pivot.Y, pitch,
			Mathf.DegToRad(LowInFrame), Mathf.DegToRad(HighInFrame));
		if (!Good(at))
		{
			float low = 0f, high = 1f;
			for (int i = 0; i < 7; i++)
			{
				float middle = (low + high) * 0.5f;
				if (Good(hit.Lerp(at, middle))) low = middle;
				else high = middle;
			}
			at = hit.Lerp(at, low);
		}
		Vector3 reach = at - pivot;
		reach *= Free(pivot, reach);
		if (reach.Length() < SpringLength * free + 0.1f)
			return direct;
		float distance = reach.Dot(level) / run;
		return (distance, reach.Y - back.Y * distance);
	}

	// Walls a little to the side count a little, so it is already moving in when one comes between.
	private float AheadOf(Vector3 pivot, Vector3 back, float slide)
	{
		const int steps = 3;
		float nearest = SpringLength;
		if (LookAhead <= 0f)
			return nearest;
		Vector3 reach = back * SpringLength + Vector3.Up * slide;
		for (int i = 1; i <= steps; i++)
			foreach (float side in new[] { -1f, 1f })
			{
				float off = LookAhead * i / steps;
				float free = Free(pivot, reach + GlobalBasis.X * side * off);
				float share = i / (steps + 1f);
				nearest = Mathf.Min(nearest, SpringLength * Mathf.Lerp(free, 1f, share * share));
			}
		return nearest;
	}

	private float Free(Vector3 from, Vector3 motion)
	{
		_query.Shape = Shape;
		_query.Transform = new Transform3D(Basis.Identity, from);
		_query.Motion = motion;
		float[] parts = GetWorld3D().DirectSpaceState.CastMotion(_query);
		return parts.Length > 0 ? parts[0] : 1f;
	}

	private Vector3 NormalAt(Vector3 at)
	{
		_query.Shape = Shape;
		_query.Transform = new Transform3D(Basis.Identity, at);
		_query.Motion = Vector3.Zero;
		using var rest = GetWorld3D().DirectSpaceState.GetRestInfo(_query);
		return rest.Count > 0 ? rest["normal"].AsVector3() : Vector3.Zero;
	}

	public override void _UnhandledInput(InputEvent @event)
	{
		if (@event is InputEventMouseMotion mouseMotion
			&& Input.MouseMode == Input.MouseModeEnum.Captured)
		{
			_mouseMoved = _clock;
			float pitch = RotationDegrees.X;
			RotateY(Mathf.DegToRad(
				-mouseMotion.Relative.X * MouseSensitivity
			));

			pitch -= mouseMotion.Relative.Y * MouseSensitivity;

			pitch = Mathf.Clamp(
				pitch,
				MinPitch,
				Mathf.Max(MinPitch, MaxPitch)
			);

			RotationDegrees = new Vector3(
				pitch,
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
