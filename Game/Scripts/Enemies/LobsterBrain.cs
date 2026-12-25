using Godot;

/// <summary>
/// The lobster boss's fight: which move comes next, how long each part lasts, and what a hit changes. Pure rules, no scene access.
/// Three hits beat him. Only the claw he gets stuck opens him to one.
/// </summary>
public sealed class LobsterBrain
{
    public enum Mood { Waiting, Rest, Aim, Slam, Bounce, Stuck, PullOut, SweepWarn, Sweep, SnapWarn, Snap, PotsWarn, Pots, Hurt, Beaten }

    /// <param name="LateStuckTime">How long he is stuck from round 2 on.</param>
    /// <param name="DoubleSlams">From round 2, how often a slam bounces off and comes down again before it jams. 0 to 1.</param>
    /// <param name="Hurry">How much shorter warnings and rests get each round.</param>
    public readonly record struct Settings(
        float AimTime, float StuckTime, float LateStuckTime, float SweepWarnTime, float SweepTime, float SnapWarnTime, float PotsWarnTime,
        float RestTime, float Hurry, float DoubleSlams);

    public const int HitsToBeat = 3;
    /// <summary>No warning is ever shorter, whatever the settings say.</summary>
    public const float ShortestWarning = 0.6f;

    // Rushed moves start with no rest before them, so they overlap what the last one left: a ring still spreading or pots still falling.
    private readonly record struct Move(Mood Start, bool Rushed = false);

    // What he does in each round, over and over. After a hit he starts at the top, at once. Every round has slams, so there is always another chance.
    private static readonly Move[][] Rounds =
    [
        [new(Mood.Aim), new(Mood.SweepWarn)],
        [new(Mood.SnapWarn, true), new(Mood.PotsWarn), new(Mood.SweepWarn, true), new(Mood.Aim), new(Mood.SnapWarn), new(Mood.PotsWarn, true), new(Mood.Aim)],
        [new(Mood.SweepWarn, true), new(Mood.SnapWarn), new(Mood.PotsWarn, true), new(Mood.SweepWarn, true), new(Mood.Aim), new(Mood.PotsWarn), new(Mood.Aim, true)],
    ];

    private int _next;
    private float _elapsed;
    private float _length;
    private System.Random _dice = new(1);
    private bool _again; // The slam under way is only the first of two.

    public Mood Current { get; private set; } = Mood.Waiting;
    public int Hits { get; private set; }
    /// <summary>0 to 2. The last round is the one with a claw gone.</summary>
    public int Round => Mathf.Min(Hits, HitsToBeat - 1);
    public bool HasLostClaw => Hits >= HitsToBeat - 1;
    public bool CanBeHurt => Current == Mood.Stuck;
    /// <summary>Seconds until the claw lands. Only means something while he aims or slams.</summary>
    public float UntilSlam => Current == Mood.Aim ? _length - _elapsed + SlamTime : Current == Mood.Slam ? _length - _elapsed : 0f;
    public float Progress => _length <= 0f ? 0f : Mathf.Min(1f, _elapsed / _length);

    /// <summary>The frog walked in.</summary>
    public void Wake(Settings settings)
    {
        if (Current == Mood.Waiting)
            Begin(Mood.Rest, settings);
    }

    public void Reset(int seed = 1)
    {
        _dice = new System.Random(seed);
        _again = false;
        Current = Mood.Waiting;
        Hits = _next = 0;
        _elapsed = _length = 0f;
    }

    /// <summary>Advances one tick. Returns true on the tick the mood changes.</summary>
    public bool Step(float delta, Settings settings)
    {
        if (Current is Mood.Waiting or Mood.Beaten)
            return false;
        _elapsed += delta;
        if (_elapsed < _length)
            return false;
        Begin(Current switch
        {
            Mood.Aim => Mood.Slam,
            Mood.Slam => _again ? Mood.Bounce : Mood.Stuck,
            Mood.Bounce => Mood.Aim,
            Mood.Stuck => Mood.PullOut,
            Mood.SweepWarn => Mood.Sweep,
            Mood.SnapWarn => Mood.Snap,
            Mood.PotsWarn => Mood.Pots,
            Mood.Rest => Next.Start,
            _ => Next.Rushed ? Next.Start : Mood.Rest,
        }, settings);
        return true;
    }

