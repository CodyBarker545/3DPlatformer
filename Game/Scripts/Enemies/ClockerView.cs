using Godot;

/// <summary>Moves the Clocker's parts: shuffle, eyelid, fright and squash. The model is built by build_clocker.py.</summary>
public partial class ClockerView : Node3D
{
    // Degrees. The model faces +Z, so a positive tilt is forward.
    private const float LidOpen = -82f;
    private const float LidMoping = 9f;
    private const float LidTired = -14f;

    private Clocker _clocker;
    private Node3D _hull, _lid, _leftLeg, _rightLeg, _pupil;
    private Vector3 _hullRest, _leftRest, _rightRest;
    private float _stride;
    private float _lidAngle = LidMoping;

    public override void _Ready()
    {
        _clocker = GetParent<Clocker>();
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

        bool rushing = _clocker.Mood == ClockerBrain.Mood.Rush;
        bool startled = _clocker.Mood == ClockerBrain.Mood.Startled;
        float speed = new Vector2(_clocker.Velocity.X, _clocker.Velocity.Z).Length();
        _stride += step * (rushing ? 17f : 5f) * Mathf.Min(1f, speed / 0.5f);
        float size = startled ? 0f : rushing ? 1f : 0.55f;

        float lid = _clocker.Mood switch
        {
            ClockerBrain.Mood.Mope => LidMoping,
            ClockerBrain.Mood.Recover => LidTired,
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

    private static void MoveLeg(Node3D leg, Vector3 rest, float phase, float size, float splay)
    {
        float lift = Mathf.Max(0f, Mathf.Sin(phase));
        leg.Position = rest + Vector3.Up * (lift * 0.13f * size);
        leg.RotationDegrees = new Vector3(Mathf.Cos(phase) * 26f * size + splay, 0f, 0f);
    }
}
