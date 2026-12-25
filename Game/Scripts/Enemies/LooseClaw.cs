using Godot;

/// <summary>The claw that comes off for the last round and crawls after the frog. A stomp or the tongue flips it over for a while; it never dies on its own.</summary>
public partial class LooseClaw : CharacterBody3D, ITongueTarget
{
    /// <summary>The frog runs at 10.</summary>
    [Export(PropertyHint.Range, "0,12,0.5")] public float Speed { get; set; } = 5.5f;
    [Export(PropertyHint.Range, "0.5,10,0.5")] public float FlippedTime { get; set; } = 2.5f;
    /// <summary>Lies still this long after it comes off, and hurts nobody.</summary>
    [Export(PropertyHint.Range, "0,5,0.1")] public float StartTime { get; set; } = 1.5f;
    /// <summary>It stops and gloats this long after pinching him.</summary>
    [Export(PropertyHint.Range, "0,5,0.1")] public float GloatTime { get; set; } = 1.2f;
    [ExportGroup("Hits")]
    [Export(PropertyHint.Range, "0,20,0.5")] public float BumpSpeed { get; set; } = 9f;
    [Export(PropertyHint.Range, "0,20,0.5")] public float BumpLift { get; set; } = 5f;
    [Export(PropertyHint.Range, "0,20,0.5")] public float StompBounce { get; set; } = 6.5f;
    [Export(PropertyHint.Range, "0,20,0.5")] public float StompBounceHeld { get; set; } = 12.5f;

    private const float Top = 1.2f, Contact = 1.5f, HalfLength = 0.9f, PlayerHeight = 1.8f, Gravity = 24f;
    private PlayerController _player;
    private Node3D _visual;
    private float _flipped, _wait, _feet, _clock;
    private float _around, _side = 1f; // Going round something in its way.
    private bool _caught;

    /// <summary>It never crawls farther than this from the middle of its parent, or it would follow him off the dock.</summary>
    public float Leash { get; set; } = 21.5f;
    public bool IsFlipped => _flipped > 0f;
    public Vector3 TonguePerch => GlobalPosition + Vector3.Up * Top;

    public override void _Ready()
    {
        _visual = GetNode<Node3D>("Visual");
        _wait = StartTime;
    }

    public bool TakeTongueHit(Vector3 direction) => _caught = IsInstanceValid(_player);

    public override void _PhysicsProcess(double delta)
    {
        float step = (float)delta;
        if (!FindPlayer())
            return;
        _flipped -= step;
        _wait -= step;
        if (_caught)
        {
            if (_player.HasZippedTo(this))
                Flip();
            _caught = _player.IsZippingTo(this);
            Pose(false, step);
            return;
        }

        Vector3 to = _player.GlobalPosition - GlobalPosition;
        Vector3 flat = new(to.X, 0f, to.Z);
        bool crawls = !IsFlipped && _wait <= 0f && flat.Length() > 0.2f;
        Vector3 go = crawls ? flat.Normalized() * Speed : Vector3.Zero;
        _around -= step;
        if (crawls && _around > 0f)
            go = go.Rotated(Vector3.Up, 1.4f * _side);
        if (crawls)
            Rotation = new Vector3(0f, Mathf.LerpAngle(Rotation.Y, Mathf.Atan2(-go.X, -go.Z), 1f - Mathf.Exp(-6f * step)), 0f);
        Vector3 next = Position + go * step;
        if (new Vector2(next.X, next.Z).Length() > Leash)
            go = Vector3.Zero;
        Velocity = new Vector3(go.X, IsOnFloor() ? 0f : Velocity.Y - Gravity * step, go.Z);
        MoveAndSlide();
        if (crawls && IsOnWall() && GetRealVelocity().Length() < Speed * 0.5f)
        {
            _side = _around > 0f ? -_side : _side; // Blocked that way too.
            _around = 0.7f;
        }
        TouchPlayer(flat, to.Y);
        Pose(crawls, step);
        _feet = _player.GlobalPosition.Y;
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
        _feet = _player.GlobalPosition.Y;
        return true;
    }

    private void TouchPlayer(Vector3 flat, float up)
    {
        // From the nearest point along its middle, so its whole length counts.
        Vector3 forward = -GlobalBasis.Z;
        flat -= forward * Mathf.Clamp(flat.Dot(forward), -HalfLength, HalfLength);
        if (flat.Length() > Contact || up > Top || up < -PlayerHeight)
            return;
        if (ClockerBrain.IsStomp(_feet, GlobalPosition.Y, Top, _player.Velocity.Y))
            Flip();
        else if (!IsFlipped && _wait <= 0f)
        {
            Vector3 way = flat.Length() > 0.05f ? flat.Normalized() : -GlobalBasis.Z;
            if (_player.KnockBack(way * BumpSpeed + Vector3.Up * BumpLift))
                _wait = GloatTime;
        }
    }

    private void Flip()
    {
        _flipped = FlippedTime;
        _player.BounceOff(StompBounce, StompBounceHeld);
    }

    // It rolls onto its back, kicks in the last second before it gets up, and waddles as it crawls.
    private void Pose(bool crawls, float step)
    {
        _clock += step;
        float wobble = crawls ? Mathf.Sin(_clock * 14f) * 0.1f : IsFlipped && _flipped < 1f ? Mathf.Sin(_clock * 40f) * 0.2f : 0f;
        float turn = Mathf.Lerp(_visual.Rotation.Z, (IsFlipped ? Mathf.Pi : 0f) + wobble, 1f - Mathf.Exp(-14f * step));
        _visual.Rotation = new Vector3(0f, 0f, turn);
    }
}