    private Move Next => Rounds[Round][_next % Rounds[Round].Length];

    /// <summary>A hit on the stuck claw. Returns false if he was covered.</summary>
    public bool TakeHit(Settings settings)
    {
        if (!CanBeHurt)
            return false;
        Hits++;
        _next = 0;
        Begin(Hits >= HitsToBeat ? Mood.Beaten : Mood.Hurt, settings);
        return true;
    }

    /// <summary>True if a claw sweeping from one angle to another this tick passes a spot, given how wide the claw is there. Radians.</summary>
    public static bool SweepPasses(float before, float after, float spot, float halfWidth)
    {
        float middle = (before + after) * 0.5f;
        return Mathf.Abs(Mathf.AngleDifference(middle, spot)) <= Mathf.Abs(after - before) * 0.5f + halfWidth;
    }

    /// <summary>How far it is from a spot inside the arena to the arena's edge, looking along an angle. The arena is centered on zero.</summary>
    public static float ToEdge(Vector2 spot, float angle, float arenaRadius)
    {
        float along = spot.Dot(new Vector2(Mathf.Sin(angle), Mathf.Cos(angle)));
        return -along + Mathf.Sqrt(Mathf.Max(0f, along * along + arenaRadius * arenaRadius - spot.LengthSquared()));
    }

    /// <summary>Where the tail snap throws him: straight away from the frog, but never farther from the middle than his reach.</summary>
    public static Vector2 SnapTo(Vector2 stand, Vector2 frog, float reach)
    {
        Vector2 away = (stand - frog).Normalized();
        return (stand + (away == Vector2.Zero ? Vector2.Down : away) * reach * 2f).LimitLength(reach);
    }

    /// <summary>The way a hit knocks him. Near the edge it turns inward, or one mistake would cost him the hit and a swim.</summary>
    public static Vector2 SafeKnock(Vector2 frog, Vector2 way, float throwLength, float safeRadius)
    {
        if ((frog + way * throwLength).Length() <= safeRadius || frog == Vector2.Zero)
            return way;
        Vector2 outward = frog.Normalized();
        Vector2 along = way - outward * way.Dot(outward);
        return (along - outward * 0.8f).Normalized();
    }

    private void Begin(Mood mood, Settings settings)
    {
        // Warnings and rests get shorter each round. How long he is stuck does not.
        float pace = 1f - settings.Hurry * Round;
        bool second = Current == Mood.Bounce;
        if (!second && mood is Mood.Aim or Mood.SweepWarn or Mood.SnapWarn or Mood.PotsWarn)
            _next++;
        if (mood == Mood.Aim)
            _again = !second && Round > 0 && _dice.NextSingle() < settings.DoubleSlams;
        Current = mood;
        _elapsed = 0f;
        _length = mood switch
        {
            Mood.Rest => settings.RestTime * pace,
            Mood.Aim => Warning(settings.AimTime * pace * (second ? 0.8f : 1f)),
            Mood.Slam => SlamTime,
            Mood.Bounce => 0.3f,
            Mood.Stuck => Round > 0 ? settings.LateStuckTime : settings.StuckTime,
            Mood.PullOut => 0.5f,
            Mood.SweepWarn => Warning(settings.SweepWarnTime * pace),
            Mood.Sweep => settings.SweepTime,
            Mood.SnapWarn => Warning(settings.SnapWarnTime * pace),
            Mood.Snap => 0.35f,
            Mood.PotsWarn => Warning(settings.PotsWarnTime * pace),
            Mood.Pots => 0.4f, // The throw. The pots are still in the air after it.
            Mood.Hurt => 0.9f,
            _ => 0f,
        };
    }

    private static float Warning(float seconds) => Mathf.Max(ShortestWarning, seconds);

    private const float SlamTime = 0.16f;
}
