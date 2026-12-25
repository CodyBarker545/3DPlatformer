using System.Collections.Generic;
using Godot;

/// <summary>
/// The lobster boss in grey boxes. Bait his claw slam: it jams, a pink joint shows, and the tongue zips the frog onto it.
/// Three times beats him. LobsterBrain picks the moves, this file judges them, and LobsterBoss.Pose.cs places his parts.
/// He stands around the middle of the arena, which is this node's own origin, with the floor at height 0.
/// </summary>
public partial class LobsterBoss : Node3D
{
    [Signal] public delegate void SlammedEventHandler();
    /// <summary>One of his attacks hit the frog.</summary>
    [Signal] public delegate void HitPlayerEventHandler();
    [Signal] public delegate void HurtEventHandler(int hits);
    [Signal] public delegate void DestroyedEventHandler();

    /// <summary>The fight starts when the frog is this close to the middle.</summary>
    [Export(PropertyHint.Range, "5,40,1")] public float WakeRange { get; set; } = 18f;
    [Export(PropertyHint.Range, "10,40,0.5")] public float ArenaRadius { get; set; } = 23f;

    [ExportGroup("Claw slam")]
    /// <summary>The mark follows the frog for most of this, then stays put.</summary>
    [Export(PropertyHint.Range, "0.6,4,0.05")] public float AimTime { get; set; } = 1.35f;
    /// <summary>Seconds before the claw lands that the mark stops following. A frog who stands still needs 0.4 to run off it.</summary>
    [Export(PropertyHint.Range, "0.4,2,0.05")] public float LockTime { get; set; } = 0.9f;
    /// <summary>The same from round 2 on.</summary>
    [Export(PropertyHint.Range, "0.4,2,0.05")] public float LateLockTime { get; set; } = 0.8f;
    /// <summary>The mark runs this many seconds ahead of a running frog, so he has to turn, not just keep going.</summary>
    [Export(PropertyHint.Range, "0,1,0.05")] public float SlamLead { get; set; } = 0.2f;
    /// <summary>The same from round 2 on.</summary>
    [Export(PropertyHint.Range, "0,1,0.05")] public float LateSlamLead { get; set; } = 0.8f;
    [Export(PropertyHint.Range, "1,8,0.1")] public float StuckTime { get; set; } = 3.2f;
    /// <summary>The same from round 2 on.</summary>
    [Export(PropertyHint.Range, "1,8,0.1")] public float LateStuckTime { get; set; } = 2.4f;
    /// <summary>From round 2, how often the claw bounces off and comes down a second time before it jams.</summary>
    [Export(PropertyHint.Range, "0,1,0.05")] public float DoubleSlams { get; set; } = 0.5f;
    [Export(PropertyHint.Range, "0.5,5,0.1")] public float SlamRadius { get; set; } = 3.2f;

    [ExportGroup("Sweep")]
    [Export(PropertyHint.Range, "0.3,4,0.05")] public float SweepWarnTime { get; set; } = 1.2f;
    [Export(PropertyHint.Range, "0.4,4,0.05")] public float SweepTime { get; set; } = 1.4f;
    [Export(PropertyHint.Range, "60,360,5")] public float SweepDegrees { get; set; } = 220f;
    /// <summary>Feet above this are safe. His jump is 2.1 m.</summary>
    [Export(PropertyHint.Range, "0.3,2,0.05")] public float SweepHeight { get; set; } = 1.1f;

    [ExportGroup("Tail snap")]
    [Export(PropertyHint.Range, "0.3,4,0.05")] public float SnapWarnTime { get; set; } = 1f;
    /// <summary>The farthest the snap takes him from the middle. Keep platforms outside this plus 4 m.</summary>
    [Export(PropertyHint.Range, "0,10,0.5")] public float SnapReach { get; set; } = 6f;
    [Export] public PackedScene Wave { get; set; }
    [Export(PropertyHint.Range, "3,30,0.5")] public float WaveSpeed { get; set; } = 11f;
    [Export(PropertyHint.Range, "0.1,2,0.05")] public float WaveHeight { get; set; } = 0.5f;
    /// <summary>Gentle, because the ring always pushes toward the water.</summary>
    [Export(PropertyHint.Range, "0,20,0.5")] public float WavePush { get; set; } = 4f;

