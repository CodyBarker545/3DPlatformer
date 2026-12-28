using Godot;

/// <summary>
/// The swing under a hook: a weight on a tongue. Works in the hook's own frame and knows nothing of the scene.
/// Offsets run from the hook to the middle of his body.
/// </summary>
public sealed class TongueSwing
{
    /// <param name="Gravity">Pull while swinging. Higher crosses faster.</param>
    /// <param name="Pump">How hard steering along his motion speeds him up.</param>
    /// <param name="Brake">How hard steering against it slows him. Less than Pump, so holding one way still builds up a swing.</param>
    /// <param name="TurnSpeed">Degrees a second that steering sideways turns the swing.</param>
    /// <param name="MaximumAngle">Degrees from straight down where he always turns back.</param>
    /// <param name="MaximumSpeed">Gravity and steering never take him past this. Faster entries keep their speed.</param>
    /// <param name="CatchTime">Seconds for speed away from the hook to turn into swing as the tongue goes tight.</param>
    /// <param name="CatchTurn">Degrees a second a leap that would pass over the hook is bent to go under it.</param>
    /// <param name="Straighten">How fast a sideways wobble settles into a flat arc.</param>
    /// <param name="TuckSpeed">Fastest he is lifted clear of the floor.</param>
    /// <param name="Length">A shorter tongue lets out to this, so a shot from close by still gives a full swing.</param>
    /// <param name="LetOutSpeed">Fastest the tongue lets out for that.</param>
    /// <param name="Shortest">The player cannot reel in past this.</param>
    /// <param name="Longest">Nor let out past this.</param>
    /// <param name="ReelIn">Metres a second he pulls himself up.</param>
    /// <param name="ReelOut">Metres a second he lets himself down.</param>
    /// <param name="ReelWeight">Share of the climb his swing pays for, and gets back coming down. 1 is a real weight.</param>
    public readonly record struct Settings(float Gravity, float Pump, float Brake, float TurnSpeed, float MaximumAngle,
        float MaximumSpeed, float CatchTime, float CatchTurn, float Straighten, float TuckSpeed, float Length,
        float LetOutSpeed, float Shortest, float Longest, float ReelIn, float ReelOut, float ReelWeight);

    public const float MinimumLength = 2f;
    private const float BrakeFrom = 45f; // The upper half of the arc, where he may slow down early.
    private const float LengthRate = 8f; // How firmly the tongue eases to its length.
    private const float LengthPull = 60f, ReelPull = 40f; // Most those may change his speed, in m/s².
    private const float TurnPull = 4f; // Turning reaches full speed in a quarter of a second.
    private const float Give = 1.2f; // Metres a hard catch may stretch the tongue past its longest.
    private const int Substeps = 4;

    private Vector3 _velocity; // Without the turning, which moves the whole swing round the hook.
    private bool _slack; // Since the catch he flies free inside the tongue's length. It only stops him going too far out.
    private bool _held; // The tongue is stopping him from going further out.
    private float _jolt; // Speed away from the hook that it still has to turn into swing.
    private bool _passUnder; // The catch is bending a leap at the hook to go under it.
    private float _reel; // Speed the player is changing the length at, positive for longer.
    private float _turn; // Radians a second the swing is turning.

    public Vector3 Offset { get; private set; }
    /// <summary>His real speed: round the hook, along the tongue and turning.</summary>
    public Vector3 Velocity => _velocity + Vector3.Up.Cross(Offset) * _turn;
    /// <summary>Level direction the swing set out in, turned by steering. He keeps facing it.</summary>
    public Vector3 Heading { get; private set; } = Vector3.Forward;
    public float Seconds { get; private set; }
    /// <summary>The length the tongue eases to. A low floor can hold it shorter.</summary>
    public float Length { get; private set; }
    /// <summary>Degrees from straight down.</summary>
    public float Angle => Mathf.RadToDeg(Offset.AngleTo(Vector3.Down));

    /// <param name="facing">Which way he looks if he has no level speed of his own.</param>
    public void Begin(Vector3 offset, Vector3 velocity, Vector3 facing, in Settings settings)
    {
        Offset = offset.LengthSquared() > 0.01f ? offset : Vector3.Down * 0.1f;
        _velocity = velocity;
        Seconds = _reel = _turn = 0f;
        _slack = true;
        _held = false;
        Length = Mathf.Min(Mathf.Max(Offset.Length(), settings.Length), settings.Longest);

        Vector3 outward = Offset.Normalized();
        Vector3 travel = velocity with { Y = 0f };
        Vector3 along = velocity - outward * velocity.Dot(outward);
        Vector3 forward = travel - outward * travel.Dot(outward);
        // A leap forward and up at the next hook would pass over it and swing him backward.
        bool level = travel.Length() > Mathf.Max(1f, Mathf.Abs(velocity.Y));
        _passUnder = level && outward.Y < -0.1f && along.Dot(forward) < 0f;

        // He swings the way he was going. In a steep fall that is the way the tongue turns the fall.
        Vector3 way = (level ? travel : along) with { Y = 0f };
        if (way.Length() < 1f)
            way = -Offset with { Y = 0f };
        if (way.Length() < 0.5f)
            way = facing with { Y = 0f };
        way = way.LengthSquared() > 0.0001f ? way.Normalized() : Vector3.Forward;
        // He looks along it the way he was already going.
        Vector3 looks = travel.Length() >= 1f ? travel : facing with { Y = 0f };
        Heading = way.Dot(looks) < 0f ? -way : way;
    }

