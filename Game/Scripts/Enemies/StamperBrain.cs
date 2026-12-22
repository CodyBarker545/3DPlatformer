using Godot;

/// <summary>The Stamper's beat: raise, slam, hang by his stamp, drop, get his breath back. Pure rules, no scene access.</summary>
public sealed class StamperBrain
{
    public enum Mood { Bored, Raise, Slam, Hang, Drop, Rest }

    public readonly record struct Settings(
        float SightRange, float RaiseTime, float SlamTime, float HangTime, float DropTime, float RestTime);

    private float _elapsed;
    private float _length;

    public Mood Current { get; private set; } = Mood.Bored;

    /// <summary>How far through the current mood he is, from 0 to 1.</summary>
    public float Progress => _length <= 0f ? 0f : Mathf.Min(1f, _elapsed / _length);

    /// <summary>Only while his stamp is out of the way. Before the slam it covers him.</summary>
    public bool CanBeHurt => Current is Mood.Hang or Mood.Drop or Mood.Rest;

    /// <summary>Advances one tick. Returns true on the tick the mood changes. Turning to Hang is the moment of impact.</summary>
    public bool Step(float distance, bool canSee, float delta, Settings settings)
    {
        _elapsed += delta;
        bool interested = canSee && distance <= settings.SightRange;
        if (Current == Mood.Bored)
            return interested && Begin(Mood.Raise, settings);
        if (_elapsed < _length)
            return false;
        // Once the stamp is up he always finishes the slam.
        return Current switch
        {
            Mood.Raise => Begin(Mood.Slam, settings),
            Mood.Slam => Begin(Mood.Hang, settings),
            Mood.Hang => Begin(Mood.Drop, settings),
            Mood.Drop => Begin(Mood.Rest, settings),
            _ => Begin(interested ? Mood.Raise : Mood.Bored, settings),
        };
    }

    /// <summary>True on the tick a ring growing from `before` to `after` passes someone low enough to be caught.</summary>
    public static bool WaveCatches(float before, float after, float distance, float feetAboveWave, float waveHeight) =>
        distance > before && distance <= after && feetAboveWave < waveHeight && feetAboveWave > -0.6f;

    private bool Begin(Mood mood, Settings settings)
    {
        Current = mood;
        _elapsed = 0f;
        _length = mood switch
        {
            Mood.Raise => settings.RaiseTime,
            Mood.Slam => settings.SlamTime,
            Mood.Hang => settings.HangTime,
            Mood.Drop => settings.DropTime,
            Mood.Rest => settings.RestTime,
            _ => 0f,
        };
        return true;
    }
}
