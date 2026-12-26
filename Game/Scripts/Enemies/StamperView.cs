using Godot;

/// <summary>
/// Poses the Stamper: heave, smack, legs whipped up flat, feet dangling, and the drop. Built by build_stamper.py.
/// Body and press both turn on his shoulders. The model faces +Z, so a positive tilt is forward.
/// </summary>
public partial class StamperView : Node3D
{
    // The press lies flat on the floor at this angle and this shoulder height.
    private const float PressFlat = 64f;
    private const float PressHeaved = -14f;
    private const float PressCarried = 14f;
    private const float BowedBody = 80f;
    private const float FlatBody = 98f;
    private const float Hops = 4f;
    private const float LegsDangling = -20f;
    /// <summary>How long he stays bowed over the stamp before his legs fly up.</summary>
    private const float SmackTime = 0.13f;
    // From his shoulders to his hips, and from his hips to the floor.
    private const float HipDrop = 0.535f;
    private const float LegLength = 0.33f;
    private static readonly Vector3 PlantedShoulders = new(0f, 0.41f, 0.55f);
    // Lifts his chin clear of the floor while he hangs.
    private const float HangLift = 0.14f;

    private Stamper _stamper;
    private Node3D _body, _press, _leftLeg, _rightLeg;
    private Vector3 _standing;
    private float _time;
    private float _blocked;

    /// <summary>How far his body is tipped, in degrees. 90 is flat.</summary>
    public float BodyTilt { get; private set; }

    /// <summary>His painted parts wear this. Its emission is the light he gives his own paint, so he does not vanish in shade.</summary>
    [Export] public Material Paint { get; set; }
    /// <summary>The lit rim, with the ink line behind it.</summary>
    [Export] public Material Edge { get; set; }

    public override void _Ready()
    {
        _stamper = GetParent<Stamper>();
        Ink.Paint(this, Paint);
        Ink.Outline(this, Edge);
        _body = GetNode<Node3D>("Model/Body");
        _press = GetNode<Node3D>("Model/Press");
        _leftLeg = _body.GetNode<Node3D>("LeftLeg");
        _rightLeg = _body.GetNode<Node3D>("RightLeg");
        _standing = _body.Position;
        _stamper.Blocked += () => _blocked = 1f;
    }

