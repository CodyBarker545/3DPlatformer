using Godot;

/// <summary>Down a chute in one go: from the top to the finish without standing on anything else, before the time is up.</summary>
public partial class SlideRun : Challenge
{
    /// <summary>Where the run counts as finished, in this node's space.</summary>
    [Export] public Vector3 End;
    [Export(PropertyHint.Range, "1,10,0.5")] public float EndRadius { get; set; } = 5f;
    [Export(PropertyHint.Range, "3,60,0.5")] public float Seconds { get; set; } = 15f;
    /// <summary>He has to start this near the top.</summary>
    [Export(PropertyHint.Range, "1,30,1")] public float StartRadius { get; set; } = 9f;

    public bool IsRunning { get; private set; }
    public double Elapsed { get; private set; }

    private const double Grace = 0.15; // The tick he lands back on the chute counts as plain floor.
    private double _off;

    public override void _PhysicsProcess(double delta)
    {
        if (IsDone)
            return;
        Vector3 at = ToLocal(Player.GlobalPosition);
        if (!IsRunning)
        {
            if (!Player.IsOnChute || at.Length() > StartRadius)
                return;
            IsRunning = true;
            Elapsed = 0;
        }
        Elapsed += delta;
        _off = Player.IsOnFloor() && !Player.IsOnChute ? _off + delta : 0;
        if (at.DistanceTo(End) < EndRadius)
        {
            IsRunning = false;
            if (Elapsed <= Seconds)
                Finish($"Down in {Elapsed:0.0} s. Slippery as a caplin!");
            else
                Say($"{Elapsed:0.0} s. Be down in {Seconds:0} s");
        }
        else if (_off > Grace)
        {
            IsRunning = false;
            Say("Off the slide. Try again from the top", 3);
        }
        else
        {
            Say($"{Elapsed:0.0} / {Seconds:0} s", 1);
        }
    }
}