    [ExportGroup("Pots")]
    [Export(PropertyHint.Range, "0.3,4,0.05")] public float PotsWarnTime { get; set; } = 1.1f;
    [Export(PropertyHint.Range, "0.5,4,0.1")] public float PotRadius { get; set; } = 1.9f;
    [Export] public PackedScene Pot { get; set; }
    /// <summary>Seconds a pot is in the air. The next move may already be starting.</summary>
    [Export(PropertyHint.Range, "0.3,3,0.05")] public float PotFlight { get; set; } = 0.9f;
    /// <summary>Climbs out of every third pot.</summary>
    [Export] public PackedScene PotRobot { get; set; }
    /// <summary>Pots left standing at once. The oldest breaks to make room.</summary>
    [Export(PropertyHint.Range, "0,12,1")] public int MostPots { get; set; } = 5;
    [Export(PropertyHint.Range, "0,6,1")] public int MostRobots { get; set; } = 3;

    [ExportGroup("Hits")]
    [Export(PropertyHint.Range, "0,20,0.5")] public float HitSpeed { get; set; } = 9f;
    [Export(PropertyHint.Range, "0,20,0.5")] public float HitLift { get; set; } = 6f;
    /// <summary>How high the frog springs off the joint.</summary>
    [Export(PropertyHint.Range, "0,20,0.5")] public float StompBounce { get; set; } = 12.5f;
    /// <summary>Walking into him costs nothing. The frog is just shoved off at this speed.</summary>
    [Export(PropertyHint.Range, "0,20,0.5")] public float ShoveSpeed { get; set; } = 7f;

    [ExportGroup("Rounds")]
    [Export(PropertyHint.Range, "0,4,0.05")] public float RestTime { get; set; } = 0.8f;
    /// <summary>How much shorter warnings and rests get each round.</summary>
    [Export(PropertyHint.Range, "0,0.4,0.01")] public float Hurry { get; set; } = 0.18f;
    [Export] public PackedScene Claw { get; set; }
    /// <summary>Decides which slams come twice and where the pots go. 0 is different every fight.</summary>
    [Export] public int Seed { get; set; }
    /// <summary>For the test arena: seconds after he is beaten before the fight is set up again. 0 never does.</summary>
    [Export(PropertyHint.Range, "0,60,1")] public float AgainAfter { get; set; } = 8f;

    private const float BodyRadius = 3.6f, BodyTop = 7f, FrogRadius = 0.4f;
    // A slam this close still covers a frog who hugs him, and leaves the joint clear of his shell.
    private const float NearestSlam = 7f, ClawHalf = 1.3f, JointBack = 2.9f, JointHeight = 1.6f, NearestJoint = 4.4f;
    private const float TallestHit = 3f; // The claw and the pots catch a frog who jumps on the spot.
    private const float PotSpread = 5.5f;
    private const uint WorldLayer = 1;

    private readonly LobsterBrain _brain = new();
    private readonly RandomNumberGenerator _dice = new();
    private readonly List<SmashPlatform> _pots = [];
    private readonly List<Node3D> _robots = [];
    private readonly List<Vector3> _potSpots = [];
    private readonly bool[] _potDown = new bool[3];
    private float _potClock = -1f; // Since the throw. Below 0 when none are in the air.
    private PlayerController _player;
    private Node3D _litter; // Waves, pots, robots and the loose claw, so a fresh start can clear them all.
    private LobsterWeakSpot _joint;
    private CollisionShape3D _jointShape;
    private LooseClaw _loose;
    private Vector3 _target, _from, _to;
    private float _sweepStart, _sweepNow, _over, _feet;
    private int _side, _sweepWay = 1, _thrown, _lost = -1;
    private bool _caught, _locked;

