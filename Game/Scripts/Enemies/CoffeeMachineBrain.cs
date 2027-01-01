using Godot;

/// <summary>The Coffee Machine's temper: it comes to the boil, runs at the frog, and bursts. Pure rules, no scene access.</summary>
public sealed class CoffeeMachineBrain
{
    public enum Mood { Idle, Boil, Chase, Burst }

    public readonly record struct Settings(float SightRange, float BoilTime, float FuseTime, float TouchRange);

    private float _elapsed;
    private float _length;

    public Mood Current { get; private set; } = Mood.Idle;

    /// <summary>How far through the current mood it is, from 0 to 1.</summary>
    public float Progress => _length <= 0f ? 0f : Mathf.Min(1f, _elapsed / _length);

    /// <summary>Once it runs it is too hot for his tongue and his feet.</summary>
    public bool IsHot => Current is Mood.Chase or Mood.Burst;

    /// <summary>Advances one tick. Returns true on the tick the mood changes. Turning to Burst is the bang, and nothing follows it.</summary>
    public bool Step(float distance, bool canSee, float delta, Settings settings)
    {
        _elapsed += delta;
        switch (Current)
        {
            case Mood.Idle:
                return canSee && distance <= settings.SightRange && Begin(Mood.Boil, settings.BoilTime);
            case Mood.Boil:
                // It never cools down again, even if he leaves.
                return _elapsed >= _length && Begin(Mood.Chase, settings.FuseTime);
            case Mood.Chase:
                return (_elapsed >= _length || (canSee && distance <= settings.TouchRange)) && Begin(Mood.Burst, 0f);
            default:
                return false;
        }
    }

    /// <summary>Another burst caught it. It goes off itself this many seconds later, whatever it was doing.</summary>
    public void Light(float seconds)
    {
        if (Current != Mood.Burst && (Current != Mood.Chase || _length - _elapsed > seconds))
            Begin(Mood.Chase, seconds);
    }

    private bool Begin(Mood mood, float length)
    {
        Current = mood;
        _elapsed = 0f;
        _length = length;
        return true;
    }
}
