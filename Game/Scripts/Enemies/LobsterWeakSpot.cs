using Godot;

/// <summary>The pink joint that shows while the lobster's claw is stuck. The tongue catches it and zips the frog on.</summary>
public partial class LobsterWeakSpot : StaticBody3D, ITongueTarget
{
    public LobsterBoss Boss { get; set; }
    public Vector3 TonguePerch => GlobalPosition + Vector3.Up * 0.5f;
    public bool TakeTongueHit(Vector3 direction) => Boss.CatchTongue();
}
