using Godot;

/// <summary>
/// A walking bomb. It comes to the boil when it sees the frog, runs at him and bursts, taking other robots along.
/// Until it runs one hit destroys it. After that it is too hot to touch: outrun it, or lead it to the others.
/// </summary>
public partial class CoffeeMachine : CharacterBody3D, ITongueTarget, IBlastTarget
{
    [Signal] public delegate void BoiledEventHandler();
    /// <summary>A hit that it was too hot for.</summary>
    [Signal] public delegate void BlockedEventHandler();
    /// <summary>It went off by itself. Destroyed follows.</summary>
    [Signal] public delegate void ExplodedEventHandler();
    [Signal] public delegate void HitPlayerEventHandler();
    [Signal] public delegate void DestroyedEventHandler();

    /// <summary>A little longer than the tongue, so he has to step closer to stop it in time.</summary>
    [Export(PropertyHint.Range, "1,30,0.5")] public float SightRange { get; set; } = 10f;
    [ExportGroup("Fuse")]
    /// <summary>The warning, and his chance to stop it.</summary>
    [Export(PropertyHint.Range, "0.1,5,0.05")] public float BoilTime { get; set; } = 1f;
    [Export(PropertyHint.Range, "0.5,10,0.1")] public float FuseTime { get; set; } = 3f;
    /// <summary>It bursts at once when it gets this close to him.</summary>
    [Export(PropertyHint.Range, "0.5,3,0.05")] public float TouchRange { get; set; } = 1.1f;
    [ExportGroup("Running")]
    /// <summary>Metres a second. The frog runs at 10.</summary>
    [Export(PropertyHint.Range, "1,20,0.5")] public float RunSpeed { get; set; } = 8.5f;
    [Export(PropertyHint.Range, "0,720,10")] public float TurnRate { get; set; } = 200f;
    [ExportGroup("Burst")]
    /// <summary>Walls shelter him from it.</summary>
    [Export(PropertyHint.Range, "0.5,10,0.1")] public float BlastRadius { get; set; } = 3f;
    /// <summary>Seconds before one burst sets off the next machine.</summary>
    [Export(PropertyHint.Range, "0.02,1,0.01")] public float ChainDelay { get; set; } = 0.15f;
    [Export(PropertyHint.Range, "0,20,0.5")] public float BumpSpeed { get; set; } = 11f;
    [Export(PropertyHint.Range, "0,20,0.5")] public float BumpLift { get; set; } = 7f;
    [ExportGroup("Hits")]
    [Export(PropertyHint.Range, "0,20,0.5")] public float StompBounce { get; set; } = 6.5f;
    [Export(PropertyHint.Range, "0,20,0.5")] public float StompBounceHeld { get; set; } = 12.5f;

    private const float Gravity = 24f;
    private const float BodyHeight = 1.85f;
    private const float StompReach = 0.9f;
    private const float StompDeathDelay = 0.1f;
    private const float PlayerHeight = 1.8f;
    private const uint WorldLayer = 1;
    private const uint RobotLayer = 2;

    private readonly CoffeeMachineBrain _brain = new();
    private PlayerController _player;
    private float _playerFeet;
    private float _deathDelay = -1f;
    private bool _caught;

    public CoffeeMachineBrain.Mood Mood => _brain.Current;
    public float Progress => _brain.Progress;
    public bool IsHot => _brain.IsHot;
    public bool IsDying => _deathDelay >= 0f;
    public Vector3 TonguePerch => GlobalPosition + Vector3.Up * BodyHeight;
    public Vector3 Center => GlobalPosition + Vector3.Up * 0.9f;

    private CoffeeMachineBrain.Settings Temper => new(SightRange, BoilTime, FuseTime, TouchRange);

    public override void _PhysicsProcess(double delta)
    {
        float step = (float)delta;
        if (IsDying)
        {
            _deathDelay -= step;
            if (_deathDelay < 0f)
                BlowUp();
            return;
        }
        if (!FindPlayer() || (_caught && WaitForZip()) || IsDying)
            return;

        Vector3 offset = _player.GlobalPosition - GlobalPosition;
        if (_brain.Step(offset.Length(), CanReach(_player.GlobalPosition + Vector3.Up * 0.9f), step, Temper))
        {
            if (Mood == CoffeeMachineBrain.Mood.Burst)
            {
                Explode();
                return;
            }
            if (Mood == CoffeeMachineBrain.Mood.Boil)
                EmitSignal(SignalName.Boiled);
        }
        Run(new Vector3(offset.X, 0f, offset.Z), step);
        TouchPlayer();
        _playerFeet = _player.GlobalPosition.Y;
    }

    private bool FindPlayer()
    {
        if (IsInstanceValid(_player))
            return true;
        _player = GetTree().GetFirstNodeInGroup("player") as PlayerController;
        if (_player == null)
            return false;
        // Contact is judged below, so it never acts as a floor or a wall for the frog.
        AddCollisionExceptionWith(_player);
        _playerFeet = _player.GlobalPosition.Y;
        return true;
    }

