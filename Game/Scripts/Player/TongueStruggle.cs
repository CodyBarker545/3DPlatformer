using Godot;

/// <summary>
/// What he does about hanging by his own tongue: kicks, grabs it, slips, looks down, hangs worn out, starts again.
/// The order is picked by counting swings, so it varies but the same play always looks the same.
/// Looks only, and independent of scene nodes. The clips and hands are in TongueBodyPose.
/// </summary>
public sealed class SwingStruggle
{
    /// <summary>Kick: everything at once. Grab: hands on the tongue to take the weight, one or both. Look: he sees how high he is. Limp: worn out.</summary>
    public enum Beat { Kick, Grab, GrabLeft, GrabRight, Look, Limp }

    private const float HandOn = 0.12f, HandOff = 0.09f, LetGo = 0.15f, Ease = 0.12f;
    private const float FirstKick = 0.22f; // Most swings are over within a second, so he gets to the tongue early.

    private uint _dice;
    private int _swings, _rests; // Rests are the beats between two kicks.
    private Beat _lastRest;
    private bool _swinging;
    private float _left, _beatTime, _sinceLimp, _twistClock, _rollClock;

    public Beat Current { get; private set; }
    /// <summary>How much of the wild kicking shows, 0 to 1. The legs keep some of it while he holds on.</summary>
    public float Legs { get; private set; }
    public float Arms { get; private set; }
    public float Look { get; private set; }
    public float Limp { get; private set; }
    /// <summary>How firmly each hand holds the tongue.</summary>
    public float LeftHand { get; private set; }
    public float RightHand { get; private set; }
    /// <summary>Metres the hands have slipped along the tongue.</summary>
    public float Slip { get; private set; }
    /// <summary>True on the tick his grip goes.</summary>
    public bool Slipped { get; private set; }
    /// <summary>Cycles of the wild loops. The arms run at different rates, so they never fall into step.</summary>
    public float LegClock { get; private set; }
    public float LeftArmClock { get; private set; }
    public float RightArmClock { get; private set; }
    /// <summary>Radians he twists about the tongue and tips sideways.</summary>
    public float Twist { get; private set; }
    public float Roll { get; private set; }

    public void Reset()
    {
        _swings = 0;
        _swinging = false;
        Clear();
    }

    private void Clear()
    {
        Current = Beat.Kick;
        Legs = Arms = Look = Limp = LeftHand = RightHand = Slip = Twist = Roll = 0f;
        LegClock = LeftArmClock = RightArmClock = _twistClock = _rollClock = _beatTime = _sinceLimp = 0f;
        Slipped = false;
        _rests = 0;
        _lastRest = Beat.Kick;
    }

