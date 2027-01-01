using Godot;

/// <summary>A fish worth having: the aim helps him with these, and not with the sculpins.</summary>
public partial class Caplin : RollingFish, ITongueTarget
{
    public Vector3 TonguePerch => GlobalPosition;

    /// <summary>Never holds: the fish comes to him, he does not go to the fish.</summary>
    public bool TakeTongueHit(Vector3 direction) => false;
}