    public override void _Process(double delta)
    {
        float step = (float)delta;
        _time += step;
        _blocked = Mathf.MoveToward(_blocked, 0f, step * 4f);
        if (_stamper.IsDying)
        {
            Scale = _stamper.WasStomped ? new Vector3(1.35f, 0.35f, 1.35f) : new Vector3(1.2f, 0.8f, 0.8f);
            return;
        }

        float t = _stamper.Progress;
        float press = PressCarried, tilt = 0f, roll = 0f, squash = 0f, lift = 0f, kick = 0f, legs = 0f, stretch = 1f;
        float hop = 0f, hoist = 0f;
        bool planted = false;
        Vector3 shoulders = _standing;
        switch (_stamper.Mood)
        {
            case StamperBrain.Mood.Bored:
                // Shifts his weight and lets the stamp sag.
                press += Mathf.Sin(_time * 1.6f) * 5f;
                roll = Mathf.Sin(_time * 1.1f) * 4f;
                break;
            case StamperBrain.Mood.Raise:
                float heave = Mathf.SmoothStep(0f, 0.6f, t);
                press = Mathf.Lerp(PressCarried, PressHeaved, heave);
                tilt = -11f * heave;
                // Shakes with the strain just before he lets go.
                roll = Mathf.Sin(_time * 55f) * 2.5f * Mathf.SmoothStep(0.55f, 1f, t);
                squash = 0.1f * Mathf.SmoothStep(0.6f, 1f, t);
                break;
            case StamperBrain.Mood.Slam:
                // Bows over the stamp with his feet still planted.
                float swing = t * t;
                press = Mathf.Lerp(PressHeaved, PressFlat, swing);
                tilt = Mathf.Lerp(-11f, BowedBody, swing);
                shoulders = _standing.Lerp(PlantedShoulders, swing);
                lift = HangLift * swing;
                planted = true;
                break;
            case StamperBrain.Mood.Hang:
                press = PressFlat;
                shoulders = PlantedShoulders;
                lift = HangLift;
                float seconds = t * _stamper.HangTime - SmackTime;
                if (seconds < 0f)
                {
                    // The smack: everything stops dead and shudders.
                    tilt = BowedBody;
                    roll = Mathf.Sin(_time * 90f) * 2f;
                    planted = true;
                    break;
                }
                // The force runs back through him: his legs whip up past flat, then settle and dangle.
                tilt = Mathf.Lerp(FlatBody, BowedBody, Mathf.Exp(-9f * seconds));
                legs = Mathf.Lerp(LegsDangling, -BowedBody, Mathf.Exp(-6f * seconds) * Mathf.Cos(seconds * 15f));
                kick = (_stamper.IsCrowing ? 46f : 24f) * Mathf.SmoothStep(0.2f, 0.45f, seconds); // Gleeful if it got the frog.
                break;
            case StamperBrain.Mood.Drop:
                float fall = t * t;
                press = Mathf.Lerp(PressFlat, PressCarried, fall);
                tilt = Mathf.Lerp(FlatBody, 0f, fall);
                shoulders = PlantedShoulders.Lerp(_standing, fall) + Vector3.Up * (0.25f * Mathf.Sin(Mathf.Pi * t));
                lift = HangLift * (1f - fall);
                legs = LegsDangling * (1f - fall);
                break;
            case StamperBrain.Mood.Rest when _stamper.IsCrowing:
                // Jumps from foot to foot, hoisting the stamp like a trophy.
                float show = Mathf.SmoothStep(0f, 0.1f, t) * (1f - Mathf.SmoothStep(0.86f, 1f, t));
                float beat = t * Hops * Mathf.Pi;
                float up = Mathf.Abs(Mathf.Sin(beat));
                hop = 0.34f * up * show;
                hoist = (0.35f + 0.25f * up) * show;
                press = PressCarried - 24f * show;
                roll = Mathf.Sin(beat) * 13f * show;
                tilt = -9f * show;
                squash = 0.2f * Mathf.Pow(1f - up, 4f) * show;
                legs = 9f * show;
                kick = 26f * show * up;
                break;
            case StamperBrain.Mood.Rest:
                // Lands with a squash, then sways, dizzy.
                squash = 0.22f * Mathf.Exp(-t * 9f) * Mathf.Cos(t * 22f);
                press = PressCarried + 12f * Mathf.Exp(-t * 5f) + Mathf.Sin(_time * 7f) * 3f;
                roll = Mathf.Sin(_time * 6f) * 8f * (1f - t);
                tilt = 5f * (1f - t);
                break;
        }

        if (planted)
        {
            // Straight down to the floor, reaching a little if they must.
            legs = -tilt;
            float hips = shoulders.Y + lift - HipDrop * Mathf.Cos(Mathf.DegToRad(tilt));
            stretch = Mathf.Clamp(hips / LegLength, 0.6f, 1.6f);
        }

        BodyTilt = tilt;
        press += Mathf.Sin(_time * 60f) * 7f * _blocked;
        Position = Vector3.Up * hop;
        _press.Position = shoulders + Vector3.Up * hoist;
        _press.RotationDegrees = new Vector3(press, 0f, 0f);
        _body.Position = shoulders + Vector3.Up * lift;
        _body.RotationDegrees = new Vector3(tilt, 0f, 0f);
        _leftLeg.RotationDegrees = new Vector3(legs + Mathf.Sin(_time * 15f) * kick, 0f, 0f);
        _rightLeg.RotationDegrees = new Vector3(legs - Mathf.Sin(_time * 15f + 0.5f) * kick, 0f, 0f);
        _leftLeg.Scale = _rightLeg.Scale = new Vector3(1f, stretch, 1f);
        RotationDegrees = new Vector3(0f, 0f, roll);
        Scale = new Vector3(1f + squash * 0.6f, 1f - squash, 1f + squash * 0.6f);
    }
}
