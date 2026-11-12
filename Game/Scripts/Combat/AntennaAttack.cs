using Godot;
using NVector = System.Numerics.Vector3;

/// <summary>Modular antenna attack. Owns no movement, camera, inventory or locomotion state.</summary>
public partial class AntennaAttack : Node3D
{
    [Export(PropertyHint.Range, "0.5,5,0.1")] public float Range { get; set; } = 2.5f;
    // Full diameter at maximum reach, not half-angle.
    [Export(PropertyHint.Range, "0.2,5,0.1")] public float Width { get; set; } = 2.2f;
    [Export(PropertyHint.Range, "0,100,1")] public float Damage { get; set; } = 25;
    [Export(PropertyHint.Range, "0.1,3,0.01")] public float Cooldown { get; set; } = 1f;
    [Export(PropertyHint.Range, "0,0.2,0.01")] public float Windup { get; set; } = .06f;
    [Export(PropertyHint.Range, "0.05,0.5,0.01")] public float Recovery { get; set; } = .2f;
    [Export] public float ExpansionDuration { get; set; } = .12f;
    [Export] public float FadeDuration { get; set; } = .12f;
    [Export] public float LeanDegrees { get; set; } = 6;
    [Export] public Vector3 AntennaOffset { get; set; } = new(0, .03f, .1f);
    [Export] public bool DebugHitbox { get; set; }
    public int BlastCount { get; private set; }
    public bool IsAttacking => _state.IsActive;
    public double CooldownRemaining => _state.CooldownRemaining;
    public float LeanWeight => _state.LeanWeight;
    public Transform3D LastBlastTransform { get; private set; }
    private readonly AntennaAttackState _state = new();
    private CharacterBody3D _player;
    private Node3D _facing;
    private Skeleton3D _skeleton;
    private Marker3D _emitter;
    private MeshInstance3D _glow;
    private AntennaAttackPose _pose;
    private PackedScene _blastScene;
    private int _headTip;
    private bool _pending;

    public override void _Ready()
    {
        ProcessPhysicsPriority = 10; // After movement/AnimationTree evaluation.
        _player = (CharacterBody3D)GetParent();
        _facing = _player.GetNode<Node3D>("VisualRoot");
        _skeleton = _player.GetNode<Skeleton3D>("VisualRoot/DreamAnt/SmartRigArmature/Skeleton3D");
        _headTip = _skeleton.FindBone("mixamorig_HeadTop_End");
        if (_headTip < 0) { GD.PushError("Antenna attack requires the existing head-tip bone."); SetPhysicsProcess(false); return; }
        _pose = new AntennaAttackPose { Name = "AntennaLean", Influence = 0, LeanDegrees = LeanDegrees };
        _skeleton.AddChild(_pose);
        _emitter = new Marker3D { Name = "AntennaEmitter", TopLevel = true };
        AddChild(_emitter);
        _glow = new MeshInstance3D { Name = "AntennaGlow", Mesh = new SphereMesh { Radius = .09f, Height = .18f },
            MaterialOverride = new StandardMaterial3D { ShadingMode = BaseMaterial3D.ShadingModeEnum.Unshaded,
                AlbedoColor = new Color(.3f, 1, .4f) }, CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
            Visible = false };
        _emitter.AddChild(_glow);
        _blastScene = GD.Load<PackedScene>("res://Scenes/Effects/DreamPulseBlast.tscn");
        _skeleton.SkeletonUpdated += OnSkeletonUpdated;
        UpdateEmitter();
    }

    public override void _PhysicsProcess(double delta)
    {
        _state.Step(Input.IsActionPressed("attack"), Input.IsActionJustPressed("attack"), delta, Cooldown, Windup, Recovery);
        _pose.Influence = _state.LeanWeight;
        _pose.LeanDegrees = LeanDegrees;
        _glow.Visible = _state.LeanWeight > .001f;
        _glow.Scale = Vector3.One * (.4f + .8f * _state.LeanWeight);
        if (_state.EmitThisStep) _pending = true;
    }

    public override void _Process(double delta)
    {
        if (_emitter != null) UpdateEmitter();
    }

    private void UpdateEmitter()
    {
        Vector3 position = (_skeleton.GlobalTransform * _skeleton.GetBoneGlobalPose(_headTip)).Origin
            + _facing.GlobalBasis.Orthonormalized() * AntennaOffset;
        Vector3 modelForward = _facing.GlobalBasis.Z;
        NVector flat = AntennaAttackState.FacingForward(new NVector(modelForward.X, modelForward.Y, modelForward.Z));
        _emitter.GlobalTransform = new Transform3D(Basis.LookingAt(new Vector3(flat.X, flat.Y, flat.Z), Vector3.Up), position);
    }

    private void OnSkeletonUpdated()
    {
        UpdateEmitter();
        if (!_pending) return;
        _pending = false;
        var blast = _blastScene.Instantiate<DreamPulseBlast>();
        blast.Name = "AntennaBlast";
        blast.Range = Mathf.Max(.1f, Range);
        blast.ConeHalfAngle = Mathf.Clamp(AntennaAttackState.HalfAngle(Range, Width), 1, 80);
        blast.ExpansionDuration = Mathf.Max(.01f, ExpansionDuration);
        blast.FadeDuration = Mathf.Max(.01f, FadeDuration);
        blast.SparkCount = 0; // Cohesive mesh pulse; no loose spray.
        var hitbox = blast.GetNode<DreamPulseHitbox>("Hitbox");
        hitbox.Damage = Damage;
        hitbox.DebugDraw = DebugHitbox;
        GetTree().CurrentScene.AddChild(blast);
        LastBlastTransform = _emitter.GlobalTransform;
        blast.Launch(LastBlastTransform, _emitter, _facing, _skeleton, _player);
        BlastCount++;
    }

    public override void _ExitTree()
    {
        if (GodotObject.IsInstanceValid(_skeleton)) _skeleton.SkeletonUpdated -= OnSkeletonUpdated;
    }
}