    /// <param name="angle">Degrees past straight down.</param>
    /// <param name="frenzy">1 is as designed, 0 leaves him calm, 1.5 is wilder.</param>
    public void Advance(bool swinging, float angle, float speed, float delta, float frenzy)
    {
        Slipped = false;
        if (swinging && !_swinging)
        {
            Clear();
            _swings++;
            _dice = (uint)_swings * 2654435761u + 97u;
            _left = FirstKick + 0.12f * Roll01();
            LegClock = Roll01();
            RightArmClock = 0.5f;
            _twistClock = Roll01();
            Legs = Arms = Mathf.Min(1f, frenzy);
        }
        _swinging = swinging;
        if (!swinging)
        {
            LeftHand = Mathf.MoveToward(LeftHand, 0f, delta / LetGo);
            RightHand = Mathf.MoveToward(RightHand, 0f, delta / LetGo);
            return;
        }

        _beatTime += delta;
        _sinceLimp += delta;
        if ((_left -= delta) <= 0f)
            NextBeat();

        float fast = Mathf.Clamp(Mathf.Abs(speed) / 14f, 0f, 1f);
        // Where the swing turns back he scrambles, whatever else he was doing.
        float turning = Mathf.SmoothStep(25f, 45f, Mathf.Abs(angle)) * (1f - Mathf.SmoothStep(2f, 6f, Mathf.Abs(speed)));
        bool left = Current is Beat.Grab or Beat.GrabLeft, right = Current is Beat.Grab or Beat.GrabRight;
        float legs = Current switch { Beat.Kick => 1f, Beat.Look => 0f, Beat.Limp => 0.1f, _ => 0.75f };
        if (Current is not (Beat.Limp or Beat.Look))
            legs = Mathf.Max(legs, turning);
        float full = Mathf.Min(1f, frenzy);
        float step = delta / Ease;
        Legs = Mathf.MoveToward(Legs, legs * full, step);
        Arms = Mathf.MoveToward(Arms, (Current is Beat.Limp or Beat.Look ? 0f : 1f) * full, step);
        Look = Mathf.MoveToward(Look, Current == Beat.Look ? full : 0f, step);
        Limp = Mathf.MoveToward(Limp, Current == Beat.Limp ? full : 0f, step * (Current == Beat.Limp ? 0.5f : 1f));
        // The second hand comes after the first.
        LeftHand = Mathf.Min(full, Hand(LeftHand, left, delta));
        RightHand = Mathf.Min(full, Hand(RightHand, right && (Current != Beat.Grab || _beatTime > 0.08f), delta));
        Slip = left || right ? 0.07f * Mathf.SmoothStep(0.35f, 1f, _beatTime / Mathf.Max(_beatTime + _left, 0.01f)) : Slip;

        float pace = Mathf.Lerp(1f, frenzy, 0.6f) * (1f + 0.25f * fast + 0.2f * turning);
        LegClock = (LegClock + delta * 2.3f * pace) % 1f;
        LeftArmClock = (LeftArmClock + delta * 2.55f * pace) % 1f;
        RightArmClock = (RightArmClock + delta * 2.1f * pace) % 1f;
        _twistClock += delta * (Current == Beat.Limp ? 0.35f : 1.05f + 0.5f * turning);
        _rollClock += delta * 1.37f;
        float wild = Mathf.Lerp(0.6f, 1f, Mathf.Max(fast, turning)) * (Current == Beat.Look ? 0.4f : 1f);
        float twist = Mathf.DegToRad(24f) * Mathf.Sin(Mathf.Tau * _twistClock) + Mathf.DegToRad(11f) * Mathf.Sin(Mathf.Tau * 1.73f * _twistClock);
        float roll = Mathf.DegToRad(9f) * Mathf.Sin(Mathf.Tau * _rollClock) * (1f - Limp);
        float follow = 1f - Mathf.Exp(-12f * delta);
        Twist = Mathf.Lerp(Twist, twist * wild * frenzy, follow);
        Roll = Mathf.Lerp(Roll, roll * wild * frenzy, follow);
    }

    private static float Hand(float hold, bool on, float delta) => Mathf.MoveToward(hold, on ? 1f : 0f, delta / (on ? HandOn : HandOff));

    private void NextBeat()
    {
        Beat last = Current;
        bool held = last is Beat.Grab or Beat.GrabLeft or Beat.GrabRight;
        if (held)
            Slipped = true;
        if (last != Beat.Kick)
            Current = Beat.Kick; // A slip, a gulp or a rest all end in a fresh panic.
        else if (_rests == 0)
            Current = Beat.Grab;
        else
        {
            float roll = Roll01();
            // He only tires after a while, and not twice in a row.
            Current = _sinceLimp > 5f && roll < 0.55f ? Beat.Limp
                : roll < 0.35f ? Beat.Grab : roll < 0.55f ? Beat.GrabLeft : roll < 0.75f ? Beat.GrabRight : Beat.Look;
            if (Current == _lastRest)
                Current = Current == Beat.Grab ? Beat.Look : Beat.Grab;
        }
        if (Current != Beat.Kick)
        {
            _lastRest = Current;
            _rests++;
        }
        if (Current == Beat.Limp)
            _sinceLimp = 0f;
        float spread = Roll01();
        _left = Current switch
        {
            Beat.Kick => 0.35f + 0.5f * spread,
            Beat.Look => 0.7f + 0.3f * spread,
            Beat.Limp => 1.1f + 0.6f * spread,
            _ => 0.65f + 0.5f * spread
        };
        _beatTime = 0f;
    }

    private float Roll01()
    {
        _dice = _dice * 1664525u + 1013904223u;
        return (_dice >> 8) / 16777216f;
    }
}

/// <summary>
/// Being hauled along by the face: a yank, then he brakes with everything he has. Three ways of losing, taken in turn,
/// and a long pull runs through more than one. Looks only.
/// </summary>
public sealed class PullStruggle
{
    /// <summary>Brake: heels out, arms windmilling. Bolt: legs run the other way, arms reach back. Tug: both hands on his tongue, heels in.</summary>
    public enum Way { Brake, Bolt, Tug }