    public LobsterBrain.Mood Mood => _brain.Current;
    public string MoodName => _brain.Current.ToString();
    public float Progress => _brain.Progress;
    public int Hits => _brain.Hits;
    public int Round => _brain.Round;
    /// <summary>Where the claw comes down, in his own space.</summary>
    public Vector3 Target => _target;
    public bool TargetLocked => _locked;
    public Vector3 BodyPosition => _body.GlobalPosition;
    public Vector3 JointPosition => _joint.GlobalPosition;
    public int PotCount => _pots.Count;
    public int LitterCount => _litter.GetChildCount();
    public LooseClaw Loose => IsInstanceValid(_loose) ? _loose : null;

    private LobsterBrain.Settings Beat => new(
        AimTime, StuckTime, LateStuckTime, SweepWarnTime, SweepTime, SnapWarnTime, PotsWarnTime, RestTime, Hurry, DoubleSlams);

    public override void _Ready()
    {
        _litter = GetNode<Node3D>("Litter");
        _joint = GetNode<LobsterWeakSpot>("Joint");
        _joint.Boss = this;
        _jointShape = _joint.GetNode<CollisionShape3D>("Shape");
        ReadyPose();
        Clear();
    }

    /// <summary>Puts the whole fight back to the beginning.</summary>
    public void StartOver()
    {
        Clear();
        foreach (SmashPlatform platform in Platforms())
            if (!platform.IsLoose)
                platform.ShowRound(0, true);
    }

    private void Clear()
    {
        int seed = Seed != 0 ? Seed : (int)(GD.Randi() >> 1);
        _brain.Reset(seed);
        _dice.Seed = (ulong)seed;
        _potClock = -1f;
        _caught = _locked = false;
        _over = 0f;
        _thrown = 0;
        _side = 1;
        _sweepWay = 1;
        _lost = -1;
        ClearLitter();
        _body.Position = Vector3.Zero;
        HideMarks();
        HidePots();
        ShowJoint(false);
        Pose(0f);
    }

    private void ClearLitter()
    {
        foreach (Node left in _litter.GetChildren())
        {
            _litter.RemoveChild(left); // Gone this tick, not at the end of it.
            left.QueueFree();
        }
        _pots.Clear();
        _robots.Clear();
        _loose = null;
    }

    public override void _PhysicsProcess(double delta)
    {
        float step = (float)delta;
        if (!FindPlayer())
            return;
        if (Mood == LobsterBrain.Mood.Beaten)
        {
            _over += step;
            Pose(step);
            if (AgainAfter > 0f && _over > AgainAfter)
                StartOver();
            return;
        }

        Vector3 frog = ToLocal(_player.GlobalPosition);
        if (Mood == LobsterBrain.Mood.Waiting && Flat(frog).Length() < WakeRange && frog.Y > -1f)
            _brain.Wake(Beat);
        LobsterBrain.Mood before = Mood;
        if (_caught)
            WaitForZip();
        else if (_brain.Step(step, Beat))
            Begin(before, frog);
        Act(frog);
        FlyPots(frog, step);
        TouchPlayer(frog);
        Pose(step);
        _feet = _player.GlobalPosition.Y;
    }

    private bool FindPlayer()
    {
        if (IsInstanceValid(_player))
            return true;
        _player = GetTree().GetFirstNodeInGroup("player") as PlayerController;
        if (_player == null)
            return false;
        _player.Defeated += StartOver;
        _feet = _player.GlobalPosition.Y;
        return true;
    }

    public override void _ExitTree()
    {
        if (IsInstanceValid(_player))
            _player.Defeated -= StartOver;
        _player = null;
    }

