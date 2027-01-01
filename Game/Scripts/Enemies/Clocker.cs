using Godot;

/// <summary>
/// The first robot: mopes about, is startled to find the frog there, then rushes at him slowly.
/// One stomp destroys him, and the tongue zips the frog in for one.
/// </summary>
public partial class Clocker : CharacterBody3D, ITongueTarget, IBlastTarget
{
    [Signal] public delegate void StartledEventHandler();
    [Signal] public delegate void BumpedPlayerEventHandler();
    [Signal] public delegate void DestroyedEventHandler();

    [ExportGroup("Senses")]
    /// <summary>How close the frog gets before he notices.</summary>
    [Export(PropertyHint.Range, "1,20,0.5")] public float SightRange { get; set; } = 6f;
    /// <summary>He gives up when the frog is farther than this.</summary>
    [Export(PropertyHint.Range, "1,30,0.5")] public float LoseRange { get; set; } = 11f;
    [Export(PropertyHint.Range, "0,2,0.05")] public float StartleTime { get; set; } = 0.6f;
    /// <summary>He stops and laughs this long after bumping the frog, which is a chance to hit him back.</summary>
    [Export(PropertyHint.Range, "0,3,0.05")] public float RecoverTime { get; set; } = 1.2f;
    /// <summary>How long he keeps coming once something hides the frog.</summary>
    [Export(PropertyHint.Range, "0,10,0.1")] public float ForgetTime { get; set; } = 1.5f;
    [ExportGroup("Movement")]
    [Export(PropertyHint.Range, "0,10,0.1")] public float MopeSpeed { get; set; } = 0.8f;
    /// <summary>The frog runs at 10.</summary>
    [Export(PropertyHint.Range, "0,15,0.1")] public float RushSpeed { get; set; } = 3.2f;
    /// <summary>Degrees a second while rushing. Low enough that he can be sidestepped.</summary>
    [Export(PropertyHint.Range, "10,720,10")] public float RushTurnRate { get; set; } = 150f;
    /// <summary>How far he wanders from where he started.</summary>
    [Export(PropertyHint.Range, "0,20,0.5")] public float WanderRadius { get; set; } = 3f;
    [ExportGroup("Hits")]
    [Export(PropertyHint.Range, "0,20,0.5")] public float BumpSpeed { get; set; } = 9f;
    [Export(PropertyHint.Range, "0,20,0.5")] public float BumpLift { get; set; } = 5f;
    [Export(PropertyHint.Range, "0,20,0.5")] public float StompBounce { get; set; } = 6.5f;
    /// <summary>The bounce when jump is held.</summary>
    [Export(PropertyHint.Range, "0,20,0.5")] public float StompBounceHeld { get; set; } = 12.5f;

    private const float Gravity = 24f;
    private const float BodyHeight = 1.2f;
    private const float ContactRadius = 0.9f;
    private const float StompReach = 1.05f;
    private const float StompDeathDelay = 0.1f;
    private const float PlayerHeight = 1.8f;
    private const uint WorldLayer = 1;

    private readonly ClockerBrain _brain = new();
    private readonly RandomNumberGenerator _random = new();
    private PlayerController _player;
    private Vector3 _home;
    private Vector3 _wanderTarget;
    private float _wanderPause;
    private float _playerFeet;
    private float _deathDelay = -1f;
    private bool _caught;

    public ClockerBrain.Mood Mood => _brain.Current;
    public bool IsDying => _deathDelay >= 0f;
    public Vector3 TonguePerch => GlobalPosition + Vector3.Up * BodyHeight;
    public bool WasStomped { get; private set; }

    private ClockerBrain.Settings Senses => new(SightRange, LoseRange, StartleTime, RecoverTime, ForgetTime);

    public override void _Ready()
    {
        _home = _wanderTarget = GlobalPosition;
        _random.Seed = GetPath().ToString().Hash();
        _wanderPause = _random.RandfRange(0f, 1.5f);
    }

    public override void _PhysicsProcess(double delta)
    {
        float step = (float)delta;
        if (IsDying)
        {
            _deathDelay -= step;
            Fall(step);
            MoveAndSlide();
            if (_deathDelay < 0f)
                BlowUp();
            return;
        }

        if (!FindPlayer() || (_caught && WaitForZip()) || IsDying)
            return;

        Vector3 offset = _player.GlobalPosition - GlobalPosition;
        Vector3 toPlayer = new(offset.X, 0f, offset.Z);
        if (_brain.Step(offset.Length(), CanSeePlayer(), step, Senses) && Mood == ClockerBrain.Mood.Startled)
        {
            // Jumps out of his skin.
            Velocity = -toPlayer.Normalized() * 1.5f + Vector3.Up * 5f;
            EmitSignal(SignalName.Startled);
        }

        Move(toPlayer, step);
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
        // Contact is judged below, so he never acts as a floor or a wall for the frog.
        AddCollisionExceptionWith(_player);
        _playerFeet = _player.GlobalPosition.Y;
        return true;
    }

