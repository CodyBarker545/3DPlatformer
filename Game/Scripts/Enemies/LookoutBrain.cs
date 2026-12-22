/// <summary>What the Lookout has noticed. Pure rules, no scene access.</summary>
public sealed class LookoutBrain
{
    public enum Mood { Doze, Startled, Watch }

    public readonly record struct Settings(float SightRange, float LoseRange, float StartleTime, float ForgetTime);

    private float _startleRemaining;
    private float _hiddenTime;

    public Mood Current { get; private set; } = Mood.Doze;

    /// <summary>Advances one tick. Returns true on the tick the mood changes.</summary>
    public bool Step(float distance, bool canSee, float delta, Settings settings)
    {
        Mood before = Current;
        _hiddenTime = canSee ? 0f : _hiddenTime + delta;
        switch (Current)
        {
            case Mood.Doze when canSee && distance <= settings.SightRange:
                Startle(settings);
                break;
            case Mood.Startled:
                _startleRemaining -= delta;
                if (_startleRemaining <= 0f)
                    Current = Mood.Watch;
                break;
            case Mood.Watch when distance > settings.LoseRange || _hiddenTime > settings.ForgetTime:
                Current = Mood.Doze;
                break;
        }
        return Current != before;
    }

    /// <summary>Starts the fright, or starts it again.</summary>
    public void Startle(Settings settings)
    {
        Current = Mood.Startled;
        _startleRemaining = settings.StartleTime;
    }
}