    // The first tick of each part.
    private void Begin(LobsterBrain.Mood before, Vector3 frog)
    {
        Vector3 stand = Flat(_body.Position);
        Vector3 toFrog = Flat(frog) - stand;
        ShowJoint(false);
        HideMarks();
        if (before == LobsterBrain.Mood.Snap)
            LandSnap();
        switch (Mood)
        {
            case LobsterBrain.Mood.Aim:
                _locked = false;
                _side = _lost >= 0 ? 1 - _lost : 1 - _side;
                break;
            case LobsterBrain.Mood.Bounce:
                Strike(frog);
                break;
            case LobsterBrain.Mood.Stuck:
                Strike(frog);
                Jam();
                break;
            case LobsterBrain.Mood.SweepWarn:
                // Starts on the side of the arm that does it and crosses in front of him.
                _side = _lost >= 0 ? 1 - _lost : 1 - _side;
                _sweepWay = _side == 0 ? 1 : -1;
                _sweepStart = _sweepNow = Mathf.Atan2(toFrog.X, toFrog.Z) - _sweepWay * Mathf.DegToRad(SweepDegrees * 0.5f);
                ShowSweepMark();
                break;
            case LobsterBrain.Mood.Sweep:
                _sweepMark.Visible = true;
                break;
            case LobsterBrain.Mood.Snap:
                _from = stand;
                Vector2 to = LobsterBrain.SnapTo(new Vector2(stand.X, stand.Z), new Vector2(frog.X, frog.Z), SnapReach);
                _to = new Vector3(to.X, 0f, to.Y);
                break;
            case LobsterBrain.Mood.PotsWarn:
                PickPotSpots(frog);
                break;
            case LobsterBrain.Mood.Pots:
                _potClock = 0f;
                break;
        }
    }

    // Every tick of each part.
    private void Act(Vector3 frog)
    {
        float along = Progress;
        switch (Mood)
        {
            case LobsterBrain.Mood.Aim:
                _locked = _brain.UntilSlam <= (Round > 0 ? LateLockTime : LockTime);
                if (!_locked)
                    _target = SlamSpot(frog);
                Mark(_slamMark, _target, SlamRadius, along, _locked);
                break;
            case LobsterBrain.Mood.Slam:
                Mark(_slamMark, _target, SlamRadius, 1f, true);
                break;
            case LobsterBrain.Mood.Sweep:
                Sweep(frog, along);
                break;
            case LobsterBrain.Mood.Snap:
                _body.Position = _from.Lerp(_to, along) + Vector3.Up * Mathf.Sin(along * Mathf.Pi) * 2f;
                break;
            case LobsterBrain.Mood.PotsWarn:
                for (int i = 0; i < _potSpots.Count; i++)
                    Mark(_marks[i], _potSpots[i], PotRadius, along, true);
                break;
        }
    }

    private Vector3 SlamSpot(Vector3 frog)
    {
        Vector3 run = Flat(GlobalBasis.Inverse() * _player.Velocity).LimitLength(_player.MoveSpeed);
        Vector3 stand = Flat(_body.Position), from = Flat(frog) + run * (Round > 0 ? LateSlamLead : SlamLead) - stand;
        Vector3 way = from.Length() > 0.1f ? from.Normalized() : Vector3.Back;
        Vector3 spot = (stand + way * Mathf.Max(from.Length(), NearestSlam)).LimitLength(ArenaRadius - 1f);
        return spot with { Y = GroundAt(spot, frog.Y + 0.6f) };
    }

    // Height of whatever is under a spot, in this node's space. Platforms that are down do not count, even on the tick they break.
    private float GroundAt(Vector3 spot, float from)
    {
        var skip = new Godot.Collections.Array<Rid> { _player.GetRid() };
        foreach (SmashPlatform platform in Platforms())
            if (!platform.IsUp)
                skip.Add(platform.GetRid());
        using var query = PhysicsRayQueryParameters3D.Create(
            ToGlobal(spot with { Y = Mathf.Max(from, 0.6f) }), ToGlobal(spot with { Y = -2f }), WorldLayer, skip);
        var hit = GetWorld3D().DirectSpaceState.IntersectRay(query);
        return hit.Count > 0 ? ToLocal(hit["position"].AsVector3()).Y : 0f;
    }

