using Godot;

/// <summary>Moves the Stapler's jaw and squashes its body. Model built by build_office_robot.py; it faces +Z, so a positive tilt is forward.</summary>
public partial class StaplerView : Node3D
{
    // Degrees from the pose it was modeled in, where the jaw hangs open.
    private const float JawShut = 14f;
    private const float JawWide = -20f;

    private Stapler _stapler;
    private Node3D _model, _jaw;
    private float _time, _bite, _jawAngle, _tilt;

    /// <summary>How far the jaw is turned, in degrees. JawShut is closed.</summary>
    public float JawAngle => _jawAngle;

    [Export] public Material Paint { get; set; }
    /// <summary>The lit rim.</summary>
    [Export] public Material Edge { get; set; }

    public override void _Ready()
    {
        _stapler = GetParent<Stapler>();
        _model = GetNode<Node3D>("Model");
        Ink.Paint(this, Paint);
        Ink.Outline(this, Edge);
        _jaw = (Node3D)_model.FindChild("Jaw", true, false);
        _stapler.Blocked += () => _bite = 1f;
    }

    public override void _Process(double delta)
    {
        float step = (float)delta;
        _time += step;
        _bite = Mathf.MoveToward(_bite, 0f, step * 5f);
        if (_stapler.IsDying)
        {
            Scale = new Vector3(1.3f, 0.35f, 1.2f);
            _jaw.RotationDegrees = new Vector3(JawShut, 0f, 0f);
            return;
        }

        float t = _stapler.Progress, jaw = 0f, tilt = 0f, squash = 0f, sway = 0f, quick = 14f;
        switch (_stapler.Mood)
        {
            case StaplerBrain.Mood.Idle:
                // Chews slowly.
                jaw = 6f + Mathf.Sin(_time * 2f) * 6f;
                break;
            case StaplerBrain.Mood.Crouch:
                squash = 0.34f * Mathf.SmoothStep(0f, 0.7f, t);
                jaw = JawShut * (1f - t);
                sway = Mathf.Sin(_time * 50f) * 2f * t;
                break;
            case StaplerBrain.Mood.Hop:
                // Nose up as it rises, nose down and mouth wide as it drops.
                float fall = Mathf.Clamp(-_stapler.Velocity.Y / 10f, -1f, 1f);
                tilt = fall * 16f;
                jaw = Mathf.Lerp(0f, JawWide, (fall + 1f) * 0.5f);
                squash = -0.12f * Mathf.Abs(fall);
                break;
            case StaplerBrain.Mood.Snap:
                jaw = JawShut;
                squash = 0.25f * Mathf.Exp(-t * 6f) * Mathf.Cos(t * 12f);
                quick = 60f;
                break;
            case StaplerBrain.Mood.Rest:
                // Shut, then hangs open, panting.
                float pant = Mathf.SmoothStep(0.12f, 0.35f, t);
                jaw = Mathf.Lerp(JawShut, -6f + Mathf.Sin(_time * 11f) * 6f, pant);
                squash = 0.25f * Mathf.Exp(-t * 20f) * Mathf.Cos(t * 40f) + 0.04f * Mathf.Sin(_time * 11f) * pant;
                quick = 60f;
                break;
        }

        float blend = 1f - Mathf.Exp(-quick * step);
        _jawAngle = Mathf.Lerp(Mathf.Lerp(_jawAngle, jaw, blend), JawShut, _bite);
        _tilt = Mathf.Lerp(_tilt, tilt, blend);
        _jaw.RotationDegrees = new Vector3(_jawAngle, 0f, 0f);
        _model.RotationDegrees = new Vector3(_tilt, 180f, 0f);
        RotationDegrees = new Vector3(0f, 0f, sway);
        Scale = new Vector3(1f + squash * 0.4f, 1f - squash, 1f + squash * 0.3f);
    }
}
