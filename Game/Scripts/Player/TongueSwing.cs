using Godot;

/// <summary>
/// The swing under a hook: a weight on a taut tongue. Works in the hook's own frame and knows nothing of the scene.
/// Offsets run from the hook to the middle of his body.
/// </summary>
public sealed class TongueSwing
{
    /// <param name="Gravity">Pull while swinging. Higher crosses faster.</param>
    /// <param name="RestAngle">Degrees from straight down that a slow swing builds up to and then keeps.</param>
    /// <param name="Assist">How hard a slow swing is helped along, only in the lower half.</param>
    /// <param name="MaximumAngle">Degrees from straight down where he always turns back.</param>
    /// <param name="MaximumSpeed">Gravity and the help never take him past this. Faster entries keep their speed.</param>
    /// <param name="CatchTime">Seconds for speed toward or away from the hook to turn into swing.</param>
    /// <param name="Straighten">How fast a sideways wobble settles into a flat arc.</param>
    /// <param name="TuckSpeed">Fastest he is lifted clear of the floor.</param>
    /// <param name="Length">A shorter tongue lets out to this, so a shot from close by still gives a full swing.</param>
    /// <param name="LetOutSpeed">Fastest the tongue lets out.</param>
    public readonly record struct Settings(float Gravity, float RestAngle, float Assist, float MaximumAngle,
        float MaximumSpeed, float CatchTime, float Straighten, float TuckSpeed, float Length, float LetOutSpeed);

    public const float MinimumLength = 2f;
    private const float BrakeFrom = 45f; // The upper half of the arc, where he may slow down early.
    private const int Substeps = 4;

    private Vector3 _along; // Speed around the hook, always at right angles to the tongue.
    private float _outward; // Speed away from the hook left over from the catch.
    private bool _lettingOut; // Once a swing: a wall, a low floor or the full length ends it, so it can't be pumped for speed.
    private bool _catching; // The tongue has just gone tight and his flight is still bending into the arc.

    public Vector3 Offset { get; private set; }
    public Vector3 Velocity => _along + Offset.Normalized() * _outward;
    /// <summary>Level direction the swing set out in. He keeps facing it.</summary>
    public Vector3 Heading { get; private set; } = Vector3.Forward;
    public float Seconds { get; private set; }
    /// <summary>Degrees from straight down.</summary>
    public float Angle => Mathf.RadToDeg(Offset.AngleTo(Vector3.Down));

    /// <param name="facing">Used when he hangs straight down with no speed of his own.</param>
    public void Begin(Vector3 offset, Vector3 velocity, Vector3 facing)
    {
        Offset = offset.LengthSquared() > 0.01f ? offset : Vector3.Down * 0.1f;
        Seconds = 0f;
        _catching = true;
        _lettingOut = true;
        Vector3 travel = velocity with { Y = 0f };
        if (travel.Length() < 1f)
            travel = -Offset with { Y = 0f };
        if (travel.Length() < 0.5f)
            travel = facing with { Y = 0f };
        Heading = travel.LengthSquared() > 0.0001f ? travel.Normalized() : Vector3.Forward;
        SetVelocity(velocity);
    }

    /// <summary>Where the body really ended up, after walls had their say.</summary>
    public void MoveTo(Vector3 offset)
    {
        if (offset.LengthSquared() < 0.01f)
            return;
        Vector3 velocity = Velocity;
        Offset = offset;
        SetVelocity(velocity);
    }

    /// <summary>Drops the speed into a surface and gives a little of it back, so he never sticks to it.</summary>
    public void Bounce(Vector3 normal, float share)
    {
        if (normal.Y < 0.7f)
            _lettingOut = false;
        Vector3 velocity = Velocity;
        float into = velocity.Dot(normal);
        if (into < 0f)
            SetVelocity(velocity - normal * (into * (1f + share)));
    }

    private void SetVelocity(Vector3 velocity)
    {
        Vector3 down = Offset.Normalized();
        _outward = velocity.Dot(down);
        _along = velocity - down * _outward;
    }

    /// <param name="maximumLength">Longest the tongue may be before he drags on the floor under the hook.</param>
    /// <param name="drop">Metres he may still be let down before his feet touch what is under him now.</param>
    public void Step(float delta, float maximumLength, float drop, in Settings settings)
    {
        Seconds += delta;
        float step = delta / Substeps;
        for (int i = 0; i < Substeps; i++)
        {
            float before = Offset.Y;
            Advance(step, Mathf.Max(maximumLength, MinimumLength), drop, settings);
            drop -= before - Offset.Y;
        }
    }

