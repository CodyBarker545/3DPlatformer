using Godot;

/// <summary>
/// Moves his hat like a floppy rubber sou'wester with a weight of its own, held on by the chin strap. It is driven only by
/// how his head really moves, measured against whatever carries him, so every move he has shakes it in its own way.
/// Pure rules, no nodes. Lengths are metres of the model.
/// </summary>
public sealed class HatFlop
{
    /// <param name="Weight">How hard his movement throws the hat about.</param>
    /// <param name="Wind">How hard the air lifts it as he falls or runs.</param>
    /// <param name="Reach">How far the strap lets it off his head, in metres.</param>
    /// <param name="Lean">How far it may tip or turn on his head, in radians.</param>
    public readonly record struct Settings(float Weight, float Wind, float Reach, float Lean);

    /// <summary>What happens to him this tick.</summary>
    public readonly record struct Motion(Quaternion Head, Vector3 At, Vector3 Carried, bool Fired, bool Standing);

    private const float Tick = 1f / 240f, Gravity = 24f;
    private const float MostPush = 130f, Teleport = 90f; // m/s2 and m/s.
    private const float CrookedFor = 0.13f;

    private ClothSpring _lift, _pitch, _yaw, _roll, _aside, _back, _front, _left, _right, _squash;
    private Quaternion _headWas;
    private Vector3 _atWas, _speed, _push;
    private Vector3 _crooked;
    private float _crookedLeft, _wave;
    private int _shots;
    private bool _moving;
    private float _calm; // 1 once he has stood still for a moment.

    /// <summary>Metres off his head, along its own up.</summary>
    public float Lift { get; private set; }
    /// <summary>How far it has tipped (X), turned (Y) and leaned (Z) on his head.</summary>
    public Vector3 Tilt { get; private set; }
    /// <summary>How far round his neck it has swung while it is thrown back, in radians.</summary>
    public float Aside { get; private set; }
    public HatBend Bend { get; private set; }
    /// <summary>From -1 to 1, a little different for each shot.</summary>
    public float Luck { get; private set; }
    public bool AtRest => Lift == 0f && Tilt == Vector3.Zero && Aside == 0f && Bend.IsFlat;

    public void Reset()
    {
        _lift = _pitch = _yaw = _roll = _aside = _back = _front = _left = _right = _squash = default;
        _moving = false;
        _speed = _push = _crooked = Vector3.Zero;
        _crookedLeft = _wave = _calm = 0f;
        Show(0f, new Settings(0f, 0f, 1f, 1f), 0f);
    }

    /// <summary>It slaps back onto his head, now and then crooked, and he settles it.</summary>
    public void Slap(float speed)
    {
        float hard = Mathf.Clamp(speed / 12f, 0f, 1f);
        _squash.Speed += 16f * hard;
        _back.Speed += 26f * hard;
        _front.Speed += 16f * hard;
        _left.Speed += 18f * hard;
        _right.Speed += 18f * hard;
        if (_crookedLeft > 0f || hard < 0.3f)
            return;
        float side = Luck < 0f ? -1f : 1f;
        _crooked = new Vector3(-0.05f, side * 0.2f, -side * (0.1f + 0.1f * Mathf.Abs(Luck))) * hard;
        _crookedLeft = CrookedFor;
        _lift.Speed += 0.9f * hard;
    }