    /// <summary>Where the body really ended up, after walls had their say.</summary>
    public void MoveTo(Vector3 offset)
    {
        if (offset.LengthSquared() < 0.01f)
            return;
        Offset = offset;
        if (!_slack)
            Length = Mathf.Min(Length, offset.Length());
    }

    /// <summary>Drops the speed into a surface and gives a little of it back, so he never sticks to it.</summary>
    public void Bounce(Vector3 normal, float share)
    {
        if (normal.Y < 0.7f)
            Length = Mathf.Min(Length, Offset.Length()); // A wall ends the letting out.
        _velocity = Velocity;
        _turn = 0f;
        float into = _velocity.Dot(normal);
        if (into < 0f)
            _velocity -= normal * (into * (1f + share));
    }

    /// <param name="room">Longest the tongue may be before he drags on the floor under the hook.</param>
    /// <param name="drop">Metres he may still be let down before his feet touch what is under him now.</param>
    /// <param name="wish">Level direction he is steered in, up to length 1.</param>
    /// <param name="reel">-1 pulls him up, 1 lets him down.</param>
    public void Step(float delta, float room, float drop, Vector3 wish, float reel, in Settings settings)
    {
        Seconds += delta;
        float step = delta / Substeps;
        for (int i = 0; i < Substeps; i++)
        {
            float before = Offset.Y;
            Advance(step, Mathf.Max(room, MinimumLength), drop, wish, reel, settings);
            drop -= before - Offset.Y;
        }
    }

    private void Advance(float step, float room, float drop, Vector3 wish, float reel, in Settings settings)
    {
        float length = Offset.Length();
        Vector3 outward = Offset / length;
        // Near the floor he may swing on, but not be let further down.
        float longest = Mathf.Min(room, length + Mathf.Max(0f, drop) / Mathf.Max(0.2f, -outward.Y));
        Reel(reel, length, longest, step, settings);
        float target = Mathf.Min(Length, longest);
        float change = _reel + Mathf.Clamp((target - length) * LengthRate, -settings.TuckSpeed, settings.LetOutSpeed);

        PassUnder(outward, step, settings);
        float away = _velocity.Dot(outward);
        Vector3 along = _velocity - outward * away;
        Vector3 gravity = Vector3.Down * settings.Gravity;
        float before = along.Length();
        along += (gravity - outward * gravity.Dot(outward)) * step;
        along += Push(outward, along, wish, settings) * step;
        along = along.LimitLength(Mathf.Max(before, settings.MaximumSpeed));
        along = BrakeNearTheTop(outward, along, length, step, settings);
        along = Flatten(outward, along, step, settings);

        if (_slack)
            FlyFree(along + outward * (away + gravity.Dot(outward) * step), change, target, step, settings);
        else
        {
            away = Mathf.MoveToward(away, change, LengthPull * step);
            float speed = along.Length();
            // Pulling himself up costs some of his swing, as it would a real weight.
            float climb = -_reel * step * Mathf.Max(0f, -outward.Y);
            float paid = Mathf.Sqrt(Mathf.Max(0f, speed * speed - 2f * settings.Gravity * settings.ReelWeight * climb));
            speed = Mathf.Min(paid, Mathf.Max(speed, settings.MaximumSpeed));
            Vector3 next = (Offset + along * step).Normalized();
            along -= next * along.Dot(next);
            Offset = next * Mathf.Max(0.1f, length + away * step);
            _velocity = along.Normalized() * speed + next * away;
        }
        Turn(wish, step, settings);
    }

    // The player's own changes of length. Eases in and out, and slows down before either end.
    private void Reel(float reel, float length, float longest, float step, in Settings settings)
    {
        if (reel == 0f && _reel == 0f)
            return;
        if (_slack || _reel == 0f)
            Length = length;
        _slack = _passUnder = false;
        float end = Mathf.Min(settings.Longest, longest);
        float wanted = Mathf.Clamp(reel * (reel < 0f ? settings.ReelIn : settings.ReelOut),
            -Mathf.Max(0f, Length - settings.Shortest) * LengthRate, Mathf.Max(0f, end - Length) * LengthRate);
        _reel = Mathf.MoveToward(_reel, wanted, ReelPull * step);
        if (Mathf.Abs(_reel) < 0.001f)
            _reel = 0f;
        Length += _reel * step;
    }

