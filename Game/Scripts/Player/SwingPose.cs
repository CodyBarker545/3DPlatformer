using Godot;

/// <summary>
/// How he looks on a hook and as he leaps off it: where his legs are, how far he is stretched, and what shows.
/// Looks only, and independent of scene nodes. The clips are in Docs/FrogHero.md.
/// </summary>
public sealed class SwingPose
{
    /// <param name="Blend">Seconds for the hanging pose to take over.</param>
    /// <param name="Release">Seconds to fade out when something other than a leap ends the swing or the leap.</param>
    /// <param name="FullAngle">Degrees from straight down where his legs are fully behind or ahead.</param>
    /// <param name="Trail">How far his legs lag at 10 m/s. One is fully behind.</param>
    /// <param name="CatchTime">Seconds the jolt shows as the tongue goes tight.</param>
    /// <param name="CatchStretch">How much longer he gets in the jolt, at most.</param>
    /// <param name="LeapHold">Seconds of leap that always show, however slowly he left.</param>
    /// <param name="LeapTuckSpeed">He starts to tuck once he rises slower than this.</param>
    public readonly record struct Settings(float Blend, float Release, float FullAngle, float Trail,
        float CatchTime, float CatchStretch, float LeapHold, float LeapTuckSpeed);

    /// <summary>Marks in the leap clip: he hangs in the star at the first, and is tucked at the second.</summary>
    public const float StarEnds = 8f / 24f, TuckEnds = 11.5f / 24f, LeapFade = 0.15f;

    private const float LegPull = 130f, LegDrag = 9f; // A weight on a string that swings past a little.
    private const float StretchPull = 900f, StretchDrag = 22f;
    private const int Substeps = 4;

    private float _legSpeed, _stretchSpeed, _catchLeft;
    private bool _swinging, _leaping;

    public float Weight { get; private set; }
    /// <summary>-1 is streaming behind him, 0 is straight below, 1 is floating up ahead. It swings a little past both.</summary>
    public float Legs { get; private set; }
    /// <summary>Seconds into the one-second paddle loops. Slower when he is fast.</summary>
    public float Paddle { get; private set; }
    /// <summary>How much the jolt of the catch shows.</summary>
    public float Catch { get; private set; }
    /// <summary>Seconds since the tongue went tight.</summary>
    public float CatchTime { get; private set; }
    /// <summary>Extra length along his body, as a share. Negative is squashed.</summary>
    public float Stretch { get; private set; }
    public float LeapWeight { get; private set; }
    /// <summary>Seconds into the leap clip.</summary>
    public float LeapTime { get; private set; }

    public void Reset()
    {
        _legSpeed = _stretchSpeed = _catchLeft = 0f;
        _swinging = _leaping = false;
        Weight = Legs = Paddle = Catch = Stretch = LeapWeight = LeapTime = CatchTime = 0f;
    }

    /// <summary>He drops a little, as when his hands slip off his tongue.</summary>
    public void Jolt(float speed) => _stretchSpeed += speed;

    /// <param name="angle">Degrees past straight down, negative on the side he came from.</param>
    /// <param name="speed">Along the way he faces, so negative on the way back.</param>
    /// <param name="rise">Upward speed of the leap.</param>
    public void Advance(bool swinging, bool leaping, float angle, float speed, float rise, float delta, in Settings settings)
    {
        if (swinging && !_swinging)
        {
            _catchLeft = settings.CatchTime;
            CatchTime = 0f;
            _stretchSpeed = 0f;
            Legs = -1f; // He is always yanked forward out of his own flight.
            _legSpeed = Paddle = 0f;
        }
        if (leaping && !_leaping)
        {
            LeapTime = 0f;
            _stretchSpeed += settings.CatchStretch * 14f;
        }
        _swinging = swinging;
        _leaping = leaping;

        Weight = Mathf.MoveToward(Weight, swinging ? 1f : 0f, delta / Mathf.Max(swinging ? settings.Blend : settings.Release, 0.001f));
        AdvanceLegs(angle, speed, delta, settings);
        AdvanceStretch(speed, delta, settings);
        AdvanceLeap(rise, delta, settings);
    }

    private void AdvanceLegs(float angle, float speed, float delta, in Settings settings)
    {
        if (Weight <= 0f)
            return;
        float target = Legs;
        if (_swinging)
        {
            // High up he is slow and nearly level with the hook, so his legs dangle instead of lying out flat.
            float dangle = 1f - 0.85f * Mathf.SmoothStep(45f, 75f, Mathf.Abs(angle));
            target = Mathf.Clamp(angle / Mathf.Max(settings.FullAngle, 1f), -1f, 1f) * dangle;
            target = Mathf.Clamp(target - speed * 0.1f * settings.Trail, -1f, 1f);
        }
        float step = delta / Substeps;
        for (int i = 0; i < Substeps; i++)
        {
            _legSpeed += ((target - Legs) * LegPull - _legSpeed * LegDrag) * step;
            Legs = Mathf.Clamp(Legs + _legSpeed * step, -1.25f, 1.25f);
        }
        Paddle = (Paddle + delta * Mathf.Lerp(1.5f, 0.7f, Mathf.Clamp(Mathf.Abs(speed) / 12f, 0f, 1f))) % 1f;
    }