    /// <param name="open">How far it is thrown back, from 0 (on his head) to 1.</param>
    public void Advance(in Motion his, float open, float strength, in Settings settings, float delta)
    {
        if (delta <= 0f)
            return;
        if (strength <= 0f)
        {
            Reset();
            return;
        }
        if (his.Fired)
        {
            _shots++;
            Luck = _shots * 0.618034f % 1f * 2f - 1f;
            _aside.Speed += Luck * 7f;
            _crookedLeft = 0f;
        }
        Vector3 way = _moving ? (his.At - _atWas) / delta - his.Carried : Vector3.Zero;
        if (!_moving || way.LengthSquared() > Teleport * Teleport)
        {
            // Put down somewhere else. Nothing blew at the hat on the way.
            Reset();
            (_headWas, _atWas, _moving) = (his.Head, his.At, true);
            return;
        }
        float ease = 1f - Mathf.Exp(-60f * delta);
        Vector3 was = _speed;
        _speed = _speed.Lerp(way, ease);
        _push = (-(_speed - was) / delta).LimitLength(MostPush);
        Vector3 turned = ClothSpring.TurnOf(_headWas.Inverse() * his.Head);
        (_headWas, _atWas) = (his.Head, his.At);

        Quaternion home = his.Head.Inverse();
        // Standing, his breathing and swaying never stir it, so it lies still. Only a big move, such as a dance, does.
        _calm = his.Standing && open <= 0f ? Mathf.MoveToward(_calm, 1f, delta / 0.2f) : 0f;
        float stirs = Mathf.SmoothStep(Mathf.Lerp(3f, 32f, _calm), Mathf.Lerp(14f, 70f, _calm), _push.Length());
        _push *= stirs;
        turned *= Mathf.SmoothStep(Mathf.Lerp(0.6f, 3.5f, _calm), Mathf.Lerp(2.5f, 9f, _calm), turned.Length() / delta);
        Vector3 thrown = home * _push * settings.Weight, air = home * -_speed * Mathf.SmoothStep(0.5f, 3f, _speed.Length()) * (1f - _calm) * settings.Wind, down = home * Vector3.Down;
        float blow = air.Length();
        // Turning his head leaves the hat behind.
        turned = turned.LimitLength(0.7f) * settings.Weight;
        float loose = 1f + Mathf.Min(1f, Lift * 6f);
        _pitch.At -= turned.X * 0.4f * loose;
        _yaw.At -= turned.Y * 0.55f * loose;
        _roll.At -= turned.Z * 0.4f * loose;
        _aside.At -= turned.Y * 0.5f * open;

        bool crooked = _crookedLeft > 0f;
        if (crooked && open < 0.1f)
            _crookedLeft -= delta;
        if (crooked && _crookedLeft <= 0f)
            _lift.Speed += 0.55f; // He gives it a hitch.
        Vector3 lies = _crookedLeft > 0f ? _crooked : Vector3.Zero;

        // Up along his head: his own jolts, the air under the brim and the weight of the hat.
        float up = thrown.Y * 1.35f + Mathf.Clamp(air.Y * 0.95f, -30f, 34f) + down.Y * Gravity;
        float flap = Mathf.Clamp((blow - 4f) / 14f, 0f, 1f) * (0.35f + 0.65f * Mathf.Clamp(Lift / 0.06f + open, 0f, 1f));
        int steps = Mathf.Clamp(Mathf.CeilToInt(delta / Tick), 1, 60);
        float h = Mathf.Min(delta, 0.25f) / steps;
        for (int i = 0; i < steps; i++)
        {
            _wave += h * (46f + 14f * flap);
            float shake = Mathf.Sin(_wave), other = Mathf.Sin(_wave * 0.73f + 1.7f);
            _lift.Step(0f, 190f, 11f, up * 0.75f * (1f - open) + shake * flap * 5f, h);
            if (_lift.At <= 0f)
            {
                float hit = -_lift.Speed;
                _lift.At = 0f;
                _lift.Speed = 0f;
                if (hit > 0.25f)
                {
                    _lift.Speed = hit * 0.25f;
                    hit = Mathf.Min(hit, 3f);
                    _squash.Speed += hit * 7f;
                    _back.Speed += hit * 5f;
                    _front.Speed += hit * 3f;
                    _left.Speed += hit * 5f;
                    _right.Speed += hit * 5f;
                }
            }
            _pitch.Step(lies.X, 300f, 15f, (thrown.Z + air.Z * 1.2f) * 0.55f + other * flap * 26f, h);
            _yaw.Step(lies.Y, 260f, 15f, shake * flap * 8f, h);
            _roll.Step(lies.Z, 300f, 15f, -(thrown.X + air.X * 1.2f) * 0.8f + shake * flap * 34f, h);
            _aside.Step(0f, 150f, 7f, (thrown.X * 0.7f + air.X * 0.6f + other * 9f) * open, h);

            // The brim lags every jolt, turns up in the wind and never quite settles in it.
            float jolt = thrown.Y * 4.6f + Mathf.Clamp(air.Y, -10f, 24f) * 12f;
            _back.Step(0f, 430f, 12f, jolt * 1.2f + Mathf.Abs(air.Z) * 7f + thrown.Z * -1.5f + shake * (flap * 150f + open * 90f), h);
            _front.Step(0f, 430f, 12f, jolt * 0.8f + air.Z * -11f + thrown.Z * 1.5f + other * flap * 90f, h);
            _left.Step(0f, 430f, 12f, jolt - air.X * 9f + thrown.X * 1.5f + other * (flap * 130f + open * 110f), h);
            _right.Step(0f, 430f, 12f, jolt + air.X * 9f - thrown.X * 1.5f - other * (flap * 130f + open * 110f), h);
            // Pushed up under the hat he squashes the crown. Pulled off him it draws out long.
            _squash.Step(-_lift.At * 3f, 700f, 17f, Mathf.Clamp(-thrown.Y, -40f, 110f) * 4.5f, h);

            _pitch.Rub(0.0045f, lies.X);
            _yaw.Rub(0.0035f, lies.Y);
            _roll.Rub(0.0040f, lies.Z);
            _aside.Rub(0.003f, 0f);
            _back.Rub(0.006f, 0f);
            _front.Rub(0.006f, 0f);
            _left.Rub(0.006f, 0f);
            _right.Rub(0.006f, 0f);
            _squash.Rub(0.005f, 0f);
        }
        if (_lift.At < 0.0012f && Mathf.Abs(_lift.Speed) < 0.06f)
            _lift = default;
        Show(strength, settings, open);
    }

