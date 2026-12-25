using Godot;
using Godot.Collections;

/// <summary>Finds floor in a level that something can be put on: solid, level enough, above the fall height and with room over it.</summary>
public sealed class LevelFloor
{
    private const uint WorldLayer = 1;
    private const float FlatEnough = 0.75f;
    private const float UsualFallHeight = -6f;

    private readonly Node _level;
    private readonly PhysicsDirectSpaceState3D _space;
    private readonly Array<Rid> _without;
    private readonly System.Collections.Generic.List<ReturnPad> _pads = [];

    /// <summary>Below this he is sent back to the checkpoint.</summary>
    public float Lowest { get; }

    public LevelFloor(Node level, PlayerController player)
    {
        _level = level;
        _space = player.GetWorld3D().DirectSpaceState;
        _without = [player.GetRid()];
        Lowest = level switch { Playground ground => ground.FallHeight, BossArena arena => arena.FallHeight, _ => UsualFallHeight };
        foreach (Node area in level.FindChildren("*", "Area3D", true, false))
            if (area is ReturnPad pad)
                _pads.Add(pad);
    }

    /// <summary>The first floor under a point, or null. Still asks for floor that never moves.</summary>
    public Vector3? Under(Vector3 from, float depth, bool still = false)
    {
        using var query = PhysicsRayQueryParameters3D.Create(from, from + Vector3.Down * depth, WorldLayer, _without);
        var hit = _space.IntersectRay(query);
        if (hit.Count == 0 || hit["normal"].AsVector3().Y < FlatEnough)
            return null;
        Vector3 at = hit["position"].AsVector3();
        if (at.Y <= Lowest || CrossesPad(from, at))
            return null;
        return still && Moves(hit["collider"].AsGodotObject() as Node) ? null : at;
    }

    public bool IsClear(Vector3 from, Vector3 to)
    {
        using var query = PhysicsRayQueryParameters3D.Create(from, to, WorldLayer, _without);
        return _space.IntersectRay(query).Count == 0;
    }

    /// <summary>True when an upright body fits with its feet here. Mask 1 is the level, 2 the enemies.</summary>
    public bool HasRoom(Vector3 feet, float radius, float height, uint mask = WorldLayer)
    {
        // Lifted a little, so the floor itself never counts, not even on a slope.
        float lift = 0.05f + radius * (1f / FlatEnough - 1f);
        using var shape = new CapsuleShape3D { Radius = radius, Height = height };
        using var query = new PhysicsShapeQueryParameters3D
        {
            Shape = shape, CollisionMask = mask, Exclude = _without,
            Transform = new Transform3D(Basis.Identity, feet + Vector3.Up * (lift + height * 0.5f))
        };
        return _space.IntersectShape(query, 1).Count == 0;
    }

    private bool Moves(Node floor)
    {
        for (Node node = floor; node != null && node != _level; node = node.GetParent())
            if (node is AnimatableBody3D or RigidBody3D or CharacterBody3D)
                return true;
        return false;
    }

    // A net over a drop is one of these. Anything under it might as well be a pit.
    private bool CrossesPad(Vector3 from, Vector3 to)
    {
        foreach (ReturnPad pad in _pads)
            foreach (Node child in pad.GetChildren())
                if (child is CollisionShape3D { Shape: BoxShape3D box } shape)
                {
                    Transform3D inside = shape.GlobalTransform.AffineInverse();
                    if (new Aabb(box.Size * -0.5f, box.Size).IntersectsSegment(inside * from, inside * to))
                        return true;
                }
        return false;
    }
}
