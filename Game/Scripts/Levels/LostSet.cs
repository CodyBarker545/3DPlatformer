using Godot;

/// <summary>Things lost all over the level, one LostThing child each. Finding them all wakes the squeezebox.</summary>
public partial class LostSet : Challenge
{
    [Export] public string What { get; set; } = "Lost mitts";

    public int Found { get; private set; }
    public int Total { get; private set; }

    public override void _Ready()
    {
        base._Ready();
        foreach (Node child in GetChildren())
        {
            if (child is not LostThing thing)
                continue;
            Total++;
            thing.Collected += () =>
            {
                Found++;
                if (Found == Total)
                    Finish($"{What}: all {Total}! Something woke up in the square");
                else
                    Say($"{What}: {Found} / {Total}");
            };
        }
    }
}