    private const float SnapTime = 0.02f, ChangeAfter = 0.42f, ChangeFade = 0.13f;
    private const float SquashPull = 700f, SquashDrag = 22f;
    private const int Substeps = 4;
    private const float MaximumStoop = 0.75f;

    private int _pulls;
    private bool _pulling;
    private float _sincePull = 1f, _squashSpeed;

    public Way From { get; private set; }
    public Way To { get; private set; }
    /// <summary>How far it has changed from one way to the next.</summary>
    public float Change { get; private set; }
    public float Time { get; private set; }
    /// <summary>The yank of the first moment.</summary>
    public float Snap { get; private set; }
    public float LegClock { get; private set; }
    public float LeftArmClock { get; private set; }
    public float RightArmClock { get; private set; }
    public float Twist { get; private set; }
    public float Roll { get; private set; }
    /// <summary>How flat he is against the wall he was pulled into. Springs past zero once.</summary>
    public float Squash { get; private set; }

    /// <summary>Weight of one way right now.</summary>
    public float Share(Way way) => (From == way ? 1f - Change : 0f) + (To == way ? Change : 0f);

    public void Reset()
    {
        _pulls = 0;
        _pulling = false;
        _sincePull = 1f;
        Squash = _squashSpeed = Snap = Time = Change = Twist = Roll = 0f;
        From = To = Way.Brake;
    }

    /// <param name="onWall">He is against a wall and nothing else holds him.</param>
    public void Advance(bool pulling, bool onWall, float delta, float frenzy, float splat)
    {
        if (pulling && !_pulling)
        {
            From = To = (Way)(_pulls++ % 3);
            Time = Change = Twist = Roll = 0f;
            Snap = 1f;
            LegClock = 0.13f * _pulls % 1f;
            LeftArmClock = 0.29f * _pulls % 1f;
            RightArmClock = LeftArmClock + 0.4f;
        }
        if (!pulling && _pulling)
            _sincePull = 0f;
        _pulling = pulling;
        _sincePull += delta;
        if (onWall && _sincePull < 0.1f && !pulling)
        {
            _squashSpeed = 26f * splat;
            _sincePull = 1f;
        }
        AdvanceSquash(delta);

        Time += delta;
        Snap = Mathf.MoveToward(Snap, Time < SnapTime ? 1f : 0f, delta / 0.04f);
        if (Change >= 1f)
        {
            From = To;
            Change = 0f;
        }
        if (To == From && pulling && Time > ChangeAfter)
        {
            To = (Way)(((int)From + 1) % 3);
            Time = SnapTime;
        }
        if (To != From)
            Change = Mathf.Min(1f, Change + delta / ChangeFade);

        float pace = Mathf.Lerp(1f, frenzy, 0.6f);
        LegClock = (LegClock + delta * 4.6f * pace) % 1f;
        LeftArmClock = (LeftArmClock + delta * 4.4f * pace) % 1f;
        RightArmClock = (RightArmClock + delta * 3.9f * pace) % 1f;
        Twist = Mathf.DegToRad(17f) * frenzy * Mathf.Sin(Mathf.Tau * LegClock) * (_pulls % 2 == 0 ? 1f : -1f);
        Roll = Mathf.DegToRad(11f) * frenzy * Mathf.Sin(Mathf.Tau * (LegClock + 0.25f));
    }

    private void AdvanceSquash(float delta)
    {
        if (Squash == 0f && _squashSpeed == 0f)
            return;
        float step = delta / Substeps;
        for (int i = 0; i < Substeps; i++)
        {
            _squashSpeed -= (Squash * SquashPull + _squashSpeed * SquashDrag) * step;
            Squash += _squashSpeed * step;
        }
        if (Mathf.Abs(Squash) < 0.01f && Mathf.Abs(_squashSpeed) < 0.3f)
            Squash = _squashSpeed = 0f;
    }

    /// <summary>Radians to tip him along his facing. Negative leans back, away from where he is going.</summary>
    /// <param name="pitch">Radians the target is above level.</param>
    public static float Lean(float pitch, float amount)
    {
        // Straight up he hangs from it. Hauled downward he comes upright, or the tongue would run through his lap.
        float level = Mathf.Cos(Mathf.Clamp(pitch, -Mathf.Pi * 0.5f, Mathf.Pi * 0.5f));
        return -amount * Mathf.Lerp(0.25f, 1f, level) + Mathf.Clamp(-pitch, 0f, MaximumStoop);
    }
}
