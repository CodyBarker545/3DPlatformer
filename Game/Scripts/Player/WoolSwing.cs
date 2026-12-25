using Godot;

/// <summary>
/// Swings his sweater like heavy, damp wool: later, slower and lower than the hat, with the most at the hem and the slack of
/// the sleeves. It is driven only by how his hips and arms really move, measured against whatever carries him.
/// Pure rules, no nodes.
/// </summary>
public sealed class WoolSwing
{
    /// <param name="Weight">How hard his movement throws the wool about.</param>
    /// <param name="Wind">How hard the air blows it as he falls and flies.</param>
    public readonly record struct Settings(float Weight, float Wind);

    /// <summary>A part of him that carries wool: how it is turned from the rest pose, and where it is in the world.</summary>
    public readonly record struct Part(Quaternion Turn, Vector3 At);

    /// <param name="Fitted">How much a pose with its own sweater shape has it, from 0 to 1. The wool hangs still there.</param>
    /// <param name="Pressed">How much the thrown-back hat lies on his back, from 0 to 1. The wool stays flat under it,
    /// flattest on the rope (2), where the crown rests on his lower back.</param>
    public readonly record struct Motion(Part Hips, Part LeftArm, Part RightArm, Vector3 Carried, bool Standing, bool Running, float Fitted, float Pressed);

    // One part of him and what the wool on it feels.
    private struct Feel
    {
        private Quaternion _turnWas;
        private Vector3 _atWas;
        private bool _moving;
        public Vector3 Speed, Push, Turned;

        // False when he was put down somewhere else.
        public bool Follow(Part now, Vector3 carried, float delta, float smooth)
        {
            Vector3 way = _moving ? (now.At - _atWas) / delta - carried : Vector3.Zero;
            bool steady = _moving && way.LengthSquared() < Teleport * Teleport;
            if (steady)
            {
                Vector3 was = Speed;
                Speed = Speed.Lerp(way, 1f - Mathf.Exp(-smooth * delta));
                Push = (-(Speed - was) / delta).LimitLength(MostPush);
                Turned = ClothSpring.TurnOf(_turnWas.Inverse() * now.Turn);
            }
            else
                Speed = Push = Turned = Vector3.Zero;
            (_turnWas, _atWas, _moving) = (now.Turn, now.At, true);
            return steady;
        }
    }

    private struct Sleeve
    {
        public Feel Feel;
        public ClothSpring Over, Ahead;
    }

    private const float Creep = 0.0008f; // Heavy wool sinks back the last bit instead of hanging where it stopped.
    private const float Tick = 1f / 240f, MostPush = 110f, Teleport = 90f;

    private Feel _hips;
    private Sleeve _left, _right;
    private ClothSpring _ahead, _aside, _billow, _ride, _twist, _belly;
    private float _calm, _run, _wave;
    private readonly float[] _shape = new float[SweaterBend.Count];

    /// <summary>How strong each <see cref="SweaterBend.Shape"/> is.</summary>
    public System.ReadOnlySpan<float> Shape => _shape;
    public bool AtRest { get; private set; } = true;

    public void Reset()
    {
        _hips = default;
        _left = _right = default;
        _ahead = _aside = _billow = _ride = _twist = _belly = default;
        _calm = _run = _wave = 0f;
        System.Array.Clear(_shape);
        AtRest = true;
    }

