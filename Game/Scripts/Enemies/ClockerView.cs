using Godot;

/// <summary>Moves the Clocker's parts: shuffle, eyelid, fright and squash. The model is built by build_clocker.py.</summary>
public partial class ClockerView : Node3D
{
    // Degrees. The model faces +Z, so a positive tilt is forward.
    private const float LidOpen = -82f;
    private const float LidMoping = 9f;
    private const float LidLaughing = -30f;
    private const float Laughs = 4f;

    private Clocker _clocker;
    private Node3D _hull, _lid, _leftLeg, _rightLeg, _pupil;
    private Vector3 _hullRest, _leftRest, _rightRest;
    private float _stride;
    private float _laugh = -1f;

    /// <summary>True while he laughs at the frog he just bumped.</summary>
    public bool IsLaughing => _laugh >= 0f;

    private float _lidAngle = LidMoping;

    /// <summary>His painted parts wear this. Its emission is the light he gives his own paint, so he does not vanish in shade.</summary>
    [Export] public Material Paint { get; set; }
    /// <summary>The lit rim, with the ink line behind it.</summary>
    [Export] public Material Edge { get; set; }

    public override void _Ready()
    {
        _clocker = GetParent<Clocker>();
        Ink.Paint(this, Paint);
        Ink.Outline(this, Edge);
        _clocker.BumpedPlayer += () => _laugh = 0f;
        _hull = GetNode<Node3D>("Model/Hull");
        _lid = _hull.GetNode<Node3D>("Lid");
        _pupil = _hull.GetNode<Node3D>("Pupil");
        _leftLeg = GetNode<Node3D>("Model/LeftLeg");
        _rightLeg = GetNode<Node3D>("Model/RightLeg");
        _hullRest = _hull.Position;
        _leftRest = _leftLeg.Position;
        _rightRest = _rightLeg.Position;
    }

    public override void _Process(double delta)
    {
        float step = (float)delta;
        if (_clocker.IsDying)
        {
            Scale = _clocker.WasStomped ? new Vector3(1.35f, 0.35f, 1.35f) : new Vector3(1.2f, 0.8f, 0.8f);
            return;
        }

        if (_laugh >= 0f)
        {
            _laugh += step / _clocker.RecoverTime;
            if (_laugh < 1f && _clocker.Mood == ClockerBrain.Mood.Recover)
            {
                Laugh(_laugh);
                return;
            }
            _laugh = -1f;
            Position = Vector3.Zero;
            Scale = Vector3.One;
        }

        bool rushing = _clocker.Mood == ClockerBrain.Mood.Rush;
        bool startled = _clocker.Mood == ClockerBrain.Mood.Startled;
        float speed = new Vector2(_clocker.Velocity.X, _clocker.Velocity.Z).Length();
        _stride += step * (rushing ? 17f : 5f) * Mathf.Min(1f, speed / 0.5f);
        float size = startled ? 0f : rushing ? 1f : 0.55f;

        float lid = _clocker.Mood switch
        {
            ClockerBrain.Mood.Mope => LidMoping,
            _ => LidOpen
        };
        _lidAngle = Mathf.MoveToward(_lidAngle, lid, step * (startled ? 1200f : 160f));
        _lid.RotationDegrees = new Vector3(_lidAngle, 0f, 0f);
        _pupil.Scale = Vector3.One * (startled ? 0.55f : rushing ? 1.25f : 1f);

        // Slumped while moping, thrown back in fright, leaning in to rush.
        float lean = startled ? -16f : rushing ? 13f : 8f;
        float easing = Mathf.Min(1f, step * (startled ? 25f : 8f));
        _hull.RotationDegrees = new Vector3(Mathf.Lerp(_hull.RotationDegrees.X, lean, easing), 0f, Mathf.Sin(_stride) * 9f * size);
        _hull.Position = _hullRest + Vector3.Up * (Mathf.Abs(Mathf.Cos(_stride)) * 0.05f * size);
        MoveLeg(_leftLeg, _leftRest, _stride, size, startled ? -18f : 0f);
        MoveLeg(_rightLeg, _rightRest, _stride + Mathf.Pi, size, startled ? 14f : 0f);
    }

    // Rocks back and bounces on the spot, eye squeezed half shut, feet drumming.
    private void Laugh(float t)
    {
        float amount = Mathf.SmoothStep(0f, 0.1f, t) * (1f - Mathf.SmoothStep(0.85f, 1f, t));
        float beat = t * Laughs * Mathf.Pi;
        float hop = Mathf.Abs(Mathf.Sin(beat));
        float land = Mathf.Pow(1f - hop, 4f) * amount;
        Position = Vector3.Up * (hop * 0.28f * amount);
        Scale = new Vector3(1f + land * 0.16f, 1f - land * 0.2f, 1f + land * 0.16f);
        _hull.RotationDegrees = new Vector3((-13f - 9f * hop) * amount, 0f, Mathf.Sin(beat) * 15f * amount);
        _hull.Position = _hullRest;
        _lidAngle = Mathf.Lerp(LidOpen, LidLaughing + 24f * hop, amount);
        _lid.RotationDegrees = new Vector3(_lidAngle, 0f, 0f);
        _pupil.Scale = Vector3.One * (1f + 0.25f * amount);
        float drum = Mathf.Sin(beat * 2f) * 34f * amount;
        _leftLeg.Position = _leftRest;
        _rightLeg.Position = _rightRest;
        _leftLeg.RotationDegrees = new Vector3(drum, 0f, 0f);
        _rightLeg.RotationDegrees = new Vector3(-drum, 0f, 0f);
    }

    private static void MoveLeg(Node3D leg, Vector3 rest, float phase, float size, float splay)
    {
        float lift = Mathf.Max(0f, Mathf.Sin(phase));
        leg.Position = rest + Vector3.Up * (lift * 0.13f * size);
        leg.RotationDegrees = new Vector3(Mathf.Cos(phase) * 26f * size + splay, 0f, 0f);
    }
}
