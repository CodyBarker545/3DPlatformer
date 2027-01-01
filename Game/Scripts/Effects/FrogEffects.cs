using System.Collections.Generic;
using Godot;
using static PlayerMovement.MovementState;

/// <summary>
/// Shows dust, splats and hit stars where the frog acts. It only listens, to the same moments as his sounds, so what is
/// heard and what is seen agree. Put it in a level after the player. Nothing in play depends on it.
/// </summary>
public partial class FrogEffects : Node
{
    /// <summary>Every effect started, for checks and debugging.</summary>
    [Signal] public delegate void ShownEventHandler(StringName effect, Vector3 at, float size);

    [ExportGroup("Scenes")]
    [Export] public PackedScene LandingDust { get; set; }
    [Export] public PackedScene StepDust { get; set; }
    [Export] public PackedScene ScuffDust { get; set; }
    [Export] public PackedScene TongueSplat { get; set; }
    [Export] public PackedScene TongueDrops { get; set; }
    [Export] public PackedScene HitStar { get; set; }
    [Export] public PackedScene HurtStar { get; set; }
    [ExportGroup("Landing")]
    /// <summary>Falling slower than this, in metres a second, leaves nothing. That is a step of about 0.3 m.</summary>
    [Export(PropertyHint.Range, "0,20,0.5")] public float SmallestLanding { get; set; } = 4.5f;
    /// <summary>From here on the dust is a full ring. A jump lands at 12. Matches the hard landing sound.</summary>
    [Export(PropertyHint.Range, "5,35,0.5")] public float HardLanding { get; set; } = 17f;
    /// <summary>The fall speed at which the ring stops growing.</summary>
    [Export(PropertyHint.Range, "5,40,0.5")] public float BiggestLanding { get; set; } = 28f;
    [Export(PropertyHint.Range, "0.1,3,0.05")] public float SmallLandingSize { get; set; } = 0.55f;
    [Export(PropertyHint.Range, "0.1,3,0.05")] public float BigLandingSize { get; set; } = 1.5f;
    /// <summary>Part of the ring's pieces that an ordinary landing uses.</summary>
    [Export(PropertyHint.Range, "0,1,0.05")] public float SoftLandingPieces { get; set; } = 0.5f;
    [ExportGroup("Running and sliding")]
    /// <summary>He runs at 10.</summary>
    [Export(PropertyHint.Range, "0,20,0.5")] public float StepDustSpeed { get; set; } = 7f;
    [Export(PropertyHint.Range, "0.1,3,0.05")] public float StepSize { get; set; } = 1f;
    [Export(PropertyHint.Range, "0.1,3,0.05")] public float SkidSize { get; set; } = 1f;
    [Export(PropertyHint.Range, "0,20,0.5")] public float SlideDustSpeed { get; set; } = 4f;
    /// <summary>Seconds between scuffs while he slides. Never under a third: faster looks like flashing (Docs/Effects.md).</summary>
    [Export(PropertyHint.Range, "0.34,1,0.01")] public float SlideGap { get; set; } = 0.34f;
    [Export(PropertyHint.Range, "0.1,3,0.05")] public float SlideSize { get; set; } = 0.7f;
    /// <summary>The puff on the wall as he kicks up from a ledge.</summary>
    [Export(PropertyHint.Range, "0.1,3,0.05")] public float LedgeKickSize { get; set; } = 0.5f;
    [ExportGroup("Tongue and hits")]
    [Export(PropertyHint.Range, "0.1,3,0.05")] public float SplatSize { get; set; } = 1f;
    [Export(PropertyHint.Range, "0.1,3,0.05")] public float DropsSize { get; set; } = 1f;
    /// <summary>When the tongue catches a robot. The stomp that ends the zip gets the full star.</summary>
    [Export(PropertyHint.Range, "0.1,3,0.05")] public float CatchSize { get; set; } = 0.5f;
    [Export(PropertyHint.Range, "0.1,3,0.05")] public float StompSize { get; set; } = 1f;
    [Export(PropertyHint.Range, "0.1,3,0.05")] public float HurtSize { get; set; } = 1f;

    private const float RobotReach = 3f;

