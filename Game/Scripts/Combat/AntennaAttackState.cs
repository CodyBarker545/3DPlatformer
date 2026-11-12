using System;
using System.Numerics;

/// <summary>Press edges, one emission, and cooldown only; independent of Godot and movement.</summary>
public sealed class AntennaAttackState
{
    public bool StartedThisStep { get; private set; }
    public bool EmitThisStep { get; private set; }
    public bool IsActive { get; private set; }
    public double Age { get; private set; }
    public double CooldownRemaining { get; private set; }
    public float LeanWeight { get; private set; }
    private bool _held;
    private bool _emitted;

    public void Step(bool held, bool pressEdge, double delta, double cooldown, double windup, double recovery)
    {
        delta = Math.Max(0, delta);
        windup = Math.Max(0, windup);
        recovery = Math.Max(.01, recovery);
        bool pressed = pressEdge || (held && !_held);
        _held = held; // Always consume busy presses; no queue.
        StartedThisStep = EmitThisStep = false;
        CooldownRemaining = Math.Max(0, CooldownRemaining - delta);
        if (pressed && !IsActive && CooldownRemaining <= 1e-7)
        {
            IsActive = StartedThisStep = true;
            Age = 0;
            _emitted = false;
            CooldownRemaining = Math.Max(cooldown, windup + recovery);
        }
        if (!IsActive) { LeanWeight = 0; return; }
        if (!StartedThisStep) Age += delta;
        if (!_emitted && Age + 1e-7 >= windup)
        {
            _emitted = EmitThisStep = true;
        }
        float progress = Age < windup ? (float)(Age / Math.Max(.001, windup))
            : 1 - (float)((Age - windup) / recovery);
        progress = Math.Clamp(progress, 0, 1);
        LeanWeight = progress * progress * (3 - 2 * progress);
        if (Age >= windup + recovery) { IsActive = false; LeanWeight = 0; }
    }

    // Character model +Z is forward. Camera orientation is intentionally absent.
    public static Vector3 FacingForward(Vector3 modelForward)
    {
        modelForward.Y = 0;
        return modelForward.LengthSquared() > 1e-8f ? Vector3.Normalize(modelForward) : Vector3.UnitZ;
    }

    public static float HalfAngle(float range, float fullWidth) =>
        MathF.Atan(Math.Max(.01f, fullWidth) * .5f / Math.Max(.1f, range)) * 180 / MathF.PI;
}
