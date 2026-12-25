using Godot;

/// <summary>
/// The kick of a tongue shot, like a small cannon going off in his mouth: a hard shove, a springy way back, and
/// arms and legs that arrive late. Looks only, and independent of scene nodes. TongueBodyPose draws it.
/// </summary>
public sealed class TongueRecoil
{
    private const float HoldTime = 0.075f; // Seconds he is shoved before the springs take him back.
    private const float SnapHold = 0.03f, SnapSize = 0.42f; // The tongue slapping back into his mouth.
    private const float KickRate = 58f, KickBack = 17f, KickBounce = 0.45f;
    private const float LimbRate = 36f, LimbBack = 15f, LimbBounce = 0.42f;
    private const float SquashRate = 90f, SquashBack = 24f, SquashBounce = 0.32f;
    private const float CaughtRate = 60f; // A pull or swing takes over: no bounce, gone in a few ticks.
    private const float StepTime = 0.085f, FirstStep = 0f, StepGap = 0.07f, StepsHome = 0.2f;
    private const int Substeps = 4;

    private Vector3 _aim = Vector3.Back, _kickSpeed, _limbSpeed;
    private float _squashSpeed, _hold, _size, _time = float.PositiveInfinity;
    private float _toSide = 1f;
    private bool _caught;

    /// <summary>Where the shove comes from, about one long at its height. He goes the other way. It swings past zero on the way back.</summary>
    public Vector3 Kick { get; private set; }
    /// <summary>The same for his arms and legs, which are later and looser.</summary>
    public Vector3 Limbs { get; private set; }
    /// <summary>The pulse that squashes him, 1 at its height.</summary>
    public float Squash { get; private set; }
    /// <summary>1 when nothing holds him, 0 when his feet are on something.</summary>
    public float Air { get; private set; }
    /// <summary>How far each foot has stepped away from the shot, up to 1 for a level one, and in Y how high it is in that step.</summary>
    public Vector3 LeftStep { get; private set; }
    public Vector3 RightStep { get; private set; }
    /// <summary>Which way he twists. -1 to 1. Every shot takes the other side.</summary>
    public float Side { get; private set; } = 1f;
    /// <summary>Seconds his arms have been going round.</summary>
    public float Whirl { get; private set; }
    public bool Active { get; private set; }

    public void Reset()
    {
        Kick = Limbs = _kickSpeed = _limbSpeed = Vector3.Zero;
        Squash = _squashSpeed = _hold = Air = 0f;
        LeftStep = RightStep = Vector3.Zero;
        _time = float.PositiveInfinity;
        Side = _toSide = 1f;
        Whirl = 0f;
        Active = _caught = false;
    }

    /// <param name="aim">Unit direction of the shot, read on the tick it is fired.</param>
    /// <param name="caught">The tongue is hauling him somewhere, which cuts the recoil short.</param>
    /// <param name="home">The tongue is back in his mouth this tick.</param>
    public void Advance(bool fired, Vector3 aim, bool caught, bool home, bool airborne, float delta)
    {
        if (fired)
        {
            _toSide = -_toSide;
            _aim = aim;
            _hold = HoldTime;
            _size = 1f;
            _time = 0f;
            _caught = false;
            if (!Active)
            {
                Air = airborne ? 1f : 0f;
                Side = _toSide;
            }
            Active = true;
        }
        if (!Active)
            return;
        _time += delta;
        Whirl += delta;
        Side = Mathf.MoveToward(Side, _toSide, delta / 0.05f);
        _caught |= caught;
        if (_caught)
            _hold = 0f;
        else if (home && !fired)
        {
            _hold = SnapHold;
            _size = SnapSize;
        }
        // Hauled off his feet, the pull has his legs already.
        if (!_caught)
            Air = Mathf.MoveToward(Air, airborne ? 1f : 0f, delta / 0.08f);

        Vector3 target = _hold > 0f ? _aim * _size : Vector3.Zero;
        float pulse = _hold > 0f ? _size : 0f;
        float step = delta / Substeps;
        for (int i = 0; i < Substeps; i++)
        {
            (Kick, _kickSpeed) = Spring(Kick, _kickSpeed, target, KickRate, KickBack, KickBounce, step);
            (Limbs, _limbSpeed) = Spring(Limbs, _limbSpeed, target, LimbRate, LimbBack, LimbBounce, step);
            (Vector3 squash, Vector3 speed) = Spring(new Vector3(Squash, 0f, 0f), new Vector3(_squashSpeed, 0f, 0f),
                new Vector3(pulse, 0f, 0f), SquashRate, SquashBack, SquashBounce, step);
            (Squash, _squashSpeed) = (squash.X, speed.X);
        }
        _hold -= delta;
        LeftStep = Step(LeftStep, _toSide > 0f ? 0f : StepGap, delta);
        RightStep = Step(RightStep, _toSide > 0f ? StepGap : 0f, delta);

        if (_hold <= 0f && _time > 0.2f && Kick.Length() + Limbs.Length() + Mathf.Abs(Squash) < 0.025f
            && _kickSpeed.Length() + _limbSpeed.Length() + Mathf.Abs(_squashSpeed) < 0.4f
            && LeftStep.Length() + RightStep.Length() < 0.01f)
        {
            float side = _toSide;
            Reset();
            Side = _toSide = side;
        }
    }

    // Shoved hard while the shot lasts, then let go to bounce home.
    private (Vector3, Vector3) Spring(Vector3 at, Vector3 speed, Vector3 target, float rate, float back, float bounce, float step)
    {
        if (_hold <= 0f)
            (rate, bounce) = _caught ? (CaughtRate, 1f) : (back, bounce);
        else
            bounce = 1f;
        speed += ((target - at) * rate * rate - speed * (2f * bounce * rate)) * step;
        return (at + speed * step, speed);
    }

    // Two quick little steps back to stay on his feet, and two home again.
    private Vector3 Step(Vector3 foot, float late, float delta)
    {
        float away = Part(FirstStep + late), home = Part(StepsHome + late);
        float back = Mathf.SmoothStep(0f, 1f, away) - Mathf.SmoothStep(0f, 1f, home);
        Vector3 target = _caught ? Vector3.Zero : new Vector3(-_aim.X * back, Mathf.Sin(Mathf.Pi * away) + 0.6f * Mathf.Sin(Mathf.Pi * home), -_aim.Z * back);
        // Eased, so a second shot in the middle of a step does not jump.
        foot = foot.Lerp(target, 1f - Mathf.Exp(-28f * delta));
        return target == Vector3.Zero && foot.Length() < 0.004f ? Vector3.Zero : foot;
        float Part(float from) => Mathf.Clamp((_time - from) / StepTime, 0f, 1f);
    }
}
