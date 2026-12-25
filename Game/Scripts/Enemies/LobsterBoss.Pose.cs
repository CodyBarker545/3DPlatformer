using Godot;

// Grey box acting: where his body faces, where each claw is, and the marks on the floor.
public partial class LobsterBoss
{
    private const float ArmHeight = 0.55f, StuckHeight = 0.15f;
    private const float Arch = 0.25f; // Radians each tail piece turns up from the one before it.

    // Two boxes and a claw. The boxes stretch, so an arm reaches wherever the attack needs it.
    private sealed class Arm
    {
        public AnimatableBody3D Upper, Fore, Claw;
        public Vector3 Hand, Wrist;
        public bool On = true, Limp;
    }

    private readonly Arm[] _arms = new Arm[2];
    private readonly Node3D[] _marks = new Node3D[3];
    private readonly Node3D[] _flying = new Node3D[3];
    private readonly Node3D[] _tail = new Node3D[4]; // Each piece hangs off the one before it, so equal turns curl it.
    private Node3D _body, _slamMark;
    private Label3D _label;
    private MeshInstance3D _sweepMark;
    private Material _followColor, _setColor;

    private void ReadyPose()
    {
        _body = GetNode<Node3D>("Body");
        for (int i = 0; i < _tail.Length; i++)
            _tail[i] = (i == 0 ? _body : _tail[i - 1]).GetNode<Node3D>("Tail");
        _label = GetNode<Label3D>("Label");
        _sweepMark = GetNode<MeshInstance3D>("SweepMark");
        _sweepMark.Mesh = new ImmediateMesh();
        _followColor = GetNode<MeshInstance3D>("Mark1/Ring").MaterialOverride;
        _setColor = _sweepMark.MaterialOverride;
        _slamMark = GetNode<Node3D>("SlamMark");
        for (int i = 0; i < 3; i++)
        {
            _marks[i] = GetNode<Node3D>($"Mark{i + 1}");
            _flying[i] = GetNode<Node3D>($"FlyingPot{i + 1}");
        }
        for (int i = 0; i < 2; i++)
        {
            Node arm = GetNode(i == 0 ? "ArmLeft" : "ArmRight");
            _arms[i] = new Arm { Upper = arm.GetNode<AnimatableBody3D>("Upper"), Fore = arm.GetNode<AnimatableBody3D>("Fore"), Claw = arm.GetNode<AnimatableBody3D>("Claw") };
            foreach (AnimatableBody3D bone in new[] { _arms[i].Upper, _arms[i].Fore })
                bone.GetNode<CollisionShape3D>("Shape").Shape = (Shape3D)bone.GetNode<CollisionShape3D>("Shape").Shape.Duplicate();
        }
    }

    // Where an arm joins his shell, at the front corners.
    private Vector3 Shoulder(int arm) => _body.Position + _body.Basis * new Vector3(arm == 0 ? -2.3f : 2.3f, 5f, 2.2f);

    private void Pose(float step)
    {
        float along = Progress, ease = step == 0f ? 1f : 1f - Mathf.Exp(-9f * step);
        if (_player != null && Mood is LobsterBrain.Mood.Waiting or LobsterBrain.Mood.Rest or LobsterBrain.Mood.Aim
            or LobsterBrain.Mood.SnapWarn or LobsterBrain.Mood.PotsWarn)
        {
            Vector3 to = Flat(ToLocal(_player.GlobalPosition) - _body.Position);
            if (to.Length() > 0.5f)
                _body.Rotation = _body.Rotation with { Y = Mathf.LerpAngle(_body.Rotation.Y, Mathf.Atan2(to.X, to.Z), ease * 0.6f) };
        }
        (float lean, float curl) = Mood switch
        {
            LobsterBrain.Mood.SnapWarn => (0.3f * along, 0.35f),
            LobsterBrain.Mood.Snap => (-0.3f, -0.1f),
            LobsterBrain.Mood.PotsWarn => (-0.15f * along, Arch),
            LobsterBrain.Mood.Hurt => (0.2f * Mathf.Sin(along * 30f) * (1f - along), Arch),
            LobsterBrain.Mood.Beaten => (0f, -0.4f),
            _ => (0f, Arch),
        };
        float drop = Mood == LobsterBrain.Mood.Beaten ? Mathf.SmoothStep(0f, 1f, _over) : 0f;
        _body.Rotation = new Vector3(Mathf.Lerp(_body.Rotation.X, lean, ease), _body.Rotation.Y, drop * 0.3f);
        if (drop > 0f)
            _body.Position = Flat(_body.Position) + Vector3.Down * 2.4f * drop; // His legs give out.
        foreach (Node3D piece in _tail)
        {
            // For the snap it stands straight up from the root, or his own back would hide it.
            float turn = Mood == LobsterBrain.Mood.SnapWarn && piece == _tail[0] ? 1.4f : curl;
            piece.Rotation = new Vector3(Mathf.Lerp(piece.Rotation.X, turn, ease), 0f, 0f);
        }
        _label.Position = _body.Position + Vector3.Up * 12.3f; // Over the stacks and a raised claw.
        _label.Text = Words();
        if (_joint.Visible)
            _joint.GetNode<Node3D>("Mesh").Scale = Vector3.One * (1f + 0.12f * Mathf.Sin(along * StuckTime * 12f));
        for (int i = 0; i < 2; i++)
            PoseArm(i, along, ease);
    }

