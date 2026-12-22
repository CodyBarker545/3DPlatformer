using Godot;

/// <summary>What the Clocker is up to. Pure rules, no scene access.</summary>
public sealed class ClockerBrain
{
    public enum Mood { Mope, Startled, Rush, Recover }

    public readonly record struct Settings(
        float SightRange, float LoseRange, float StartleTime, float RecoverTime, float ForgetTime);

    private float _timer;
    private float _hiddenTime;

    public Mood Current { get; private set; } = Mood.Mope;

    /// <summary>Advances one tick. Returns true on the tick the mood changes.</summary>
    public bool Step(float distance, bool canSee, float delta, Settings settings)
    {
        Mood before = Current;
        _timer = Mathf.Max(0f, _timer - delta);
        _hiddenTime = canSee ? 0f : _hiddenTime + delta;
        switch (Current)
        {
            case Mood.Mope when canSee && distance <= settings.SightRange:
                Current = Mood.Startled;
                _timer = settings.StartleTime;
                break;
            case Mood.Startled when _timer <= 0f:
                Current = Mood.Rush;
                break;
            case Mood.Rush when distance > settings.LoseRange || _hiddenTime > settings.ForgetTime:
                Current = Mood.Mope;
                break;
            case Mood.Recover when _timer <= 0f:
                Current = distance <= settings.LoseRange ? Mood.Rush : Mood.Mope;
                break;
        }
        return Current != before;
    }

    /// <summary>Call when he has bumped the frog. He stops to collect himself, which is a chance to hit him.</summary>
    public void Bumped(Settings settings)
    {
        Current = Mood.Recover;
        _timer = settings.RecoverTime;
    }

    /// <summary>Falling on him from above counts as a stomp. Anything else is a bump.</summary>
    public static bool IsStomp(float feetLastTick, float enemyFeet, float enemyHeight, float verticalSpeed) =>
        verticalSpeed < -0.1f && feetLastTick >= enemyFeet + enemyHeight * 0.5f;
}
