using System;
using Godot;

/// <summary>One loose bit of his clothes on a spring. Shared by the hat and the sweater.</summary>
public struct ClothSpring
{
    public float At, Speed;

    public void Step(float to, float pull, float drag, float push, float h)
    {
        Speed += ((to - At) * pull - Speed * drag + push) * h;
        At += Speed * h;
    }

    // What lies on him sticks to him, so small movements die out completely.
    public void Rub(float amount, float to, float creep = 0f)
    {
        if (Mathf.Abs(At - to) <= amount && Mathf.Abs(Speed) < amount * 40f)
            (At, Speed) = (to, 0f);
        else
            Speed = Mathf.MoveToward(Speed, 0f, amount * 12f);
        if (Mathf.Abs(At - to) < amount * 8f)
            At = Mathf.MoveToward(At, to, amount * 0.3f);
        else if (creep > 0f)
            At = Mathf.MoveToward(At, to, creep);
    }

    /// <summary>Soft limits: it gives less and less near the end of its reach, and never passes it.</summary>
    public static float Give(float value, float below, float above)
    {
        float most = value < 0f ? below : above;
        return value == 0f ? 0f : most * MathF.Tanh(value / most);
    }

    /// <summary>A turn as an axis times its angle, the short way round.</summary>
    public static Vector3 TurnOf(Quaternion turn)
    {
        turn = turn.Normalized();
        if (turn.W < 0f)
            turn = -turn;
        Vector3 axis = new(turn.X, turn.Y, turn.Z);
        float half = axis.Length();
        return half < 0.00001f ? Vector3.Zero : axis / half * (2f * Mathf.Atan2(half, turn.W));
    }
}