    private void Advance(float step, float maximumLength, float drop, in Settings settings)
    {
        float length = Offset.Length();
        Vector3 outward = Offset / length;

        if (_catching)
            _catching = BendIntoArc(outward, step, settings.CatchTime);
        else
            _outward *= Mathf.Exp(-step / Mathf.Max(settings.CatchTime, 0.001f));

        Vector3 gravity = Vector3.Down * settings.Gravity;
        gravity -= outward * gravity.Dot(outward);
        float before = _along.Length();
        if (!_catching || _along.Y < 0f)
            _along += gravity * step;
        _along = _along.LimitLength(Mathf.Max(before, settings.MaximumSpeed));

        float angle = outward.AngleTo(Vector3.Down);
        float speed = _along.Length();
        if (_catching)
        {
            // Help and braking wait until he is on the arc.
        }
        else if (angle < Mathf.DegToRad(BrakeFrom))
        {
            float wanted = SpeedAt(length, angle, settings);
            if (speed < wanted)
                _along = Direction(outward) * Mathf.Min(wanted, speed + settings.Assist * step);
        }
        else if (_along.Y > 0f)
        {
            float left = Mathf.Max(0.1f, length * (Mathf.DegToRad(settings.MaximumAngle) - angle));
            float extra = speed * speed / (2f * left) - gravity.Length();
            _along = _along.LimitLength(Mathf.Max(0f, speed - Mathf.Max(0f, extra) * step));
        }
        if (!_catching)
            Flatten(outward, step, settings);

        // Too long or too short, the tongue eases to a length that works. This never costs him speed.
        if (length >= Mathf.Min(settings.Length, maximumLength) - 0.05f)
            _lettingOut = false;
        float shortest = !_lettingOut ? 0f : Mathf.Min(settings.Length, length + Mathf.Max(0f, drop) / Mathf.Max(0.2f, -outward.Y));
        shortest = Mathf.Min(Mathf.Max(shortest, MinimumLength), maximumLength);
        float change = Mathf.Clamp(length, shortest, maximumLength) - length;
        change = Mathf.Clamp(change * 8f, -settings.TuckSpeed, settings.LetOutSpeed);
        Vector3 next = (Offset + _along * step).Normalized();
        speed = _along.Length();
        // Coming down on a lengthening tongue turns into swing speed, like any fall.
        float fallen = Mathf.Max(0f, change) * step * Mathf.Max(0f, -outward.Y);
        speed = Mathf.Max(speed, Mathf.Min(settings.MaximumSpeed, Mathf.Sqrt(speed * speed + 2f * settings.Gravity * fallen)));
        _along -= next * _along.Dot(next);
        _along = _along.Normalized() * speed;
        Offset = next * Mathf.Max(0.1f, length + (_outward + change) * step);
    }

    // Turns his whole flight onto the arc, always the way he was heading, and keeps all of his speed.
    // Without the heading, a leap up at the next hook would throw him backward. Returns true while it is still turning.
    private bool BendIntoArc(Vector3 outward, float step, float catchTime)
    {
        Vector3 velocity = Velocity;
        Vector3 forward = Heading - outward * Heading.Dot(outward);
        float speed = velocity.Length();
        if (speed < 0.1f || forward.LengthSquared() < 0.0001f)
            return false;
        Vector3 way = velocity / speed;
        forward = forward.Normalized();
        float angle = way.AngleTo(forward);
        if (angle < 0.05f)
            return false;
        Vector3 axis = way.Cross(forward);
        if (axis.LengthSquared() < 1e-6f)
            return false;
        way = way.Rotated(axis.Normalized(), angle * (1f - Mathf.Exp(-step / Mathf.Max(catchTime, 0.001f))));
        SetVelocity(way * speed);
        return true;
    }

    // The way he is going, or the way he set out if he is not moving.
    private Vector3 Direction(Vector3 outward)
    {
        if (_along.LengthSquared() > 1e-6f)
            return _along.Normalized();
        Vector3 way = Heading - outward * Heading.Dot(outward);
        return way.LengthSquared() > 0.0001f ? way.Normalized() : Vector3.Up;
    }

    /// <summary>Speed at this angle of a swing that turns back at the rest angle.</summary>
    private static float SpeedAt(float length, float angle, in Settings settings) => Mathf.Sqrt(Mathf.Max(0f,
        2f * settings.Gravity * length * (Mathf.Cos(angle) - Mathf.Cos(Mathf.DegToRad(settings.RestAngle)))));

    private void Flatten(Vector3 outward, float step, in Settings settings)
    {
        Vector3 side = Vector3.Up.Cross(Heading);
        side -= outward * side.Dot(outward);
        if (side.LengthSquared() < 0.01f)
            return;
        side = side.Normalized();
        float wobble = _along.Dot(side), speed = _along.Length();
        Vector3 main = _along - side * wobble;
        wobble *= Mathf.Exp(-Mathf.Max(0f, settings.Straighten) * step);
        if (main.Length() > Mathf.Abs(wobble))
            main = main.Normalized() * Mathf.Sqrt(Mathf.Max(0f, speed * speed - wobble * wobble));
        _along = main + side * wobble;
    }

    /// <summary>The speed he flies off with: all of it, with a small hop so letting go early or late is fair.</summary>
    public static Vector3 LetGo(Vector3 velocity, float lift, float minimumRise) =>
        velocity with { Y = Mathf.Max(velocity.Y + Mathf.Max(0f, lift), minimumRise) };
}
