using Godot;

/// <summary>A hole that only his tongue reaches: it pulls him right in, to the child marker "In". Put a door's area there.</summary>
public partial class StarHole : StaticBody3D, ITongueTarget
{
    public bool TakeTongueHit(Vector3 direction) => true;
    public Vector3 TonguePerch => GetNode<Node3D>("In").GlobalPosition;
}