    private string Words() => Mood switch
    {
        LobsterBrain.Mood.Waiting => "You're late.",
        LobsterBrain.Mood.Rest => "*checks watch*",
        LobsterBrain.Mood.Aim or LobsterBrain.Mood.Slam => "Stamped and DENIED!",
        LobsterBrain.Mood.Bounce => "In TRIPLICATE!",
        LobsterBrain.Mood.Stuck => "My claw! It's stuck!",
        LobsterBrain.Mood.SweepWarn or LobsterBrain.Mood.Sweep => "Clear the floor!",
        LobsterBrain.Mood.SnapWarn or LobsterBrain.Mood.Snap => "I'm on my break!",
        LobsterBrain.Mood.PotsWarn or LobsterBrain.Mood.Pots => "Special delivery!",
        LobsterBrain.Mood.Hurt => _brain.HasLostClaw ? "That was my good claw!" : "That's coming out of your pay!",
        LobsterBrain.Mood.Beaten => "I quit.",
        _ => "",
    };

    private void PoseArm(int index, float along, float ease)
    {
        Arm arm = _arms[index];
        bool on = index != _lost && Mood != LobsterBrain.Mood.Beaten;
        if (arm.On != on)
        {
            arm.On = on;
            arm.Upper.Visible = arm.Fore.Visible = arm.Claw.Visible = on;
            arm.Claw.GetNode<CollisionShape3D>("Shape").SetDeferred(CollisionShape3D.PropertyName.Disabled, !on);
        }
        // While he is stuck, only the claw and his body stop a shot, or the arm would cover its own joint.
        bool limp = !on || (index == _side && Mood == LobsterBrain.Mood.Stuck);
        if (arm.Limp != limp)
        {
            arm.Limp = limp;
            foreach (AnimatableBody3D part in new[] { arm.Upper, arm.Fore })
                part.GetNode<CollisionShape3D>("Shape").SetDeferred(CollisionShape3D.PropertyName.Disabled, limp);
        }
        if (!on)
            return;

        float side = index == 0 ? -1f : 1f;
        Vector3 body = _body.Position;
        Vector3 shoulder = Shoulder(index);
        Vector3 hand = body + _body.Basis * new Vector3(side * 4.2f, 2.7f, 5.2f);
        Vector3 wrist = body + _body.Basis * new Vector3(side * 4.2f, 5f, 3.8f);
        Vector3 high = body + _body.Basis * new Vector3(side * 5f, 7.6f, 4.6f);
        bool exact = false; // Attacks are drawn where they hit. Everything else eases in.
        if (index == _side)
            switch (Mood)
            {
                case LobsterBrain.Mood.Aim:
                    hand = high;
                    wrist = body + _body.Basis * new Vector3(side * 4.6f, 5.2f, 3.4f);
                    break;
                case LobsterBrain.Mood.Slam:
                    exact = true;
                    hand = high.Lerp(_target + Vector3.Up * StuckHeight, along * along);
                    wrist = hand + (shoulder - hand).Normalized() * JointBack;
                    break;
                case LobsterBrain.Mood.Bounce:
                    hand = high;
                    wrist = body + _body.Basis * new Vector3(side * 4.6f, 5.2f, 3.4f);
                    break;
                case LobsterBrain.Mood.Stuck:
                    exact = true;
                    // Tugs at it in the last stretch: hurry up.
                    float tug = along > 0.7f ? Mathf.Sin(along * StuckTime * 45f) * 0.12f : 0f;
                    hand = _target + new Vector3(tug, StuckHeight, 0f);
                    wrist = _joint.Position;
                    break;
                case LobsterBrain.Mood.SweepWarn or LobsterBrain.Mood.Sweep:
                    exact = Mood == LobsterBrain.Mood.Sweep;
                    Vector3 way = new(Mathf.Sin(_sweepNow), 0f, Mathf.Cos(_sweepNow));
                    hand = body + way * Mathf.Max(6f, EdgeAt(_sweepNow) - 2.5f) + Vector3.Up * ArmHeight;
                    wrist = body + way * (BodyRadius + 0.6f) + Vector3.Up * ArmHeight;
                    break;
            }
        arm.Hand = exact ? hand : arm.Hand.Lerp(hand, ease);
        arm.Wrist = exact ? wrist : arm.Wrist.Lerp(wrist, ease);
        Stretch(arm.Upper, shoulder, arm.Wrist);
        Stretch(arm.Fore, arm.Wrist, arm.Hand);
        Vector3 points = arm.Hand - arm.Wrist;
        if (index == _side && Mood is LobsterBrain.Mood.Slam or LobsterBrain.Mood.Stuck or LobsterBrain.Mood.Sweep)
            points.Y = 0f; // Flat on the floor.
        arm.Claw.Transform = new Transform3D(Facing(points), arm.Hand);
    }

