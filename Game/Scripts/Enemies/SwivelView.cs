using Godot;

/// <summary>Moves the plain shapes of the greybox Swivel: wind up, whirl, and a dizzy wobble.</summary>
public partial class SwivelView : Node3D
{
    // Degrees a second at full spin.
    private const float Whirl = 1000f;
    private const float WindBack = -140f;

    private Swivel _swivel;
    private Node3D _top, _pupil;
    private Vector3 _topRest, _pupilRest;
    private float _time, _turn, _bonk;

    public override void _Ready()
    {
        _swivel = GetParent<Swivel>();
        _top = GetNode<Node3D>("Top");
        _pupil = GetNode<Node3D>("Top/Eye/Pupil");
        _topRest = _top.Position;
        _pupilRest = _pupil.Position;
        _swivel.Bonked += () => _bonk = 1f;
        _swivel.Blocked += () => _bonk = 1f;
    }

    public override void _Process(double delta)
    {
        float step = (float)delta;
        _time += step;
        _bonk = Mathf.MoveToward(_bonk, 0f, step * 4f);
        if (_swivel.IsDying)
        {
            Scale = new Vector3(1.3f, 0.45f, 1.3f);
            return;
        }

        float t = _swivel.Progress, sink = 0f, tilt = 0f, sway = 0f;
        Vector3 look = Vector3.Zero;
        switch (_swivel.Mood)
        {
            case SwivelBrain.Mood.Idle:
                tilt = Mathf.Sin(_time * 1.3f) * 2f;
                break;
            case SwivelBrain.Mood.WindUp:
                // Turns to him and past him, like a spring being wound.
                _turn = Mathf.LerpAngle(_turn, FacingFrog() + Mathf.DegToRad(WindBack) * t * t, 1f - Mathf.Exp(-14f * step));
                sink = 0.18f * Mathf.SmoothStep(0f, 1f, t);
                sway = Mathf.Sin(_time * 50f) * 2f * t;
                break;
            case SwivelBrain.Mood.Spin:
                _turn = Mathf.Wrap(_turn + Mathf.DegToRad(Whirl) * _swivel.Pace * step, -Mathf.Pi, Mathf.Pi);
                tilt = 7f;
                break;
            case SwivelBrain.Mood.Dizzy:
                float left = 1f - t;
                _turn = Mathf.Wrap(_turn + Mathf.DegToRad(160f) * left * left * step, -Mathf.Pi, Mathf.Pi);
                tilt = Mathf.Sin(_time * 5f) * 15f * left;
                sway = Mathf.Cos(_time * 5f) * 15f * left;
                look = new Vector3(Mathf.Cos(_time * 9f), Mathf.Sin(_time * 9f), 0f) * 0.07f;
                break;
        }

        _top.Position = _topRest + Vector3.Down * sink;
        _top.Rotation = new Vector3(0f, _turn, 0f);
        _pupil.Position = _pupilRest + look;
        RotationDegrees = new Vector3(tilt, 0f, sway + Mathf.Sin(_time * 60f) * 8f * _bonk);
    }

    // The eye faces -Z.
    private float FacingFrog()
    {
        if (GetTree().GetFirstNodeInGroup("player") is not Node3D frog)
            return _turn;
        Vector3 offset = frog.GlobalPosition - GlobalPosition;
        return Mathf.Atan2(-offset.X, -offset.Z) - GlobalRotation.Y;
    }
}
