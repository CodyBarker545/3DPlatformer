using Godot;

/// <summary>
/// How far the camera stands from the frog and how high, apart from the scene so it can be tested.
/// It moves in fast, waits a moment, and drifts back out slowly, so a post or a bump does not make it pump.
/// </summary>
public class CameraBoom
{
    /// <summary>Rates are per second: 1 / rate is about how long two thirds of the way takes.</summary>
    public readonly record struct Settings(float InRate, float OutRate, float OutDelay, float SlideRate);

    private const float SameDistance = 0.02f;
    private const float OutSpeed = 12f; // Metres a second at most, so a long way back does not start with a jerk.

    private float _wait;

    /// <summary>Metres from the frog, straight back along the player's view.</summary>
    public float Distance { get; private set; }
    /// <summary>Metres it is moved up to clear a floor, or down to clear a roof.</summary>
    public float Slide { get; private set; }

    public void Snap(float distance, float slide)
    {
        Distance = distance;
        Slide = slide;
        _wait = 0f;
    }

    /// <summary>turned is how much of the slide the player's own look up or down accounts for. That part is never delayed.</summary>
    public void Advance(float distance, float slide, float turned, float delta, Settings settings)
    {
        Slide = Mathf.MoveToward(Slide, slide, Mathf.Abs(turned));
        Slide = Mathf.Lerp(Slide, slide, Share(settings.SlideRate, delta));
        if (distance < Distance - SameDistance)
        {
            Distance = Mathf.Lerp(Distance, distance, Share(settings.InRate, delta));
            _wait = settings.OutDelay;
        }
        else if (_wait > 0f)
            _wait -= delta;
        else if (distance > Distance)
            Distance = distance - Distance < 0.005f ? distance
                : Distance + Mathf.Min((distance - Distance) * Share(settings.OutRate, delta), OutSpeed * delta);
    }

    /// <summary>Something solid is nearer than the eased place, so this cannot wait.</summary>
    public void Stop(float distance, float slide, float delay)
    {
        if (distance < Distance - SameDistance)
            _wait = delay;
        Distance = distance;
        Slide = slide;
    }

    /// <summary>Metres to rise when squeezed: nothing at from or further, the full lift right behind his head.</summary>
    public static float Rise(float distance, float from, float lift) =>
        from <= 0f ? 0f : lift * (1f - Mathf.SmoothStep(0f, 1f, Mathf.Clamp(distance / from, 0f, 1f)));

    /// <summary>True while the frog is inside the picture for a camera this far back and this far above him.</summary>
    public static bool InFrame(float back, float above, float pitch, float low, float high)
    {
        float off = Mathf.Atan2(-above, back) - pitch;
        return off >= -low && off <= high;
    }

    private static float Share(float rate, float delta) => 1f - Mathf.Exp(-rate * delta);
}
