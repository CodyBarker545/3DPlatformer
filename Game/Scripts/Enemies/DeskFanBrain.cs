using Godot;

/// <summary>The Desk Fan's round: wind up, blow while it sweeps, droop. Pure rules, no scene access.</summary>
public sealed class DeskFanBrain
{
    public enum Mood { Idle, WindUp, Blow, Droop }

    public readonly record struct Settings(float SightRange, float WindUpTime, float BlowTime, float DroopTime);

    // The wind swells and dies over this share of the blow.
    private const float Swell = 0.1f;

    private float _elapsed;
    private float _length;

    public Mood Current { get; private set; } = Mood.Idle;

    /// <summary>How far through the current mood it is, from 0 to 1.</summary>
    public float Progress => _length <= 0f ? 0f : Mathf.Min(1f, _elapsed / _length);

    /// <summary>How hard it blows right now, from 0 to 1.</summary>
    public float Strength => Current != Mood.Blow ? 0f : Mathf.Clamp(Mathf.Min(Progress, 1f - Progress) / Swell, 0f, 1f);

    /// <summary>Its spinning blades throw the tongue back, but only from the front.</summary>
    public bool CoversFront => Current is Mood.WindUp or Mood.Blow;

    /// <summary>Advances one tick. Returns true on the tick the mood changes.</summary>
    public bool Step(float distance, bool canSee, float delta, Settings settings)
    {
        _elapsed += delta;
        bool interested = canSee && distance <= settings.SightRange;
        if (Current == Mood.Idle)
            return interested && Begin(Mood.WindUp, settings.WindUpTime);
        if (_elapsed < _length)
            return false;
        return Current switch
        {
            Mood.WindUp => Begin(Mood.Blow, settings.BlowTime),
            Mood.Blow => Begin(Mood.Droop, settings.DroopTime),
            _ => interested ? Begin(Mood.WindUp, settings.WindUpTime) : Begin(Mood.Idle, 0f),
        };
    }

    /// <summary>Degrees off the middle as it turns from side to side. Starts in the middle, on the frog.</summary>
    public static float Sweep(float seconds, float period, float degrees) => Mathf.Sin(seconds / period * Mathf.Tau) * degrees;

    /// <summary>Whether a point this way off is in front of it, within so many degrees to either side. Height does not count.</summary>
    public static bool InFront(Vector3 offset, Vector3 facing, float halfAngle)
    {
        offset.Y = facing.Y = 0f;
        return offset.LengthSquared() > 0.0001f && Mathf.RadToDeg(offset.AngleTo(facing)) <= halfAngle;
    }

    /// <summary>Share of the full wind at this distance: all of it near by, none at the end of its reach.</summary>
    public static float Falloff(float distance, float reach) => Mathf.Clamp((1f - distance / reach) * 2f, 0f, 1f);

    private bool Begin(Mood mood, float length)
    {
        Current = mood;
        _elapsed = 0f;
        _length = length;
        return true;
    }
}