    public void Advance(in Motion his, float strength, in Settings settings, float delta)
    {
        if (delta <= 0f)
            return;
        if (strength <= 0f)
        {
            Reset();
            return;
        }
        bool steady = _hips.Follow(his.Hips, his.Carried, delta, 40f);
        steady &= _left.Feel.Follow(his.LeftArm, his.Carried, delta, 40f);
        steady &= _right.Feel.Follow(his.RightArm, his.Carried, delta, 40f);
        if (!steady)
        {
            (Feel hips, Feel left, Feel right) = (_hips, _left.Feel, _right.Feel);
            Reset();
            (_hips, _left.Feel, _right.Feel) = (hips, left, right);
            return;
        }
        // Standing, his idle bounce never stirs it. Running it keeps quiet, because the hat, arms and legs are busy.
        _calm = his.Standing ? Mathf.MoveToward(_calm, 1f, delta / 0.45f) : 0f;
        _run = Mathf.MoveToward(_run, his.Running ? 1f : 0f, delta * 6f);
        float quiet = 1f - 0.45f * _run;

        Quaternion home = his.Hips.Turn.Inverse();
        Vector3 thrown = home * _hips.Push * Stirs(_hips.Push.Length()) * settings.Weight * quiet;
        float blow = Mathf.SmoothStep(1f, 5f, _hips.Speed.Length()) * (1f - _calm);
        Vector3 air = home * -_hips.Speed * blow * settings.Wind, turned = _hips.Turned * (1f - _calm) * settings.Weight;
        // Hung up tilted, as in a dash or on the rope, the wool falls toward the ground.
        Vector3 down = home * Vector3.Down * (1f - _calm);
        float spin = Mathf.Min(16f, turned.Length() / delta);
        _twist.At -= Mathf.Clamp(turned.Y, -0.5f, 0.5f) * 0.9f;
        float lift = Mathf.Clamp(air.Y, -14f, 30f), flap = Mathf.Clamp((air.Length() - 9f) / 14f, 0f, 1f);

        int steps = Mathf.Clamp(Mathf.CeilToInt(delta / Tick), 1, 60);
        float h = Mathf.Min(delta, 0.25f) / steps;
        for (int i = 0; i < steps; i++)
        {
            _wave += h * 21f;
            float shake = Mathf.Sin(_wave), other = Mathf.Sin(_wave * 0.77f + 1.3f);
            _ahead.Step(0f, 135f, 8f, thrown.Z * 2.6f + air.Z * (6f - 3f * _run) + down.Z * 40f + shake * flap * 14f, h);
            _aside.Step(0f, 135f, 8f, thrown.X * 2.6f + air.X * 6f + down.X * 40f + other * flap * 14f, h);
            _billow.Step(0f, 120f, 9f, Mathf.Max(0f, lift) * 6f + thrown.Y * (thrown.Y < 0f ? 2.2f : 0.7f) + (spin * spin * 0.35f + new Vector2(thrown.X, thrown.Z).Length() * 1.1f) * (1f - _run) + shake * flap * 9f, h);
            _ride.Step(0f, 150f, 8f, thrown.Y * 2.4f + lift * 2.4f + other * flap * 10f, h);
            _twist.Step(0f, 120f, 8f, 0f, h);
            _belly.Step(0f, 260f, 12f, Mathf.Clamp(-thrown.Y, -30f, 80f) * 3f, h);
            _ahead.Rub(0.005f, 0f, Creep);
            _aside.Rub(0.005f, 0f, Creep);
            _billow.Rub(0.005f, 0f, Creep);
            _ride.Rub(0.005f, 0f, Creep);
            _twist.Rub(0.004f, 0f, Creep);
            _belly.Rub(0.005f, 0f, Creep);
        }
        Flap(ref _left, his.LeftArm, true, settings, quiet, steps, h);
        Flap(ref _right, his.RightArm, false, settings, quiet, steps, h);
        Show(strength * (1f - 0.75f * his.Fitted), his.Pressed);
    }

    private float Stirs(float push) => Mathf.SmoothStep(Mathf.Lerp(3f, 34f, _calm), Mathf.Lerp(16f, 80f, _calm), push);

    private void Flap(ref Sleeve sleeve, Part arm, bool left, in Settings settings, float quiet, int steps, float h)
    {
        (Vector3 over, Vector3 ahead) = SweaterBend.ArmWays(left);
        Vector3 push = arm.Turn.Inverse() * (sleeve.Feel.Push * Stirs(sleeve.Feel.Push.Length()) * settings.Weight
            - sleeve.Feel.Speed * 5f * Mathf.SmoothStep(1.5f, 6f, sleeve.Feel.Speed.Length()) * (1f - _calm) * settings.Wind) * quiet;
        for (int i = 0; i < steps; i++)
        {
            sleeve.Over.Step(0f, 230f, 11f, push.Dot(over) * 2.6f, h);
            sleeve.Ahead.Step(0f, 230f, 11f, push.Dot(ahead) * 2.6f, h);
            sleeve.Over.Rub(0.006f, 0f, Creep);
            sleeve.Ahead.Rub(0.006f, 0f, Creep);
        }
    }

    private void Show(float strength, float pressed)
    {
        // Out is free, but on the other side the wool soon lies against him.
        // Under the crown nothing may bulge, or it shows through the hat.
        float free = 1f - 0.85f * Mathf.Min(1f, pressed), back = 1f - 0.35f * Mathf.Min(1f, pressed) - 0.65f * Mathf.Max(0f, pressed - 1f);
        float ahead = _ahead.At * strength, aside = _aside.At * strength;
        Set(SweaterBend.Shape.HemBack, Side(-ahead * back));
        Set(SweaterBend.Shape.HemFront, Side(ahead));
        Set(SweaterBend.Shape.HemLeft, Side(aside));
        Set(SweaterBend.Shape.HemRight, Side(-aside));
        Set(SweaterBend.Shape.Billow, ClothSpring.Give(_billow.At * strength * free, 0.1f, 0.85f));
        Set(SweaterBend.Shape.Ride, ClothSpring.Give(_ride.At * strength * Mathf.Min(1f, 2f - pressed), 0.6f, 0.45f));
        Set(SweaterBend.Shape.Twist, ClothSpring.Give(_twist.At * strength, 1f, 1f));
        Set(SweaterBend.Shape.Belly, ClothSpring.Give(_belly.At * strength * free, 0.25f, 1f));
        Arm(SweaterBend.Shape.LeftUnder, _left);
        Arm(SweaterBend.Shape.RightUnder, _right);
        AtRest = true;
        foreach (float amount in _shape)
            AtRest &= amount == 0f;

        void Set(SweaterBend.Shape shape, float amount) => _shape[(int)shape] = amount;
        void Arm(SweaterBend.Shape first, in Sleeve sleeve)
        {
            Set(first, Out(-sleeve.Over.At));
            Set(first + 1, Out(sleeve.Over.At));
            Set(first + 2, Out(-sleeve.Ahead.At));
            Set(first + 3, Out(sleeve.Ahead.At));
        }
        float Out(float at) => ClothSpring.Give(at * strength, 0.15f, 1.2f);
        static float Side(float at) => ClothSpring.Give(at, 0.15f, 1.3f);
    }
}