    // The claw comes down: it hurts and breaks what is there.
    private void Strike(Vector3 frog)
    {
        if (IsUnder(frog, _target, SlamRadius))
            Hit(frog, Flat(frog - _target));
        if (SmashAround(_target, ClawHalf, _target.Y + 1.5f))
            _target.Y = GroundAt(_target, _target.Y + 0.6f);
        EmitSignal(SignalName.Slammed);
    }

    private void Jam()
    {
        Vector3 back = Flat(Shoulder(_side)) - Flat(_target);
        float room = Flat(_target - _body.Position).Length() - NearestJoint;
        Vector3 joint = _target + back.Normalized() * Mathf.Clamp(room, 2.4f, JointBack);
        // On top of a low piece it hangs over but under a table top, so it can always be reached.
        _joint.Position = joint with { Y = Mathf.Max(_target.Y, GroundAt(joint, _target.Y + 2.8f)) + JointHeight };
        ShowJoint(true);
    }

    private static bool IsUnder(Vector3 frog, Vector3 spot, float radius) =>
        Flat(frog - spot).Length() < radius && frog.Y > spot.Y - 1.8f && frog.Y < spot.Y + TallestHit;

    // Breaks every platform within reach of a spot that starts below a height. Returns true if one broke.
    private bool SmashAround(Vector3 spot, float reach, float below)
    {
        bool broke = false;
        foreach (SmashPlatform platform in Platforms())
            if (platform.IsUp && ToLocal(platform.GlobalPosition).Y - platform.Size.Y * 0.5f < below
                && Gap(platform, spot) < reach && platform.Smash())
                broke = true;
        ForgetBrokenPots();
        return broke;
    }

    // Flat distance from a spot to the side of a platform. 0 inside it.
    private float Gap(SmashPlatform platform, Vector3 spot)
    {
        Vector3 at = platform.GlobalBasis.Orthonormalized().Inverse() * (ToGlobal(spot) - platform.GlobalPosition);
        return new Vector2(Mathf.Max(0f, Mathf.Abs(at.X) - platform.Size.X * 0.5f), Mathf.Max(0f, Mathf.Abs(at.Z) - platform.Size.Z * 0.5f)).Length();
    }

    private IEnumerable<SmashPlatform> Platforms()
    {
        foreach (Node node in GetTree().GetNodesInGroup(SmashPlatform.Group))
            if (node is SmashPlatform platform && !platform.IsQueuedForDeletion())
                yield return platform;
    }

    private void ForgetBrokenPots() => _pots.RemoveAll(pot => !IsInstanceValid(pot) || !pot.IsUp);

    private void ShowJoint(bool on)
    {
        _joint.Visible = on;
        _jointShape.SetDeferred(CollisionShape3D.PropertyName.Disabled, !on);
    }

    /// <summary>The tongue reached the pink joint. He is held still while the frog zips in.</summary>
    public bool CatchTongue() => _caught = _brain.CanBeHurt && IsInstanceValid(_player);

    private void WaitForZip()
    {
        if (_player.HasZippedTo(_joint))
            BeHit();
        else if (!_player.IsZippingTo(_joint))
            _caught = false;
    }

