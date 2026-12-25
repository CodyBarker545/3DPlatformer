using Godot;

/// <summary>
/// The lobster boss's moving model, look only. Clips and the fight set the knobs below and turn the parts;
/// this keeps his feet planted, his claws hanging, and every cable stretched between its two ends.
/// Built by the scripts in SourceAssets/Enemies/Lobster/scripts. He faces +Z.
/// </summary>
public partial class LobsterModel : Node3D
{
    private const int Sections = 3;
    private static readonly string[] LegNames = { "FrontL", "FrontR", "MidL", "MidR", "BackL", "BackR" };

    [ExportGroup("Cranes")]
    /// <summary>How far each arm's three hidden sections are pushed out, 0 to 1.</summary>
    [Export(PropertyHint.Range, "0,1")] public float ReachL { get; set; }
    [Export(PropertyHint.Range, "0,1")] public float ReachR { get; set; }
    /// <summary>Metres each hidden section can slide.</summary>
    [Export] public float SectionSlide { get; set; } = 2.7f;
    /// <summary>Metres of cable let out beyond the resting length.</summary>
    [Export] public float CableL { get; set; }
    [Export] public float CableR { get; set; }
    /// <summary>Height of the floor above this node's origin. A hanging claw stops there however much cable is let out.</summary>
    [Export] public float FloorHeight { get; set; }
    /// <summary>How far the claw swings on its cable, in degrees: x forward and back, y side to side.</summary>
    [Export] public Vector2 SwayL { get; set; }
    [Export] public Vector2 SwayR { get; set; }
    /// <summary>Fingers in degrees. 0 is the model's own pose, minus is shut.</summary>
    [Export(PropertyHint.Range, "-7,30")] public float OpenL { get; set; }
    [Export(PropertyHint.Range, "-7,30")] public float OpenR { get; set; }
    /// <summary>A claw that has broken off. Its cable hides and this script stops moving it.</summary>
    [Export] public bool LooseL { get; set; }
    [Export] public bool LooseR { get; set; }

    [ExportGroup("Body")]
    /// <summary>Metres the whole body is moved while his feet stay planted.</summary>
    [Export] public Vector3 BodyMove { get; set; }
    /// <summary>Degrees the whole body leans while his feet stay planted.</summary>
    [Export] public Vector3 BodyLean { get; set; }
    /// <summary>Degrees his eyelid is raised from its tired resting place. Minus shuts it.</summary>
    [Export(PropertyHint.Range, "-20,40")] public float Lid { get; set; }

    [ExportGroup("Feet")]
    /// <summary>Metres each foot is moved from where it stands.</summary>
    [Export] public Vector3 FootFrontL { get; set; }
    [Export] public Vector3 FootFrontR { get; set; }
    [Export] public Vector3 FootMidL { get; set; }
    [Export] public Vector3 FootMidR { get; set; }
    [Export] public Vector3 FootBackL { get; set; }
    [Export] public Vector3 FootBackR { get; set; }

    [ExportGroup("Glow")]
    [Export(PropertyHint.Range, "0,4")] public float FurnaceGlow { get; set; } = 1f;
    [Export(PropertyHint.Range, "0,4")] public float WindowGlow { get; set; } = 1f;
    [Export] public ShaderMaterial Paint { get; set; }
    [Export] public Material Outline { get; set; }

    private readonly Crane[] _cranes = new Crane[2];
    private readonly Leg[] _legs = new Leg[LegNames.Length];
    private Node3D _model, _body, _lid;
    private Vector3 _standing;
    private Basis _lidRest;
    private Link[] _links;

    public override void _Ready()
    {
        // After the AnimationPlayer, so cables and feet follow this frame's pose.
        ProcessPriority = 10;
        _model = GetNode<Node3D>("Model");
        _body = Part("Body");
        _standing = _body.Position;
        _lid = Part("Eyelid");
        _lidRest = _lid.Basis;
        foreach (Node part in FindChildren("*", "MeshInstance3D", true, false))
            ((MeshInstance3D)part).MaterialOverlay = Outline;
        for (int i = 0; i < 2; i++)
            _cranes[i] = new Crane(this, i == 0 ? "L" : "R");
        for (int i = 0; i < _legs.Length; i++)
            _legs[i] = new Leg(this, LegNames[i]);
        _links = new[]
        {
            new Link(this, "StayL", "StayLowL", "StayTopL"), new Link(this, "StayR", "StayLowR", "StayTopR"),
            new Link(this, "RodL", "RodTopL", "RodLowL"), new Link(this, "RodR", "RodTopR", "RodLowR"),
        };
    }

    public override void _Process(double delta)
    {
        _body.Position = _standing + BodyMove;
        _body.RotationDegrees = BodyLean;
        _lid.Basis = _lidRest * new Basis(Vector3.Right, Mathf.DegToRad(-Lid));
        _cranes[0].Pose(ReachL * SectionSlide, CableL, SwayL, OpenL, LooseL);
        _cranes[1].Pose(ReachR * SectionSlide, CableR, SwayR, OpenR, LooseR);
        _legs[0].Pose(FootFrontL);
        _legs[1].Pose(FootFrontR);
        _legs[2].Pose(FootMidL);
        _legs[3].Pose(FootMidR);
        _legs[4].Pose(FootBackL);
        _legs[5].Pose(FootBackR);
        foreach (Link link in _links)
            link.Stretch();
        Paint?.SetShaderParameter("furnace_glow", FurnaceGlow);
        Paint?.SetShaderParameter("window_glow", WindowGlow);
    }

    /// <summary>Any part or marker of the model by name.</summary>
    public Node3D Part(string name) => (Node3D)GetNode("Model").FindChild(name, true, false);

