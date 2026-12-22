using Godot;

/// <summary>Decides how strongly the shot and pull poses show. Independent of scene nodes and clips.</summary>
public sealed class TonguePose
{
    /// <param name="ShotAttack">Seconds for the shot reaction to take over the upper body.</param>
    /// <param name="ShotDuration">Seconds from the shot until the reaction is gone.</param>
    /// <param name="ShotRelease">Seconds of ShotDuration spent fading out.</param>
    /// <param name="PullAttack">Seconds for the pull pose to take over once the tongue sticks.</param>
    /// <param name="PullRelease">Seconds to fade out when a pull is cut short.</param>
    /// <param name="PullSettleDistance">Metres before arrival over which the next pose takes over.</param>
    public readonly record struct Settings(float ShotAttack, float ShotDuration, float ShotRelease,
        float PullAttack, float PullRelease, float PullSettleDistance);

    private float _pullEnvelope;

    public float ShotTime { get; private set; } = float.PositiveInfinity;
    public float ShotWeight { get; private set; }
    public float PullTime { get; private set; }
    public float PullWeight { get; private set; }

    /// <summary>Advance one tick. Pulling means attached and off the ground.</summary>
    public void Advance(bool fired, bool pulling, float remainingDistance, float delta, Settings settings)
    {
        ShotTime = fired ? delta : ShotTime + delta;
        bool showShot = !pulling && ShotTime < settings.ShotDuration - settings.ShotRelease;
        ShotWeight = Step(ShotWeight, showShot, delta, settings.ShotAttack, settings.ShotRelease);

        // A release fades from the weight on screen, so an almost settled pose cannot pop back.
        if (!pulling)
            _pullEnvelope = Mathf.Min(_pullEnvelope, PullWeight);
        PullTime = _pullEnvelope > 0f ? PullTime + delta : 0f;
        _pullEnvelope = Step(_pullEnvelope, pulling, delta, settings.PullAttack, settings.PullRelease);
        // Hand over to the wall, ledge or landing pose by the time the body arrives.
        float approach = pulling && settings.PullSettleDistance > 0f
            ? Mathf.SmoothStep(0f, 1f, Mathf.Clamp(remainingDistance / settings.PullSettleDistance, 0f, 1f))
            : 1f;
        PullWeight = _pullEnvelope * approach;
    }

    public void Reset()
    {
        ShotTime = float.PositiveInfinity;
        ShotWeight = PullTime = PullWeight = _pullEnvelope = 0f;
    }

    /// <summary>Radians to tip an upright body toward a target at this pitch (up is positive).</summary>
    public static float Lean(float targetPitch, float amount, float maximum) =>
        Mathf.Clamp((Mathf.Pi * 0.5f - targetPitch) * amount, 0f, maximum);

    /// <summary>Radians the body must turn so the head is left with no more than its own limit. Zero when aiming almost straight up or down.</summary>
    /// <param name="aim">Unit direction to the target, seen by a frog facing +Z.</param>
    public static float BodyYaw(Vector3 aim, float headLimit)
    {
        float yaw = Mathf.Atan2(aim.X, aim.Z);
        float excess = yaw - Mathf.Clamp(yaw, -headLimit, headLimit);
        // Straight up, sideways means nothing. Tipping the head back is enough.
        return excess * Mathf.SmoothStep(0.02f, 0.17f, new Vector2(aim.X, aim.Z).Length());
    }

    /// <summary>The same heading, but no further below level than the limit.</summary>
    public static Vector3 LimitDown(Vector3 aim, float limit)
    {
        if (aim.Y >= -Mathf.Sin(limit))
            return aim;
        // Straight down has no heading of its own, so lean on straight ahead.
        Vector3 level = new Vector3(aim.X, 0f, aim.Z + 0.05f).Normalized();
        return level * Mathf.Cos(limit) + Vector3.Down * Mathf.Sin(limit);
    }

    /// <summary>Shortest rotation from +Z to a unit direction.</summary>
    public static Quaternion ShortestTurn(Vector3 aim)
    {
        Vector3 axis = Vector3.Back.Cross(aim);
        return axis.LengthSquared() < 1e-8f
            ? (aim.Z > 0f ? Quaternion.Identity : new Quaternion(Vector3.Up, Mathf.Pi))
            : new Quaternion(axis.Normalized(), Mathf.Acos(Mathf.Clamp(aim.Z, -1f, 1f)));
    }

    private static float Step(float weight, bool show, float delta, float attack, float release) =>
        Mathf.MoveToward(weight, show ? 1f : 0f, delta / Mathf.Max(show ? attack : release, 0.001f));
}
