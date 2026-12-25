using Godot;

/// <summary>
/// How a fall looks as it goes on. The first reach plays, then he paddles, then he panics more the further he drops.
/// Looks only, and independent of scene nodes. The clips are in Docs/FrogHero.md.
/// </summary>
public sealed class FallPose
{
    // The first reach is done by here, and paddling has fully taken over a moment later.
    private const float ReachEnds = 0.34f, PaddleFull = 0.55f;

    private float _time;

    /// <summary>Metres since he last stood, rose or held on.</summary>
    public float Dropped { get; private set; }
    /// <summary>0 is the first reach, 1 is paddling.</summary>
    public float Paddle { get; private set; }
    /// <summary>0 is calm, 1 is flailing.</summary>
    public float Panic { get; private set; }

    public void Reset() => _time = Dropped = Paddle = Panic = 0f;

    /// <param name="verticalSpeed">Negative while he drops.</param>
    /// <param name="panicFrom">Metres before he starts to panic.</param>
    /// <param name="panicFull">Metres at which he has lost it.</param>
    public void Advance(bool falling, float verticalSpeed, float delta, float panicFrom, float panicFull)
    {
        if (!falling || verticalSpeed >= 0f)
        {
            Reset();
            return;
        }
        _time += delta;
        Dropped -= verticalSpeed * delta;
        Paddle = Mathf.SmoothStep(ReachEnds, PaddleFull, _time);
        Panic = Mathf.SmoothStep(panicFrom, Mathf.Max(panicFull, panicFrom + 0.1f), Dropped);
    }
}
