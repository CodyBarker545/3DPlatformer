using Godot;

/// <summary>The Stapler's beat: crouch, hop, snap, and after a few hops a rest. Pure rules, no scene access.</summary>
public sealed class StaplerBrain
{
    public enum Mood { Idle, Crouch, Hop, Snap, Rest }

    public readonly record struct Settings(float SightRange, float CrouchTime, float SnapTime, float RestTime, int HopsInRow);

    private float _elapsed;
    private float _length;
    private int _hops;

    public Mood Current { get; private set; } = Mood.Idle;

    /// <summary>How far through the current mood it is, from 0 to 1. A hop has no set length, so it stays 0.</summary>
    public float Progress => _length <= 0f ? 0f : Mathf.Min(1f, _elapsed / _length);

    /// <summary>Crouched or in the air its jaw is ready, and snaps at the tongue.</summary>
    public bool StopsTongue => Current is Mood.Crouch or Mood.Hop;

    /// <summary>Advances one tick. Returns true on the tick the mood changes. Turning to Hop is the take-off, to Snap or Rest the landing.</summary>
    public bool Step(float distance, bool canSee, bool onFloor, float delta, Settings settings)
    {
        _elapsed += delta;
        bool interested = canSee && distance <= settings.SightRange;
        switch (Current)
        {
            case Mood.Idle:
                return interested && Begin(Mood.Crouch, settings);
            case Mood.Hop:
                return onFloor && Begin(_hops >= settings.HopsInRow ? Mood.Rest : Mood.Snap, settings);
        }
        if (_elapsed < _length)
            return false;
        if (Current == Mood.Crouch)
        {
            _hops++;
            return Begin(Mood.Hop, settings);
        }
        return Begin(interested ? Mood.Crouch : Mood.Idle, settings);
    }

    /// <summary>Call when it has hit the frog. It rests next, at once if it is on the floor.</summary>
    public void HitFrog(Settings settings)
    {
        _hops = settings.HopsInRow;
        if (Current != Mood.Hop)
            Begin(Mood.Rest, settings);
    }

    /// <summary>Speed up for a hop of this height.</summary>
    public static float HopSpeed(float height, float gravity) => Mathf.Sqrt(2f * gravity * height);

    /// <summary>
    /// How it must travel across the floor to come down on the frog. `lead` is how much of his running it allows for:
    /// 0 is where he is now, 1 is where he will be if he keeps straight on.
    /// </summary>
    public static Vector3 HopTravel(Vector3 toFrog, Vector3 frogVelocity, float airTime, float lead, float reach)
    {
        var travel = new Vector3(toFrog.X, 0f, toFrog.Z) + new Vector3(frogVelocity.X, 0f, frogVelocity.Z) * airTime * lead;
        return travel.LimitLength(reach);
    }

    private bool Begin(Mood mood, Settings settings)
    {
        if (mood is Mood.Rest or Mood.Idle)
            _hops = 0;
        Current = mood;
        _elapsed = 0f;
        _length = mood switch
        {
            Mood.Crouch => settings.CrouchTime,
            Mood.Snap => settings.SnapTime,
            Mood.Rest => settings.RestTime,
            _ => 0f,
        };
        return true;
    }
}
