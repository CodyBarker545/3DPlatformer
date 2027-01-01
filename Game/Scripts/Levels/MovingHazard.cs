using Godot;

/// <summary>Something that slides or rolls along a straight way for ever and knocks him back: a log, a saw. What it looks like are its children.</summary>
public partial class MovingHazard : Node3D
{
    [Export] public Vector3 Travel;
    [Export(PropertyHint.Range, "0.2,30,0.1")] public float Seconds { get; set; } = 3f;
    /// <summary>Goes back the way it came. Otherwise it starts over at the beginning.</summary>
    [Export] public bool Returns;
    /// <summary>How far into its way it starts, from 0 to 1.</summary>
    [Export(PropertyHint.Range, "0,1,0.01")] public float Ahead { get; set; }
    /// <summary>Half its size. It hits when his body touches this box.</summary>
    [Export] public Vector3 Half = Vector3.One;
    /// <summary>Turns a second, round its own axis.</summary>
    [Export] public Vector3 Spin;
    [Export(PropertyHint.Range, "0,20,0.5")] public float Push { get; set; } = 7f;
    [Export(PropertyHint.Range, "0,20,0.5")] public float Lift { get; set; } = 6f;

    private const float FrogHalf = 0.35f;
    private const float FrogHeight = 1.7f;
    private Vector3 _from;
    private double _time;
    private PlayerController _player;

    public override void _Ready() => _from = Position;

    public override void _PhysicsProcess(double delta)
    {
        _time += delta;
        float t = (float)Mathf.PosMod(_time / Seconds + Ahead, Returns ? 2.0 : 1.0);
        Position = _from + Travel * (t > 1f ? 2f - t : t);
        foreach (Node child in GetChildren())
            if (child is Node3D look)
                look.Rotation += Spin * Mathf.Tau * (float)delta;

        _player ??= GetTree().GetFirstNodeInGroup("player") as PlayerController;
        if (_player == null)
            return;
        Vector3 away = _player.GlobalPosition - GlobalPosition;
        if (Mathf.Abs(away.X) > Half.X + FrogHalf || Mathf.Abs(away.Z) > Half.Z + FrogHalf || away.Y > Half.Y || away.Y < -Half.Y - FrogHeight)
            return;
        Vector3 push = Travel with { Y = 0f };
        if (Returns || push.LengthSquared() < 0.01f)
            push = away with { Y = 0f };
        _player.KnockBack(push.Normalized() * Push + Vector3.Up * Lift);
    }
}