    private void Show(float strength, in Settings settings, float open)
    {
        Lift = ClothSpring.Give(_lift.At * strength, settings.Reach, settings.Reach) * (1f - 0.85f * Mathf.Min(1f, open * 2f));
        float lean = settings.Lean;
        Tilt = new Vector3(ClothSpring.Give(_pitch.At * strength * (1f - 0.8f * open), lean, lean * 0.5f), ClothSpring.Give(_yaw.At * strength, lean * 1.5f, lean * 1.5f), ClothSpring.Give(_roll.At * strength, lean, lean));
        Aside = ClothSpring.Give(_aside.At * strength, 0.5f, 0.5f) * open;
        float tied = 1f - 0.4f * open; // Thrown back, the strap pulls at both sides of the brim.
        // Down in front are his eyes, and down at the sides his cheeks.
        Bend = new HatBend(ClothSpring.Give(_back.At * strength, 0.7f, 1.3f), ClothSpring.Give(_front.At * strength, 0.25f, 1.1f),
            ClothSpring.Give(_left.At * strength * tied, 0.45f, 1.2f), ClothSpring.Give(_right.At * strength * tied, 0.45f, 1.2f), ClothSpring.Give(_squash.At * strength, 0.5f * (1f - open) + 0.001f, 1f));
    }

    /// <summary>Where it sits on his head: tipped about the crown of his head, and raised so its rim stays out of his skin.</summary>
    public Transform3D Seat()
    {
        if (Lift == 0f && Tilt == Vector3.Zero)
            return Transform3D.Identity;
        Vector3 middle = new(0f, 0.98f, -0.01f);
        Basis turn = Tilt.LengthSquared() < 0.0000001f ? Basis.Identity : new Basis(Tilt.Normalized(), Tilt.Length());
        float over = Mathf.Sin(new Vector2(Tilt.X, Tilt.Z).Length());
        return new Transform3D(turn, middle - turn * middle + Vector3.Up * (Lift + over * 0.14f));
    }
}
