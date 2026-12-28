/// <summary>One of a set to find (LostSet). Taken by touch or tongue like a fly, but not counted as one.</summary>
public partial class LostThing : ExplorationMarker
{
    public override void _Ready()
    {
        base._Ready();
        RemoveFromGroup("playground_rewards");
    }
}