    private readonly Dictionary<StringName, EffectBurst[]> _pools = [];
    private readonly Dictionary<StringName, int> _next = [];
    private PlayerController _player;
    private TongueGrapple _tongue;
    private FrogSounds _sounds;
    private Skeleton3D _skeleton;
    private int _leftToe, _rightToe;
    private Vector3 _velocity; // From the tick before, because a landing has already stopped him.
    private float _slideWait;
    private uint _count;
    private bool _enabled = true;

    /// <summary>Off hides everything at once and starts nothing new.</summary>
    [Export] public bool Enabled
    {
        get => _enabled;
        set
        {
            _enabled = value;
            if (value)
                return;
            foreach (EffectBurst[] pool in _pools.Values)
                foreach (EffectBurst burst in pool)
                    burst.Stop();
        }
    }

    public override void _Ready()
    {
        Fill("landing", LandingDust, 2);
        Fill("step", StepDust, 4);
        Fill("scuff", ScuffDust, 4);
        Fill("splat", TongueSplat, 2);
        Fill("drops", TongueDrops, 2);
        Fill("star", HitStar, 3);
        Fill("hurt", HurtStar, 1);

        _player = (PlayerController)GetTree().GetFirstNodeInGroup("player");
        _tongue = _player.GetNode<TongueGrapple>("TongueGrapple");
        _sounds = _player.GetNode<FrogSounds>("FrogSounds");
        _skeleton = (Skeleton3D)_player.GetNode("VisualRoot").FindChild("Skeleton3D", true, false);
        _leftToe = _skeleton.FindBone("mixamorig_LeftToeBase");
        _rightToe = _skeleton.FindBone("mixamorig_RightToeBase");
        _sounds.Played += Heard;
        _tongue.Struck += TongueStruck;
        _player.Bounced += Bounced;
        _player.Knocked += Knocked;
        _player.LedgeKicked += LedgeKicked;
    }

    public override void _ExitTree()
    {
        if (IsInstanceValid(_sounds))
            _sounds.Played -= Heard;
        if (IsInstanceValid(_tongue))
            _tongue.Struck -= TongueStruck;
        if (!IsInstanceValid(_player))
            return;
        _player.Bounced -= Bounced;
        _player.Knocked -= Knocked;
        _player.LedgeKicked -= LedgeKicked;
    }

    private void Fill(StringName name, PackedScene scene, int count)
    {
        var pool = new EffectBurst[count];
        for (int i = 0; i < count; i++)
            AddChild(pool[i] = scene.Instantiate<EffectBurst>());
        _pools[name] = pool;
        _next[name] = 0;
    }

    private void Show(StringName name, Vector3 at, Basis facing, float size, float share = 1f, Node3D surface = null)
    {
        if (!_enabled)
            return;
        EffectBurst[] pool = _pools[name];
        EffectBurst burst = pool[_next[name]];
        _next[name] = (_next[name] + 1) % pool.Length;
        burst.Play(new Transform3D(facing.Scaled(Vector3.One * size), at), share, ++_count, surface);
        EmitSignal(SignalName.Shown, name, at, size);
    }

    public override void _PhysicsProcess(double delta)
    {
        Vector3 flat = Flat(_player.Velocity);
        _slideWait -= (float)delta;
        bool sliding = _player.GameplayState == Sliding && _player.IsOnFloor() && flat.Length() >= SlideDustSpeed;
        if (!sliding)
            _slideWait = Mathf.Min(_slideWait, 0f);
        else if (_slideWait <= 0f)
        {
            _slideWait = SlideGap;
            Show("scuff", _player.GlobalPosition, OnFloor(-flat), SlideSize);
        }
        _velocity = _player.Velocity;
    }

    private void Heard(StringName sound)
    {
        switch (sound.ToString())
        {
            case "land_soft" or "land_hard":
                Landed(-_velocity.Y);
                break;
            case "skid":
                Vector3 way = Flat(_velocity);
                Show("scuff", _player.GlobalPosition + way.Normalized() * 0.3f, OnFloor(way), SkidSize);
                break;
            case "step":
                Step();
                break;
        }
    }

