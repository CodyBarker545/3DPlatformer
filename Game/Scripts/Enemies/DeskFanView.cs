using Godot;

/// <summary>Spins the Desk Fan's blades, nods its head and shows its wind. Model built by build_office_robot.py; it faces +Z.</summary>
public partial class DeskFanView : Node3D
{
    // Turns a second.
    private const float IdleSpin = 0.5f;
    private const float FullSpin = 7f;
    private const float Droop = 34f;

    private DeskFan _fan;
    private Node3D _model, _blades, _cage, _hub, _leftLeg, _rightLeg;
    private CpuParticles3D _wind;
    private float _time, _spin, _angle, _nod, _jolt;

    /// <summary>Turns a second the blades make now.</summary>
    public float Spin => _spin;

    [Export] public Material Paint { get; set; }
    /// <summary>The lit rim.</summary>
    [Export] public Material Edge { get; set; }

    public override void _Ready()
    {
        _fan = GetParent<DeskFan>();
        _model = GetNode<Node3D>("Model");
        Ink.Paint(this, Paint);
        Ink.Outline(_model, Edge);
        _blades = Part("Blades");
        _cage = Part("Cage");
        _hub = Part("Hub");
        _leftLeg = Part("LeftLeg");
        _rightLeg = Part("RightLeg");
        _wind = GetNode<CpuParticles3D>("Wind");
        // The streaks fly as far and as wide as the wind really blows.
        _wind.Spread = _fan.WindAngle;
        _wind.InitialVelocityMax = _fan.WindReach / (float)_wind.Lifetime;
        _wind.InitialVelocityMin = _wind.InitialVelocityMax * 0.8f;
        _fan.Blocked += () => _jolt = 1f;
        _spin = IdleSpin;
    }

    private Node3D Part(string name) => (Node3D)_model.FindChild(name, true, false);

    public override void _Process(double delta)
    {
        float step = (float)delta;
        _time += step;
        _jolt = Mathf.MoveToward(_jolt, 0f, step * 4f);
        if (_fan.IsDying)
        {
            Scale = new Vector3(1.3f, 0.35f, 1.3f);
            _wind.Emitting = false;
            return;
        }

        float t = _fan.Progress, spin = IdleSpin, nod = 0f, lean = 0f, shake = 0f;
        switch (_fan.Mood)
        {
            case DeskFanBrain.Mood.Idle:
                nod = 12f + Mathf.Sin(_time * 1.4f) * 5f; // Nods off.
                break;
            case DeskFanBrain.Mood.WindUp:
                spin = Mathf.Lerp(IdleSpin, FullSpin, t * t);
                lean = -12f * Mathf.SmoothStep(0f, 1f, t); // Draws back for a breath.
                shake = 1.5f * t;
                break;
            case DeskFanBrain.Mood.Blow:
                spin = FullSpin;
                lean = 7f * _fan.Strength;
                shake = 1f;
                break;
            case DeskFanBrain.Mood.Droop:
                spin = Mathf.Lerp(2f, 0f, t);
                nod = Droop + Mathf.Sin(_time * 9f) * 3f; // Panting.
                break;
        }

        _spin = Mathf.Lerp(_spin, spin, 1f - Mathf.Exp(-9f * step));
        _nod = Mathf.Lerp(_nod, nod, 1f - Mathf.Exp(-9f * step));
        _wind.Emitting = _fan.Strength > 0.3f;
        // Head, cage and blades share one pivot, so they nod together.
        var head = new Basis(Vector3.Right, Mathf.DegToRad(_nod + 20f * _jolt * Mathf.Sin(_time * 45f)));
        _cage.Basis = _hub.Basis = head;
        _angle = Mathf.Wrap(_angle + _spin * Mathf.Tau * step, 0f, Mathf.Tau);
        _blades.Basis = head * new Basis(Vector3.Back, _angle);
        // Its feet stay flat while it leans.
        _model.RotationDegrees = new Vector3(-lean, 180f, Mathf.Sin(_time * 60f) * shake);
        _leftLeg.RotationDegrees = _rightLeg.RotationDegrees = new Vector3(-lean, 0f, 0f);
    }
}
