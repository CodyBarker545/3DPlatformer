using Godot;

/// <summary>
/// A runner who races him along fixed points: the ant, in every level. He starts it by standing beside the rival. Any way to the finish counts.
/// This node stands at the start; its child "Body" is what runs.
/// </summary>
public partial class RaceRival : Challenge
{
    public enum Phase { Waiting, Ready, Racing, Over }

    /// <summary>The way it runs, in this node's space. The last point is the finish.</summary>
    [Export] public Vector3[] Route = [];
    [Export(PropertyHint.Range, "2,20,0.1")] public float Speed { get; set; } = 8f;
    [Export(PropertyHint.Range, "1,10,0.5")] public float StartRadius { get; set; } = 3.5f;
    [Export(PropertyHint.Range, "1,10,0.5")] public float FinishRadius { get; set; } = 4f;
    [Export(PropertyHint.Range, "0,5,0.5")] public float CountDown { get; set; } = 3f;
    [Export(PropertyHint.Range, "0,2,0.05")] public float HopHeight { get; set; } = 0.35f;

    [Export] public string Rival { get; set; } = "ant";
    [Export] public string Goal { get; set; } = "lighthouse";

    /// <summary>Goes up the pole at the finish when the player gets there first.</summary>
    [Export] public Node3D Flag;
    [Export(PropertyHint.Range, "1,20,0.1")] public float FlagTop { get; set; } = 7.9f;
    [Export(PropertyHint.Range, "0.1,5,0.1")] public float FlagSeconds { get; set; } = 1.2f;

    public Phase Now { get; private set; }
    public double Elapsed { get; private set; }

    private Node3D _body;
    private int _next;
    private Vector3 _at;

    public override void _Ready()
    {
        base._Ready();
        _body = GetNode<Node3D>("Body");
    }

    public override void _PhysicsProcess(double delta)
    {
        Vector3 player = ToLocal(Player.GlobalPosition);
        switch (Now)
        {
            case Phase.Waiting:
                if (!IsDone && player.Length() < StartRadius && Player.IsOnFloor())
                {
                    Now = Phase.Ready;
                    Elapsed = 0;
                }
                break;
            case Phase.Ready:
                Elapsed += delta;
                Say($"Race to the {Goal}!   {Mathf.CeilToInt(CountDown - Elapsed)}", 1);
                if (player.Length() > StartRadius + 1.5f)
                {
                    Say($"Too soon! Wait beside the {Rival}", 3);
                    Now = Phase.Waiting;
                }
                else if (Elapsed >= CountDown)
                {
                    Now = Phase.Racing;
                    Elapsed = 0;
                }
                break;
            case Phase.Racing:
                Elapsed += delta;
                if (player.DistanceTo(Route[^1]) < FinishRadius)
                {
                    Finish($"You win! {Elapsed:0.0} s");
                    if (Flag != null)
                        CreateTween().SetTrans(Tween.TransitionType.Sine).TweenProperty(Flag, "position:y", FlagTop, FlagSeconds);
                    Rest();
                }
                else if (Run((float)delta))
                {
                    Say($"The {Rival} wins: {Elapsed:0.0} s. Is there a shorter way? Meet him at the start to try again", 5);
                    Rest();
                }
                else
                    Say(Elapsed < 1.5 ? $"Go!   {Elapsed:0.0} s" : $"{Elapsed:0.0} s", 1);
                break;
            case Phase.Over:
                Elapsed += delta;
                if (Elapsed < 4)
                    break;
                Now = Phase.Waiting;
                _next = 0;
                _at = _body.Position = Vector3.Zero;
                break;
        }
    }

    private void Rest()
    {
        Now = Phase.Over;
        Elapsed = 0;
    }

    // Returns true at the finish.
    private bool Run(float delta)
    {
        float left = Speed * delta;
        while (_next < Route.Length && left > 0f)
        {
            Vector3 way = Route[_next] - _at;
            if (way.Length() > left)
            {
                _at += way.Normalized() * left;
                if (way.X * way.X + way.Z * way.Z > 0.01f)
                    _body.Rotation = new Vector3(0f, Mathf.Atan2(way.X, way.Z), 0f);
                break;
            }
            left -= way.Length();
            _at = Route[_next++];
        }
        _body.Position = _at + Vector3.Up * Mathf.Abs(Mathf.Sin((float)Elapsed * 9f)) * HopHeight;
        return _next >= Route.Length;
    }
}