    private static Basis Facing(Vector3 way)
    {
        if (way.Length() < 0.01f)
            way = Vector3.Back;
        return Basis.LookingAt(way, Mathf.Abs(way.Normalized().Y) > 0.98f ? Vector3.Back : Vector3.Up);
    }

    private static void Stretch(AnimatableBody3D bone, Vector3 from, Vector3 to)
    {
        float length = Mathf.Max(0.1f, from.DistanceTo(to));
        bone.Transform = new Transform3D(Facing(to - from), (from + to) * 0.5f);
        bone.GetNode<Node3D>("Mesh").Scale = new Vector3(1f, 1f, length);
        var box = (BoxShape3D)bone.GetNode<CollisionShape3D>("Shape").Shape;
        box.Size = box.Size with { Z = length };
    }

    private void HideMarks()
    {
        _sweepMark.Visible = _slamMark.Visible = false;
        if (_potClock < 0f)
            HidePots();
    }

    // Pots keep falling, marks and all, while he starts something else.
    private void HidePots()
    {
        for (int i = 0; i < 3; i++)
            _marks[i].Visible = _flying[i].Visible = false;
    }

    // The ring is exactly what gets hit. It fills up as time runs out, and turns red once it has stopped following him.
    private void Mark(Node3D mark, Vector3 at, float radius, float along, bool set)
    {
        mark.Visible = true;
        mark.Position = at + Vector3.Up * 0.05f;
        var ring = mark.GetNode<MeshInstance3D>("Ring");
        var fill = mark.GetNode<MeshInstance3D>("Fill");
        ring.Scale = new Vector3(radius, 1f, radius);
        fill.Scale = new Vector3(radius * along + 0.01f, 1f, radius * along + 0.01f);
        ring.MaterialOverride = fill.MaterialOverride = set ? _setColor : _followColor;
    }

    private void FlyPot(int index, Vector3 to, float now)
    {
        Vector3 from = _body.Position + Vector3.Up * BodyTop;
        _flying[index].Visible = now > 0f;
        _flying[index].Position = from.Lerp(to, now) + Vector3.Up * (Mathf.Sin(now * Mathf.Pi) * 7f + 0.7f);
        _flying[index].Rotation = new Vector3((1f - now) * 7f, 0f, (1f - now) * 4f);
    }

    // The part of the floor the arm is about to cross, out to the arena's edge.
    private void ShowSweepMark()
    {
        const int Slices = 48;
        var mesh = (ImmediateMesh)_sweepMark.Mesh;
        mesh.ClearSurfaces();
        mesh.SurfaceBegin(Mesh.PrimitiveType.Triangles);
        for (int i = 0; i < Slices; i++)
        {
            mesh.SurfaceAddVertex(Vector3.Zero);
            mesh.SurfaceAddVertex(Rim(i));
            mesh.SurfaceAddVertex(Rim(i + 1));
        }
        mesh.SurfaceEnd();
        _sweepMark.Position = _body.Position + Vector3.Up * 0.04f;
        _sweepMark.Visible = true;

        Vector3 Rim(int slice)
        {
            float angle = _sweepStart + _sweepWay * Mathf.DegToRad(SweepDegrees) * slice / Slices;
            return new Vector3(Mathf.Sin(angle), 0f, Mathf.Cos(angle)) * EdgeAt(angle);
        }
    }
}
