using Godot;

/// <summary>The middle and size of one finished patch. VillageArt hides the greybox inside it. Same numbers as in Tools/art/village_ground.py.
/// A body without a shape: he stands on the greybox under it, and SeeThrough leaves alone whatever hangs under a body, so the ground never turns clear.</summary>
public partial class VillagePatch : StaticBody3D
{
    [Export] public float Size { get; set; } = 14f;
    [Export] public float Corner { get; set; } = 2.6f;
}
