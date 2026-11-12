using System;
using System.Numerics;

/// <summary>Finite flat-capped cone math, independent of Godot/native physics.</summary>
public static class DreamPulseCone
{
    public static float Reach(float range, double age, float duration)
    {
        float progress = Math.Clamp((float)age / Math.Max(duration, .01f), 0, 1);
        return Math.Max(0, range) * Math.Max(.015f, 1 - (1 - progress) * (1 - progress));
    }

    public static Vector3 ClosestPoint(Vector3 point, Vector3 apex, Vector3 direction, float reach, float halfAngleDegrees)
    {
        if (reach <= 0 || direction.LengthSquared() < 1e-10f) return apex;
        Vector3 axis = Vector3.Normalize(direction);
        Vector3 offset = point - apex;
        float axial = Vector3.Dot(offset, axis);
        Vector3 radial = offset - axis * axial;
        float radius = radial.Length();
        float slope = MathF.Tan(Math.Clamp(halfAngleDegrees, .1f, 80f) * MathF.PI / 180);
        if (axial >= 0 && axial <= reach && radius <= axial * slope) return point;
        var p = new Vector2(axial, radius);
        var rim = new Vector2(reach, reach * slope);
        Vector2 side = ClosestSegment(p, Vector2.Zero, rim);
        Vector2 cap = ClosestSegment(p, new Vector2(reach, 0), rim);
        Vector2 closest = Vector2.DistanceSquared(p, side) < Vector2.DistanceSquared(p, cap) ? side : cap;
        Vector3 radialDirection = radius > 1e-7f ? radial / radius : Vector3.Zero;
        return apex + axis * closest.X + radialDirection * closest.Y;
    }

    public static bool IntersectsSphere(Vector3 center, float radius, Vector3 apex, Vector3 axis, float reach, float angle)
    {
        if (reach <= 0 || axis.LengthSquared() < 1e-10f) return false;
        // Reject volumes centred behind the weapon even when they graze its apex.
        if (Vector3.Dot(center - apex, axis) < 0) return false;
        var nearest = ClosestPoint(center, apex, axis, reach, angle);
        return Vector3.DistanceSquared(center, nearest) <= Math.Max(0, radius) * Math.Max(0, radius) + 1e-6f;
    }

    private static Vector2 ClosestSegment(Vector2 point, Vector2 a, Vector2 b)
    {
        Vector2 ab = b - a;
        float t = Math.Clamp(Vector2.Dot(point - a, ab) / Math.Max(ab.LengthSquared(), 1e-10f), 0, 1);
        return a + ab * t;
    }
}
