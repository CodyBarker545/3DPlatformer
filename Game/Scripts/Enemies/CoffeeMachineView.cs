using Godot;

/// <summary>
/// Moves the Coffee Machine's arms and legs, and turns it red and steaming as it heats up.
/// Model built by build_office_robot.py; it faces +Z, so a positive tilt is forward.
/// </summary>
public partial class CoffeeMachineView : Node3D
{
    // Orange-red, never pink: pink means "shoot this", and hot is when he must not.
    private static readonly Color Hot = new(1f, 0.2f, 0f);
    private static readonly Color HotPaint = new(1f, 0.42f, 0.2f);

    private CoffeeMachine _machine;
    private Node3D _model, _leftArm, _rightArm, _leftLeg, _rightLeg;
    private CpuParticles3D _steam;
    private StandardMaterial3D _paint;
    private Color _cool;
    private float _time, _stride, _blink, _jolt;

    /// <summary>How red it is, from 0 to 1.</summary>
    public float Heat { get; private set; }

    [Export] public StandardMaterial3D Paint { get; set; }
    /// <summary>The lit rim.</summary>
    [Export] public Material Edge { get; set; }

    public override void _Ready()
    {
        _machine = GetParent<CoffeeMachine>();
        _model = GetNode<Node3D>("Model");
        // Its own copy, as each one heats up by itself.
        _paint = (StandardMaterial3D)Paint.Duplicate();
        _cool = _paint.Emission;
        Ink.Paint(this, _paint);
        Ink.Outline(this, Edge);
        _leftArm = Part("LeftArm");
        _rightArm = Part("RightArm");
        _leftLeg = Part("LeftLeg");
        _rightLeg = Part("RightLeg");
        _steam = GetNode<CpuParticles3D>("Steam");
        _machine.Blocked += () => _jolt = 1f;
        _machine.Exploded += Flash;
    }

    private Node3D Part(string name) => (Node3D)_model.FindChild(name, true, false);

    public override void _Process(double delta)
    {
        float step = (float)delta;
        _time += step;
        _jolt = Mathf.MoveToward(_jolt, 0f, step * 4f);
        if (_machine.IsDying)
        {
            Scale = new Vector3(1.35f, 0.35f, 1.35f);
            return;
        }

        float t = _machine.Progress, tilt = 0f, roll = 0f, arms = 0f, legs = 0f, swell = 0f;
        switch (_machine.Mood)
        {
            case CoffeeMachineBrain.Mood.Idle:
                // Too much coffee: it never stands quite still.
                roll = Mathf.Sin(_time * 31f) * 0.7f;
                arms = Mathf.Sin(_time * 1.7f) * 6f;
                break;
            case CoffeeMachineBrain.Mood.Boil:
                Heat = 0.45f * t;
                roll = Mathf.Sin(_time * 55f) * 4f * t;
                arms = -150f * Mathf.SmoothStep(0f, 0.6f, t) + Mathf.Sin(_time * 40f) * 10f * t;
                swell = 0.06f * t;
                break;
            case CoffeeMachineBrain.Mood.Chase:
                // Blinks faster and faster.
                _blink += step * Mathf.Lerp(3f, 12f, t);
                Heat = Mathf.Lerp(0.35f, 1f, 0.5f + 0.5f * Mathf.Sin(_blink * Mathf.Tau));
                _stride += step * 24f;
                legs = 48f;
                tilt = 9f;
                roll = Mathf.Sin(_stride) * 6f;
                arms = -150f + Mathf.Sin(_stride * 1.3f) * 25f;
                swell = Mathf.Lerp(0.06f, 0.22f, t * t);
                break;
        }

        _steam.Emitting = _machine.Mood != CoffeeMachineBrain.Mood.Idle;
        _paint.Emission = _cool.Lerp(Hot, Heat);
        _paint.EmissionEnergyMultiplier = Mathf.Lerp(Paint.EmissionEnergyMultiplier, 1.5f, Heat);
        _paint.AlbedoColor = Colors.White.Lerp(HotPaint, Heat);
        _leftArm.RotationDegrees = new Vector3(arms, 0f, 8f);
        _rightArm.RotationDegrees = new Vector3(arms * 0.95f, 0f, -8f);
        _leftLeg.RotationDegrees = new Vector3(Mathf.Sin(_stride) * legs, 0f, 0f);
        _rightLeg.RotationDegrees = new Vector3(-Mathf.Sin(_stride) * legs, 0f, 0f);
        RotationDegrees = new Vector3(-tilt, 0f, roll);
        Scale = new Vector3(1f + swell, 1f + swell * 0.5f - 0.25f * _jolt, 1f + swell);
    }

    // A ball as big as the burst really is, left behind in the level.
    private void Flash()
    {
        var paint = new StandardMaterial3D
        {
            ShadingMode = BaseMaterial3D.ShadingModeEnum.Unshaded, Transparency = BaseMaterial3D.TransparencyEnum.Alpha,
            AlbedoColor = new Color(1f, 0.62f, 0.2f, 0.75f)
        };
        var ball = new MeshInstance3D
        {
            Name = "BlastFlash", Mesh = new SphereMesh { Radius = 1f, Height = 2f, Material = paint },
            CastShadow = GeometryInstance3D.ShadowCastingSetting.Off, Scale = Vector3.One * _machine.BlastRadius * 0.3f
        };
        _machine.GetParent().AddChild(ball);
        ball.GlobalPosition = _machine.Center;
        Tween tween = ball.CreateTween();
        tween.TweenProperty(ball, "scale", Vector3.One * _machine.BlastRadius, 0.1).SetEase(Tween.EaseType.Out).SetTrans(Tween.TransitionType.Cubic);
        tween.TweenProperty(paint, "albedo_color:a", 0f, 0.25);
        tween.TweenCallback(Callable.From(ball.QueueFree));
    }
}