    /// <summary>Nothing solid in between, for its eye and for its burst.</summary>
    private bool CanReach(Vector3 point)
    {
        using var query = PhysicsRayQueryParameters3D.Create(Center, point, WorldLayer, [_player.GetRid()]);
        return GetWorld3D().DirectSpaceState.IntersectRay(query).Count == 0;
    }

    private void Run(Vector3 toPlayer, float step)
    {
        Vector3 run = Vector3.Zero;
        if (Mood != CoffeeMachineBrain.Mood.Idle)
            Face(toPlayer, TurnRate * step);
        if (Mood == CoffeeMachineBrain.Mood.Chase && (!IsOnFloor() || FloorAhead(-GlobalBasis.Z)))
            run = -GlobalBasis.Z * RunSpeed;
        float fall = IsOnFloor() && Velocity.Y <= 0f ? 0f : Velocity.Y - Gravity * step;
        Velocity = new Vector3(run.X, fall, run.Z);
        MoveAndSlide();
    }

    private void Face(Vector3 direction, float maximumDegrees)
    {
        if (direction.LengthSquared() < 0.0001f)
            return;
        float turn = Mathf.AngleDifference(Rotation.Y, Mathf.Atan2(-direction.X, -direction.Z));
        float limit = Mathf.DegToRad(maximumDegrees);
        RotateY(Mathf.Clamp(turn, -limit, limit));
    }

    private bool FloorAhead(Vector3 direction)
    {
        Vector3 from = GlobalPosition + direction * 0.8f + Vector3.Up * 0.5f;
        using var query = PhysicsRayQueryParameters3D.Create(from, from + Vector3.Down * 1.7f, WorldLayer, [_player.GetRid()]);
        return GetWorld3D().DirectSpaceState.IntersectRay(query).Count > 0;
    }

    private void TouchPlayer()
    {
        Vector3 offset = _player.GlobalPosition - GlobalPosition;
        float distance = new Vector2(offset.X, offset.Z).Length();
        if (offset.Y > BodyHeight || offset.Y < -PlayerHeight || distance > StompReach
            || !ClockerBrain.IsStomp(_playerFeet, GlobalPosition.Y, BodyHeight, _player.Velocity.Y))
            return;
        if (!IsHot)
        {
            BeStomped();
            return;
        }
        // The lid throws him off, high enough to get clear if he jumps.
        _player.BounceOff(StompBounce, StompBounceHeld);
        EmitSignal(SignalName.Blocked);
    }

    private void BeStomped()
    {
        _player.BounceOff(StompBounce, StompBounceHeld);
        Velocity = Vector3.Zero;
        _deathDelay = StompDeathDelay;
        CollisionLayer = 0; // A second shot passes through.
    }

    /// <summary>Before it runs, it is held still while the frog zips in, then takes it like a stomp.</summary>
    public bool TakeTongueHit(Vector3 direction)
    {
        if (IsDying || !IsInstanceValid(_player))
            return false;
        if (IsHot)
        {
            EmitSignal(SignalName.Blocked);
            return false;
        }
        Velocity = Vector3.Zero;
        return _caught = true;
    }

    // Returns false once the frog has landed on it or the tongue has lost it.
    private bool WaitForZip()
    {
        if (_player.HasZippedTo(this))
            BeStomped();
        return _caught = !IsDying && _player.IsZippingTo(this);
    }

    public void TakeBlast()
    {
        if (!IsDying)
            _brain.Light(ChainDelay);
    }

    private void Explode()
    {
        CollisionLayer = 0;
        using var shape = new SphereShape3D { Radius = BlastRadius };
        using var around = new PhysicsShapeQueryParameters3D
        {
            Shape = shape, Transform = new Transform3D(Basis.Identity, Center), CollisionMask = RobotLayer, Exclude = [GetRid()]
        };
        foreach (var found in GetWorld3D().DirectSpaceState.IntersectShape(around, 32))
            if (found["collider"].AsGodotObject() is IBlastTarget target and Node3D robot
                && CanReach(robot.GlobalPosition + Vector3.Up * 0.7f))
                target.TakeBlast();

        Vector3 offset = _player.GlobalPosition + Vector3.Up * 0.75f - Center;
        if (offset.Length() <= BlastRadius && CanReach(Center + offset))
        {
            var away = new Vector3(offset.X, 0f, offset.Z);
            away = away.LengthSquared() > 0.0001f ? away.Normalized() : -GlobalBasis.Z;
            if (_player.KnockBack(away * BumpSpeed + Vector3.Up * BumpLift))
                EmitSignal(SignalName.HitPlayer);
        }
        // Not counted in RobotTally: the frog did not destroy this one. Those it takes along are.
        EmitSignal(SignalName.Exploded);
        EmitSignal(SignalName.Destroyed);
        QueueFree();
    }

    private void BlowUp()
    {
        RobotTally.Add(this);
        EmitSignal(SignalName.Destroyed);
        QueueFree();
    }
}