    /// <summary>A plain round bar between two markers.</summary>
    private sealed class Link
    {
        private readonly Node3D _bar, _from, _to;

        public Link(LobsterModel owner, string bar, string from, string to)
        {
            _bar = owner.GetNode<Node3D>(bar);
            _from = owner.Part(from);
            _to = owner.Part(to);
        }

        public bool Shown { set => _bar.Visible = value; }

        public void Stretch()
        {
            Vector3 a = _from.GlobalPosition, way = _to.GlobalPosition - a;
            if (way.LengthSquared() < 0.0001f)
                return;
            Vector3 up = way.Normalized();
            Vector3 side = up.Cross(Mathf.Abs(up.Z) < 0.9f ? Vector3.Back : Vector3.Right).Normalized();
            _bar.GlobalTransform = new Transform3D(new Basis(side, way, side.Cross(up)), a + way * 0.5f);
        }
    }

    private sealed class Crane
    {
        private readonly LobsterModel _owner;
        private readonly Node3D[] _sections = new Node3D[Sections];
        private readonly Node3D[] _fingers = new Node3D[4];
        private readonly Basis[] _shut = new Basis[4];
        private readonly Vector3[] _in = new Vector3[Sections];
        private readonly Node3D _claw, _top;
        private readonly Link _cable;
        private readonly Vector3 _hook;
        private readonly float _length, _reachDown;

        public Crane(LobsterModel owner, string side)
        {
            _owner = owner;
            for (int i = 0; i < Sections; i++)
            {
                _sections[i] = owner.Part($"Slide{side}{i + 1}");
                _in[i] = _sections[i].Position;
            }
            for (int i = 0; i < 4; i++)
            {
                _fingers[i] = owner.Part($"Finger{side}{i + 1}");
                _shut[i] = _fingers[i].Basis;
            }
            _claw = owner.Part("Claw" + side);
            _top = owner.Part("CableTop" + side);
            Node3D end = owner.Part("CableEnd" + side);
            _hook = end.Position;
            Aabb finger = ((MeshInstance3D)_fingers[0]).GetAabb();
            _reachDown = -_fingers[0].Position.Y - finger.Position.Y - 0.1f;
            _length = _top.GlobalPosition.DistanceTo(end.GlobalPosition);
            _cable = new Link(owner, "Cable" + side, "CableTop" + side, "CableEnd" + side);
        }

        public void Pose(float slide, float cable, Vector2 sway, float open, bool loose)
        {
            for (int i = 0; i < Sections; i++)
            {
                _sections[i].Position = _in[i] + _sections[i].Basis.Y * slide;
                // Out of sight inside the closed arm. The head hangs on the last one, so the node itself must stay shown.
                ((VisualInstance3D)_sections[i]).Layers = slide > 0.01f ? 1u : 0u;
            }
            for (int i = 0; i < 4; i++)
                _fingers[i].Basis = _shut[i] * new Basis(Vector3.Right, Mathf.DegToRad(open));
            _cable.Shown = !loose;
            if (loose)
                return;
            // The claw hangs from the tip and tips with its cable.
            Basis hang = _owner.GlobalBasis * Basis.FromEuler(new Vector3(Mathf.DegToRad(sway.X), 0f, Mathf.DegToRad(sway.Y)));
            Vector3 at = _top.GlobalPosition - hang.Y * (_length + cable) - hang * _hook;
            // The cable stops paying out when the finger tips reach the floor.
            at.Y = Mathf.Max(at.Y, _owner.GlobalPosition.Y + _owner.FloorHeight + _reachDown);
            _claw.GlobalTransform = new Transform3D(hang, at);
            _cable.Stretch();
        }
    }

    /// <summary>Two stiff pieces: the hip turns any way, the shin only bends on its bolt.</summary>
    private sealed class Leg
    {
        private readonly LobsterModel _owner;
        private readonly Node3D _hip, _shin;
        private readonly Quaternion _hipRest, _shinRest;
        private readonly Vector3 _planted, _foot;

        public Leg(LobsterModel owner, string name)
        {
            _owner = owner;
            _hip = owner.Part("Leg" + name);
            _shin = owner.Part("Shin" + name);
            _hipRest = _hip.Quaternion;
            _shinRest = _shin.Quaternion;
            Node3D foot = owner.Part("Foot" + name);
            _foot = foot.Position;
            _planted = owner._model.ToLocal(foot.GlobalPosition);
        }

        public void Pose(Vector3 moved)
        {
            Vector3 aim = _owner._body.ToLocal(_owner._model.ToGlobal(_planted + moved)) - _hip.Position;
            Vector3 bolt = _shin.Position;
            float upper = bolt.Length(), lower = _foot.Length();
            float far = Mathf.Clamp(aim.Length(), Mathf.Abs(upper - lower) + 0.05f, upper + lower - 0.05f);
            Vector3 rest = _shinRest * _foot;
            float bend = Bend(upper, lower, far) - (-bolt).AngleTo(rest);
            Vector3 foot = bolt + new Quaternion(Vector3.Right, bend) * rest;
            Vector3 other = bolt + new Quaternion(Vector3.Right, -bend) * rest;
            if (Mathf.Abs(other.Length() - far) < Mathf.Abs(foot.Length() - far))
                (foot, bend) = (other, -bend);
            _shin.Quaternion = new Quaternion(Vector3.Right, bend) * _shinRest;
            _hip.Quaternion = new Quaternion((_hipRest * foot).Normalized(), aim.Normalized()) * _hipRest;
        }

        private static float Bend(float upper, float lower, float far) =>
            Mathf.Acos(Mathf.Clamp((upper * upper + lower * lower - far * far) / (2f * upper * lower), -1f, 1f));
    }
}