    private void BeHit()
    {
        _caught = false;
        if (_player.IsDefeated || !_brain.TakeHit(Beat)) // Tumbling onto it after his last hit is not a win.
            return;
        _player.BounceUp(StompBounce);
        ShowJoint(false);
        HideMarks();
        EmitSignal(SignalName.Hurt, Hits);
        if (Mood == LobsterBrain.Mood.Beaten)
        {
            ClearLitter();
            HidePots();
            RobotTally.Add();
            EmitSignal(SignalName.Destroyed);
            return;
        }
        foreach (SmashPlatform platform in Platforms())
            if (!platform.IsLoose && platform.FromRound == Round && !platform.IsUp)
            {
                MakeRoom(platform);
                platform.ShowRound(Round, false);
            }
        if (_brain.HasLostClaw && Claw != null)
        {
            // The claw he was just hit on comes off where it lies.
            _lost = _side;
            _loose = Claw.Instantiate<LooseClaw>();
            _loose.Position = _target + Vector3.Up * 0.1f;
            _loose.Rotation = new Vector3(0f, Mathf.Atan2(_joint.Position.X - _target.X, _joint.Position.Z - _target.Z), 0f);
            _loose.Leash = ArenaRadius - 1.5f;
            _litter.AddChild(_loose);
        }
    }

    // A pot standing where a new platform rises breaks first.
    private void MakeRoom(SmashPlatform rising)
    {
        foreach (SmashPlatform pot in _pots)
            if (IsInstanceValid(pot) && Gap(rising, pot.Position) < pot.Size.X * 0.7f)
                pot.Smash();
        ForgetBrokenPots();
    }

    private void Sweep(Vector3 frog, float along)
    {
        float before = _sweepNow;
        _sweepNow = _sweepStart + _sweepWay * Mathf.DegToRad(SweepDegrees) * along;
        Vector3 from = Flat(frog - _body.Position);
        float far = Mathf.Max(from.Length(), 1f), spot = Mathf.Atan2(from.X, from.Z);
        if (frog.Y >= SweepHeight || frog.Y < -1.4f || far > EdgeAt(spot) + 1f
            || !LobsterBrain.SweepPasses(before, _sweepNow, spot, ClawHalf / far))
            return;
        Hit(frog, new Vector3(from.Z, 0f, -from.X) * _sweepWay);
    }

    private float EdgeAt(float angle) => LobsterBrain.ToEdge(new Vector2(_body.Position.X, _body.Position.Z), angle, ArenaRadius);

    private void LandSnap()
    {
        _body.Position = _to;
        SmashAround(_to, BodyRadius, BodyTop);
        if (Wave == null)
            return;
        var wave = Wave.Instantiate<ShockWave>();
        wave.Speed = WaveSpeed;
        wave.Height = WaveHeight;
        wave.PushSpeed = WavePush;
        wave.Reach = ArenaRadius + _to.Length();
        wave.Position = _to + Vector3.Up * 0.02f;
        wave.HitPlayer += () => EmitSignal(SignalName.HitPlayer);
        _litter.AddChild(wave);
    }

    // One on the frog and one on each side of him, so standing still fails and so does stopping one step away.
    private void PickPotSpots(Vector3 frog)
    {
        _potSpots.Clear();
        float turn = _dice.RandfRange(0f, Mathf.Tau);
        for (int i = 0; i < 3; i++)
        {
            _potDown[i] = false;
            Vector3 way = new(Mathf.Cos(turn + i * Mathf.Pi), 0f, Mathf.Sin(turn + i * Mathf.Pi));
            Vector3 spot = i == 0 ? Flat(frog) : Flat(frog) + way * PotSpread;
            if (i > 0)
            {
                // The side ones land where they can stand as platforms.
                if (spot.Length() < NearestPot + 0.1f)
                    spot = (spot.Length() > 0.1f ? spot.Normalized() : way) * (NearestPot + 0.1f);
                spot = spot.LimitLength(ArenaRadius - 2f);
                if (_potSpots.Exists(other => Flat(other - spot).Length() < PotRadius * 2f))
                    continue;
            }
            _potSpots.Add(spot with { Y = GroundAt(spot, frog.Y + 4f) });
        }
    }

    // Closer than this and his own tail snap could drop him on a pot.
    private float NearestPot => SnapReach + BodyRadius + 1.6f;