    // A free flight, until he would go further out than the tongue lets him. What it takes from that turns into swing.
    private void FlyFree(Vector3 velocity, float change, float target, float step, in Settings settings)
    {
        velocity = velocity.LimitLength(Mathf.Max(_velocity.Length(), settings.MaximumSpeed));
        Offset += velocity * step;
        float length = Offset.Length();
        Vector3 outward = Offset / length;
        float away = velocity.Dot(outward);
        // This close to the hook he just flies on past it. A tight little circle would fling him round.
        change = length < MinimumLength ? Mathf.Max(away, 0f) : Mathf.Max(change, 0f);
        _held &= away > change;
        if (away > change)
        {
            if (!_held)
                _jolt = away - change;
            _held = true;
            float room = Mathf.Max(settings.Longest, target) + Give - length;
            _jolt *= Mathf.Exp(-step / Mathf.Clamp(room / Mathf.Max(_jolt, 0.1f), 0.04f, Mathf.Max(settings.CatchTime, 0.04f)));
            float most = Mathf.Min(away, change + _jolt);
            Vector3 along = velocity - outward * away;
            float speed = along.Length();
            // Nearly along the arc all of it is kept. Straight at the end of the tongue there is no way on, and it is lost.
            float kept = Mathf.Min(1f, speed * speed / (away * away + 0.0001f));
            speed = Mathf.Sqrt(speed * speed + kept * Mathf.Max(0f, away * away - most * most));
            velocity = along.Normalized() * speed + outward * most;
        }
        // Until it is taut. If he went too far out, it eases him back in from there.
        _slack = length < target - 0.05f || away < -0.5f || _jolt > 0.5f;
        _velocity = velocity;
    }

    private void PassUnder(Vector3 outward, float step, in Settings settings)
    {
        if (!_passUnder)
            return;
        Vector3 forward = Forward(outward);
        float angle = _velocity.AngleTo(forward);
        Vector3 axis = _velocity.Cross(forward);
        _passUnder = outward.Y < -0.1f && angle > Mathf.DegToRad(60f) && axis.LengthSquared() > 1e-6f;
        if (_passUnder)
            _velocity = _velocity.Rotated(axis.Normalized(), Mathf.DegToRad(settings.CatchTurn) * step);
    }

    /// <summary>Along the arc, the way he faces.</summary>
    private Vector3 Forward(Vector3 outward) => (Heading - outward * Heading.Dot(outward)).Normalized();

    // Along his motion it speeds him up, against it it slows him and then sends him back.
    private Vector3 Push(Vector3 outward, Vector3 along, Vector3 wish, in Settings settings)
    {
        Vector3 push = Forward(outward) * wish.Dot(Heading) * Mathf.Max(0f, -outward.Y);
        return push * (along.Dot(push) < 0f ? settings.Brake : settings.Pump);
    }

    // Sideways steering turns the whole swing round the hook, until it runs the way he is steered.
    private void Turn(Vector3 wish, float step, in Settings settings)
    {
        float full = Mathf.DegToRad(settings.TurnSpeed);
        float side = wish.Dot(Vector3.Up.Cross(Heading)) * (wish.Dot(Heading) < 0f ? -1f : 1f);
        _turn = Mathf.MoveToward(_turn, side * full, full * TurnPull * step);
        if (_turn == 0f)
            return;
        Offset = Offset.Rotated(Vector3.Up, _turn * step);
        _velocity = _velocity.Rotated(Vector3.Up, _turn * step);
        Heading = Heading.Rotated(Vector3.Up, _turn * step).Normalized();
    }

    private static Vector3 BrakeNearTheTop(Vector3 outward, Vector3 along, float length, float step, in Settings settings)
    {
        float angle = outward.AngleTo(Vector3.Down);
        if (along.Y <= 0f || angle < Mathf.DegToRad(BrakeFrom) || angle > Mathf.Pi * 0.5f)
            return along;
        float speed = along.Length();
        float left = Mathf.Max(0.3f, length * (Mathf.DegToRad(settings.MaximumAngle) - angle));
        float extra = speed * speed / (2f * left) - settings.Gravity * Mathf.Sin(angle);
        return along.LimitLength(Mathf.Max(0f, speed - Mathf.Max(0f, extra) * step));
    }

    private Vector3 Flatten(Vector3 outward, Vector3 along, float step, in Settings settings)
    {
        Vector3 side = Vector3.Up.Cross(Heading);
        side -= outward * side.Dot(outward);
        if (side.LengthSquared() < 0.01f)
            return along;
        side = side.Normalized();
        float wobble = along.Dot(side), speed = along.Length();
        Vector3 main = along - side * wobble;
        wobble *= Mathf.Exp(-Mathf.Max(0f, settings.Straighten) * step);
        if (main.Length() > Mathf.Abs(wobble))
            main = main.Normalized() * Mathf.Sqrt(Mathf.Max(0f, speed * speed - wobble * wobble));
        return main + side * wobble;
    }

    /// <summary>The speed he flies off with: all of it, with a small hop so letting go early or late is fair.</summary>
    public static Vector3 LetGo(Vector3 velocity, float lift, float minimumRise) =>
        velocity with { Y = Mathf.Max(velocity.Y + Mathf.Max(0f, lift), minimumRise) };
}
