/// <summary>Decides when a resting frog plays his flourish. Independent of scene nodes and clips.</summary>
public sealed class IdleFlourish
{
    private float _rested;
    private float _remaining;

    public bool IsPlaying => _remaining > 0f;

    /// <summary>Advance one tick. Any activity cancels at once. A delay of zero turns the flourish off.</summary>
    public bool Advance(bool resting, float delta, float delay, float duration)
    {
        if (!resting || delay <= 0f)
        {
            _rested = _remaining = 0f;
            return false;
        }

        if (IsPlaying)
        {
            _remaining -= delta;
            return IsPlaying;
        }

        _rested += delta;
        if (_rested >= delay)
        {
            _rested = 0f;
            _remaining = duration;
        }
        return IsPlaying;
    }
}