    private void FlyPots(Vector3 frog, float step)
    {
        if (_potClock < 0f)
            return;
        _potClock += step;
        for (int i = 0; i < _potSpots.Count; i++)
        {
            if (_potDown[i])
                continue;
            float now = Mathf.Clamp((_potClock - i * 0.15f) / PotFlight, 0f, 1f);
            Mark(_marks[i], _potSpots[i], PotRadius, 1f, true);
            FlyPot(i, _potSpots[i], now);
            if (now < 1f)
                continue;
            _potDown[i] = true;
            _flying[i].Visible = _marks[i].Visible = false;
            bool under = IsUnder(frog, _potSpots[i], PotRadius);
            if (under)
                Hit(frog, Flat(frog - _potSpots[i]));
            LandPot(_potSpots[i], under);
        }
        if (_potClock > PotFlight + 0.5f)
            _potClock = -1f;
    }

    // Two in three stay as a platform and the third spills a robot. One that lands on something just breaks.
    private void LandPot(Vector3 spot, bool onFrog)
    {
        bool spills = ++_thrown % 3 == 0;
        ForgetBrokenPots();
        if (onFrog)
            return;
        if (spills)
        {
            _robots.RemoveAll(robot => !IsInstanceValid(robot));
            if (PotRobot == null || _robots.Count >= MostRobots)
                return;
            var robot = PotRobot.Instantiate<Node3D>();
            robot.Position = spot + Vector3.Up * 0.1f;
            _litter.AddChild(robot);
            _robots.Add(robot);
            return;
        }
        if (Pot == null || MostPots == 0 || spot.Y > 0.3f || Flat(spot).Length() < NearestPot)
            return;
        var pot = Pot.Instantiate<SmashPlatform>();
        foreach (SmashPlatform other in Platforms())
            if (other.IsUp && Gap(other, spot) < pot.Size.X * 0.7f)
            {
                pot.Free();
                return;
            }
        if (_pots.Count >= MostPots)
        {
            _pots[0].Smash();
            _pots.RemoveAt(0);
        }
        pot.IsLoose = true;
        pot.Position = spot + Vector3.Up * pot.Size.Y * 0.5f;
        _litter.AddChild(pot);
        _pots.Add(pot);
    }

    private void Hit(Vector3 frog, Vector3 way)
    {
        way = way.Length() > 0.1f ? way.Normalized() : Vector3.Back;
        Vector2 safe = LobsterBrain.SafeKnock(new Vector2(frog.X, frog.Z), new Vector2(way.X, way.Z), HitSpeed * 0.6f, ArenaRadius - 1.5f);
        if (_player.KnockBack(GlobalBasis * new Vector3(safe.X, 0f, safe.Y) * HitSpeed + Vector3.Up * HitLift))
            EmitSignal(SignalName.HitPlayer);
    }

    private void TouchPlayer(Vector3 frog)
    {
        // Falling onto the joint counts without the tongue.
        if (Mood == LobsterBrain.Mood.Stuck && !_caught)
        {
            Vector3 onto = frog - _joint.Position;
            if (Flat(onto).Length() < 1.4f && onto.Y > -0.8f && onto.Y < 0.9f && _player.Velocity.Y < -0.1f && _feet > _joint.GlobalPosition.Y)
            {
                BeHit();
                return;
            }
        }

        // His middle is not solid to the frog, so it can never trap him. It sheds him instead, whatever side he is on.
        Vector3 away = Flat(frog - _body.Position);
        if (_player.IsDefeated || _caught || away.Length() > BodyRadius + FrogRadius || frog.Y > _body.Position.Y + BodyTop || frog.Y < -1.8f)
            return;
        Vector3 way = GlobalBasis * (away.Length() > 0.1f ? away.Normalized() : _body.Basis.Z);
        if (frog.Y > BodyTop - 1.2f && _player.Velocity.Y <= 0f)
            _player.BounceUp(9f); // No resting on his back.
        float outward = _player.Velocity.Dot(way);
        if (outward < ShoveSpeed)
            _player.Velocity += way * (ShoveSpeed - outward);
    }

    private static Vector3 Flat(Vector3 v) => new(v.X, 0f, v.Z);
}