    private bool CanSeePlayer()
    {
        using var query = PhysicsRayQueryParameters3D.Create(GlobalPosition + Vector3.Up * 0.9f,
            _player.GlobalPosition + Vector3.Up * 0.9f, WorldLayer, [_player.GetRid()]);
        return GetWorld3D().DirectSpaceState.IntersectRay(query).Count == 0;
    }

    private void Move(Vector3 toPlayer, float step)
    {
        Vector3 walk = Vector3.Zero;
        switch (Mood)
        {
            case ClockerBrain.Mood.Mope:
                walk = Wander(step);
                break;
            case ClockerBrain.Mood.Startled:
                Face(toPlayer, 720f * step);
                break;
            case ClockerBrain.Mood.Recover:
                Face(toPlayer, 300f * step); // Laughs right at him.
                break;
            case ClockerBrain.Mood.Rush:
                Face(toPlayer, RushTurnRate * step);
                walk = -GlobalBasis.Z * RushSpeed;
                break;
        }

        if (walk != Vector3.Zero && IsOnFloor() && !FloorAhead(walk.Normalized()))
        {
            walk = Vector3.Zero;
            _wanderTarget = _home;
        }
        // The startled hop keeps its own speed until he lands.
        if (Mood != ClockerBrain.Mood.Startled || (IsOnFloor() && Velocity.Y <= 0f))
            Velocity = new Vector3(walk.X, Velocity.Y, walk.Z);
        Fall(step);
        MoveAndSlide();
    }

    private Vector3 Wander(float step)
    {
        Vector3 toTarget = _wanderTarget - GlobalPosition;
        toTarget.Y = 0f;
        if (_wanderPause > 0f)
        {
            _wanderPause -= step;
            return Vector3.Zero;
        }
        if (toTarget.Length() < 0.2f || IsOnWall())
        {
            _wanderPause = _random.RandfRange(1f, 2.5f);
            _wanderTarget = _home + new Vector3(_random.RandfRange(-1f, 1f), 0f, _random.RandfRange(-1f, 1f)) * WanderRadius;
            return Vector3.Zero;
        }
        Face(toTarget, 90f * step);
        return -GlobalBasis.Z * MopeSpeed;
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
        Vector3 from = GlobalPosition + direction * 0.7f + Vector3.Up * 0.5f;
        using var query = PhysicsRayQueryParameters3D.Create(from, from + Vector3.Down * 1.2f, WorldLayer, [_player.GetRid()]);
        return GetWorld3D().DirectSpaceState.IntersectRay(query).Count > 0;
    }

    private void Fall(float step)
    {
        if (!IsOnFloor() || Velocity.Y > 0f)
            Velocity += Vector3.Down * Gravity * step;
    }

    private void TouchPlayer()
    {
        Vector3 offset = _player.GlobalPosition - GlobalPosition;
        float distance = new Vector2(offset.X, offset.Z).Length();
        if (offset.Y > BodyHeight || offset.Y < -PlayerHeight || distance > StompReach)
            return;

        if (ClockerBrain.IsStomp(_playerFeet, GlobalPosition.Y, BodyHeight, _player.Velocity.Y))
        {
            BeStomped();
        }
        else if (distance <= ContactRadius)
        {
            Vector3 away = distance > 0.01f ? new Vector3(offset.X, 0f, offset.Z) / distance : -GlobalBasis.Z;
            if (!_player.KnockBack(away * BumpSpeed + Vector3.Up * BumpLift))
                return;
            _brain.Bumped(Senses);
            EmitSignal(SignalName.BumpedPlayer);
        }
    }

    private void BeStomped()
    {
        WasStomped = true;
        _player.BounceOff(StompBounce, StompBounceHeld);
        Velocity = Vector3.Zero;
        StartDying(StompDeathDelay);
    }

    /// <summary>He is held still while the frog zips in, then takes it like a stomp.</summary>
    public bool TakeTongueHit(Vector3 direction)
    {
        if (IsDying || !IsInstanceValid(_player))
            return false;
        Velocity = Vector3.Zero;
        return _caught = true;
    }

    // Returns false once the frog has landed on him or the tongue has lost him.
    private bool WaitForZip()
    {
        if (_player.HasZippedTo(this))
            BeStomped();
        return _caught = !IsDying && _player.IsZippingTo(this);
    }

    public void TakeBlast()
    {
        if (!IsDying)
            StartDying(StompDeathDelay);
    }

    private void StartDying(float delay)
    {
        _deathDelay = delay;
        CollisionLayer = 0; // A second shot passes through.
    }

    private void BlowUp()
    {
        RobotTally.Add(this);
        EmitSignal(SignalName.Destroyed);
        QueueFree();
    }
}
