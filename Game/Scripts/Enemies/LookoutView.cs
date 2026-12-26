using Godot;

/// <summary>Moves the Lookout's parts: dozy sweep, fright, stare, propeller and swaying cable. The model is built by build_lookout.py.</summary>
public partial class LookoutView : Node3D
{
    // Degrees. The model faces +Z, so a negative lid angle opens it. Zero is the half-shut lid of the drawing.
    private const float LidDozing = 5f;
    private const float LidWatching = -26f;
    private const float LidFrightened = -62f;
    private const float DozePitch = -10f;
    private const float DozeSweep = 38f;
    // How far the eye turns in its socket before the head has to help.
    private const float EyeYawLimit = 26f;
    private const float EyePitchLimit = 24f;

    private Lookout _lookout;
    private Node3D _head, _lid, _eye, _iris, _propeller;
    private MeshInstance3D _cable;
    private float _time;
    private float _fright;
    private float _yaw, _pitch;
    private float _headYaw, _headPitch;
    private float _lidAngle = LidDozing;

    /// <summary>The way the eye points, in the world.</summary>
    public Vector3 Gaze => _eye.GlobalBasis.Z.Normalized();

    /// <summary>His painted parts wear this. Its emission is the light he gives his own paint, so he does not vanish in shade.</summary>
    [Export] public Material Paint { get; set; }
    /// <summary>The lit rim, with the ink line behind it.</summary>
    [Export] public Material Edge { get; set; }

    public override void _Ready()
    {
        _lookout = GetParent<Lookout>();
        Ink.Paint(this, Paint);
        Ink.Outline(this, Edge);
        _head = GetNode<Node3D>("Head");
        _lid = _head.GetNode<Node3D>("Model/Lid");
        _eye = _head.GetNode<Node3D>("Model/Eye");
        _iris = _eye.GetNode<Node3D>("Iris");
        _propeller = _head.GetNode<Node3D>("Model/Propeller");
        _cable = _head.GetNode<MeshInstance3D>("Model/Cable");
    }

    public override void _Process(double delta)
    {
        float step = (float)delta;
        _time += step;
        if (_lookout.IsDying)
        {
            Scale = _lookout.WasStomped ? new Vector3(1.4f, 0.35f, 1.4f) : new Vector3(0.8f, 0.8f, 1.25f);
            _propeller.RotateObjectLocal(Vector3.Up, step * 5f);
            return;
        }

        bool startled = _lookout.Mood == LookoutBrain.Mood.Startled;
        bool dozing = _lookout.Mood == LookoutBrain.Mood.Doze;
        // Jumps to full, then settles as he collects himself.
        _fright = startled ? Mathf.MoveToward(_fright, 1f, step * 14f) : Mathf.MoveToward(_fright, 0f, step * 3f);

        Look(dozing, step);
        // Rocks like a kicked lamp, and forgets to fly for a moment.
        float wobble = Mathf.Sin(_time * 26f) * _fright;
        RotationDegrees = new Vector3(Mathf.Cos(_time * 19f) * 10f * _fright, 0f, wobble * 24f + Mathf.Sin(_time * 1.7f) * 4f);
        Position = Vector3.Down * (Mathf.Abs(Mathf.Sin(_time * 9f)) * 0.16f * _fright);

        // Dozing, the lid keeps sinking and catching itself.
        float lid = startled ? LidFrightened : dozing ? LidDozing + Mathf.Sin(_time * 1.3f) * 6f : LidWatching;
        _lidAngle = Mathf.MoveToward(_lidAngle, lid, step * (startled ? 1200f : 160f));
        _lid.RotationDegrees = new Vector3(_lidAngle, 0f, 0f);
        // Flattens as it shrinks, so the edge stays on the eyeball.
        float iris = 1f - 0.45f * _fright;
        _iris.Scale = new Vector3(iris, iris, iris * iris);
        _propeller.RotateObjectLocal(Vector3.Up, step * Mathf.Lerp(dozing ? 13f : 20f, 45f, _fright));
        _cable.SetBlendShapeValue(0, Mathf.Sin(_time * 1.9f) * 0.4f - wobble * 0.9f);
        _cable.SetBlendShapeValue(1, Mathf.Sin(_time * 2.3f) * 0.3f);
    }

    // The eye leads and the head swings round after it.
    private void Look(bool dozing, float step)
    {
        float yaw = Mathf.DegToRad(Mathf.Sin(_time * 0.8f) * DozeSweep);
        float pitch = Mathf.DegToRad(DozePitch);
        float eyeRate = 3f, headRate = 2f;
        if (!dozing && _lookout.PlayerChest is Vector3 chest)
        {
            Vector3 toPlayer = _lookout.GlobalBasis.Inverse() * (chest - _head.GlobalPosition);
            yaw = Mathf.Atan2(-toPlayer.X, -toPlayer.Z);
            pitch = Mathf.Atan2(toPlayer.Y, new Vector2(toPlayer.X, toPlayer.Z).Length());
            eyeRate = 18f;
            headRate = 6f;
        }
        float easing = 1f - Mathf.Exp(-eyeRate * step);
        _yaw = Mathf.LerpAngle(_yaw, yaw, easing);
        _pitch = Mathf.Lerp(_pitch, pitch, easing);

        float yawLimit = Mathf.DegToRad(EyeYawLimit);
        float pitchLimit = Mathf.DegToRad(EyePitchLimit);
        float follow = 1f - Mathf.Exp(-headRate * step);
        _headYaw = Mathf.LerpAngle(_headYaw, _yaw, follow);
        _headPitch = Mathf.Lerp(_headPitch, _pitch * 0.5f, follow);
        // Never let the eye roll out of sight: the head is dragged along instead.
        float eyeYaw = Mathf.Clamp(Mathf.AngleDifference(_headYaw, _yaw), -yawLimit, yawLimit);
        float eyePitch = Mathf.Clamp(_pitch - _headPitch, -pitchLimit, pitchLimit);
        _headYaw = _yaw - eyeYaw;
        _headPitch = _pitch - eyePitch;
        _head.Rotation = new Vector3(_headPitch, _headYaw, 0f);
        _eye.Rotation = new Vector3(-eyePitch, eyeYaw, 0f);
    }
}
