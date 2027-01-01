using Godot;

/// <summary>The Swivel's round: wind up, spin, get dizzy. Pure rules, no scene access.</summary>
public sealed class SwivelBrain
{
    public enum Mood { Idle, WindUp, Spin, Dizzy }

    public readonly record struct Settings(float SightRange, float WindUpTime, float SpinTime, float DizzyTime);

    // It runs out of steam over the last part of the spin.
    private const float FadeFrom = 0.8f;
    private const float FadedShare = 0.35f;

    private float _elapsed;
    private float _length;

    public Mood Current { get; private set; } = Mood.Idle;

    /// <summary>How far through the current mood it is, from 0 to 1.</summary>
    public float Progress => _length <= 0f ? 0f : Mathf.Min(1f, _elapsed / _length);

    /// <summary>Winding up or spinning, its whirling back throws off the tongue and his feet.</summary>
    public bool CanBeHurt => Current is Mood.Idle or Mood.Dizzy;

    /// <summary>Share of its top speed right now.</summary>
    public float Pace => Current != Mood.Spin ? 0f
        : Mathf.Lerp(1f, FadedShare, Mathf.Clamp((Progress - FadeFrom) / (1f - FadeFrom), 0f, 1f));

    /// <summary>Advances one tick. Returns true on the tick the mood changes.</summary>
    public bool Step(float distance, bool canSee, float delta, Settings settings)
    {
        _elapsed += delta;
        bool interested = canSee && distance <= settings.SightRange;
        if (Current == Mood.Idle)
            return interested && Begin(Mood.WindUp, settings);
        if (_elapsed < _length)
            return false;
        // Once wound up it always spins, and always pays for it.
        return Current switch
        {
            Mood.WindUp => Begin(Mood.Spin, settings),
            Mood.Spin => Begin(Mood.Dizzy, settings),
            _ => Begin(interested ? Mood.WindUp : Mood.Idle, settings),
        };
    }

    /// <summary>Call when it has hit the frog. That ends the spin, so he gets his chance to hit back.</summary>
    public void HitFrog(Settings settings) => Begin(Mood.Dizzy, settings);

    /// <summary>Which way it rolls after a wall. Unchanged if it was already rolling away from it.</summary>
    public static Vector3 Rebound(Vector3 heading, Vector3 wallNormal)
    {
        var normal = new Vector3(wallNormal.X, 0f, wallNormal.Z);
        if (normal.LengthSquared() < 0.0001f)
            return heading;
        normal = normal.Normalized();
        return heading.Dot(normal) >= 0f ? heading : heading.Bounce(normal).Normalized();
    }

    private bool Begin(Mood mood, Settings settings)
    {
        Current = mood;
        _elapsed = 0f;
        _length = mood switch
        {
            Mood.WindUp => settings.WindUpTime,
            Mood.Spin => settings.SpinTime,
            Mood.Dizzy => settings.DizzyTime,
            _ => 0f,
        };
        return true;
    }
}