    private void Landed(float speed)
    {
        if (speed < SmallestLanding)
            return;
        float size = Mathf.Remap(Mathf.Min(speed, BiggestLanding), SmallestLanding, BiggestLanding, SmallLandingSize, BigLandingSize);
        Show("landing", _player.GlobalPosition, OnFloor(_velocity), size, speed >= HardLanding ? 1f : SoftLandingPieces);
    }

    private void Step()
    {
        Vector3 way = Flat(_player.Velocity);
        if (way.Length() < StepDustSpeed)
            return;
        Vector3 left = Toe(_leftToe), right = Toe(_rightToe);
        Vector3 foot = left.Y < right.Y ? left : right;
        foot.Y = _player.GlobalPosition.Y;
        Show("step", foot, OnFloor(-way), StepSize);
    }

    private Vector3 Toe(int bone) => _skeleton.GlobalTransform * _skeleton.GetBoneGlobalPose(bone).Origin;

    private void TongueStruck(Vector3 at, Vector3 normal, Node3D what, bool held)
    {
        if (!held)
            Show("drops", at, Facing(normal), DropsSize);
        else if (what is ITongueTarget)
            Show("star", at, ToCamera(at), CatchSize, surface: what);
        else
            Show("splat", at, Facing(normal), SplatSize, surface: what);
    }

    private void Bounced()
    {
        Vector3 feet = _player.GlobalPosition;
        // A raised stamp a spinning chair or a hot lid only throws him off, so it gets dust. A star would say it hurt.
        if (OffRaisedStamp(feet))
            Show("landing", feet, Basis.Identity, SmallLandingSize, SoftLandingPieces);
        else
            Show("star", feet, ToCamera(feet), StompSize);
    }

    private bool OffRaisedStamp(Vector3 feet)
    {
        using var shape = new SphereShape3D { Radius = RobotReach };
        using var around = new PhysicsShapeQueryParameters3D
        {
            Shape = shape, Transform = new Transform3D(Basis.Identity, feet), Exclude = [_player.GetRid()]
        };
        Node3D nearest = null;
        foreach (var found in _player.GetWorld3D().DirectSpaceState.IntersectShape(around, 64))
            if (found["collider"].AsGodotObject() is ITongueTarget and Node3D robot
                && (nearest == null || robot.GlobalPosition.DistanceTo(feet) < nearest.GlobalPosition.DistanceTo(feet)))
                nearest = robot;
        return nearest is Stamper { CanBeHurt: false } or Swivel { CanBeHurt: false } or CoffeeMachine { IsHot: true };
    }

    private void Knocked()
    {
        // On the side the hit came from.
        Vector3 at = _player.GlobalPosition + Vector3.Up * 0.8f - Flat(_player.Velocity).Normalized() * 0.45f;
        Show("hurt", at, ToCamera(at), HurtSize);
    }

    // The landing ring, stood up against the wall.
    private void LedgeKicked(Vector3 at, Vector3 outward) =>
        Show("landing", at, new Basis(outward.Cross(Vector3.Up), outward, Vector3.Up), LedgeKickSize);

    private static Vector3 Flat(Vector3 velocity) => velocity with { Y = 0f };

    /// <summary>Upright on the floor under him, with its front (-Z) toward a direction.</summary>
    private Basis OnFloor(Vector3 toward)
    {
        Vector3 up = _player.IsOnFloor() ? _player.GetFloorNormal() : Vector3.Up;
        Vector3 back = -(toward - up * toward.Dot(up));
        if (back.LengthSquared() < 0.01f)
            back = up.Cross(Vector3.Right);
        back = back.Normalized();
        return new Basis(up.Cross(back), up, back);
    }

    /// <summary>Its flat side (Z) looks along a direction.</summary>
    private static Basis Facing(Vector3 normal)
    {
        normal = normal.Normalized();
        Vector3 up = Mathf.Abs(normal.Y) > 0.9f ? Vector3.Forward : Vector3.Up;
        Vector3 side = up.Cross(normal).Normalized();
        return new Basis(side, normal.Cross(side), normal);
    }

    private Basis ToCamera(Vector3 at) => GetViewport().GetCamera3D() is { } camera
        ? Facing(camera.GlobalPosition - at) : Basis.Identity;
}