    private void AdvanceStretch(float speed, float delta, in Settings settings)
    {
        CatchTime += delta;
        _catchLeft = _swinging ? Mathf.Max(0f, _catchLeft - delta) : 0f;
        Catch = Mathf.MoveToward(Catch, _catchLeft > 0f ? 1f : 0f, delta / (_catchLeft > 0f ? 0.03f : 0.12f));
        // The jolt pulls him long and lets go, so he springs back. Speed keeps him a little long, as any weight.
        float target = _catchLeft > 0f ? settings.CatchStretch
            : _swinging ? settings.CatchStretch * 0.25f * Mathf.Clamp(speed * speed / 300f, 0f, 1f) : 0f;
        float step = delta / Substeps;
        for (int i = 0; i < Substeps; i++)
        {
            _stretchSpeed += ((target - Stretch) * StretchPull - _stretchSpeed * StretchDrag) * step;
            Stretch += _stretchSpeed * step;
        }
        if (Mathf.Abs(Stretch) < 0.0005f && Mathf.Abs(_stretchSpeed) < 0.01f && target == 0f)
            Stretch = _stretchSpeed = 0f;
    }

    private void AdvanceLeap(float rise, float delta, in Settings settings)
    {
        if (_leaping)
        {
            LeapTime += delta;
            // Hang in the star for as long as he shoots upward.
            if (LeapTime < settings.LeapHold || rise > settings.LeapTuckSpeed)
                LeapTime = Mathf.Min(LeapTime, StarEnds);
            else
                LeapTime = Mathf.Max(LeapTime, StarEnds);
        }
        bool show = _leaping && LeapTime < TuckEnds;
        float seconds = show ? 0.06f : _leaping ? LeapFade : settings.Release;
        LeapWeight = Mathf.MoveToward(LeapWeight, show ? 1f : 0f, delta / Mathf.Max(seconds, 0.001f));
    }

    /// <summary>Radians his body tips when the tongue is this far off upright.</summary>
    /// <param name="amount">Share he follows it by.</param>
    /// <param name="droop">Share of that he loses past 40 degrees.</param>
    public static float Lean(float tilt, float amount, float droop) =>
        amount * (tilt - Mathf.Max(0f, tilt - Mathf.DegToRad(40f)) * droop);

    /// <summary>How much of the behind and ahead poses to mix over the one below.</summary>
    public static (float Behind, float Ahead) Mix(float legs) =>
        (Mathf.SmoothStep(0f, 1f, Mathf.Clamp(-legs, 0f, 1f)), Mathf.SmoothStep(0f, 1f, Mathf.Clamp(legs, 0f, 1f)));
}

/// <summary>His hat on a hinge at the back of his head: it is thrown open by a shot, and drops shut with a small bounce.</summary>
public sealed class HatFlip
{
    private const int Substeps = 4;
    private const float Late = 0.02f; // Seconds the hat lags the head when a shot blows it back.
    private float _speed, _wait;

    /// <summary>Radians open. Zero is on his head.</summary>
    public float Angle { get; private set; }

    /// <summary>How hard it hit his head this tick, in radians a second.</summary>
    public float Slap { get; private set; }

    public void Reset() => Angle = _speed = _wait = Slap = 0f;

    /// <summary>The floppy hat: thrown late and hard, yanked back by the strap, wobbling, then slapped back on.</summary>
    /// <param name="open">Radians to hang at, or zero to close.</param>
    /// <param name="most">Radians at which the strap stops it.</param>
    /// <param name="floppy">0 is the stiff lid of Advance, 1 or more is loose.</param>
    public void Throw(float open, float most, float floppy, float delta)
    {
        Slap = 0f;
        if (floppy <= 0f)
        {
            Advance(open, delta);
            return;
        }
        float loose = Mathf.Min(1f, floppy);
        _wait = open > 0f ? _wait + delta : 0f;
        bool late = open > 0f && _wait <= Late * loose && Angle < 0.5f;
        float pull = late ? 0f : open > 0f ? Mathf.Lerp(2600f, 1500f, loose) : 420f;
        float drag = open > 0f ? Mathf.Lerp(62f, 22f, loose) : 13f;
        int steps = Mathf.Clamp(Mathf.CeilToInt(delta * 240f), Substeps, 60);
        float step = Mathf.Min(delta, 0.25f) / steps;
        for (int i = 0; i < steps; i++)
        {
            _speed += ((open - Angle) * pull - _speed * drag) * step;
            Angle += _speed * step;
            if (Angle > most && open > 0f)
                (Angle, _speed) = (most, Mathf.Min(_speed, -_speed * 0.45f));
            if (Angle > 0f)
                continue;
            Angle = 0f;
            Slap = Mathf.Max(Slap, -_speed);
            _speed = open <= 0f && _speed < -2f ? -_speed * 0.3f : 0f;
        }
        if (open <= 0f && Angle < 0.01f && Mathf.Abs(_speed) < 0.3f)
            Angle = _speed = 0f;
    }

    /// <param name="open">Radians to be open, or zero to close.</param>
    public void Advance(float open, float delta)
    {
        float pull = open > 0f ? 2600f : 420f, drag = open > 0f ? 62f : 14f;
        float step = delta / Substeps;
        for (int i = 0; i < Substeps; i++)
        {
            _speed += ((open - Angle) * pull - _speed * drag) * step;
            Angle += _speed * step;
            if (Angle > 0f)
                continue;
            Angle = 0f;
            _speed = open <= 0f && _speed < -2f ? -_speed * 0.3f : 0f;
        }
        if (open <= 0f && Angle < 0.01f && Mathf.Abs(_speed) < 0.3f)
            Reset();
    }
}
