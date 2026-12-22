/// <summary>
/// Picks the frog's expression from what he is doing. Independent of scene nodes and clips.
/// The face library and what each face suits are described in Docs/FrogHero.md.
/// </summary>
public sealed class FaceChoice
{
    public enum Face
    {
        Neutral, LookAround, Yawn, Sleepy, BigGrin, Determined, Wheee, Worried, Blink, Surprised, Strain, Gulp
    }

    /// <param name="Shooting">Tongue on its way out.</param>
    /// <param name="Pulling">Tongue stuck and hauling him in.</param>
    /// <param name="TongueHome">Tongue back in the mouth.</param>
    /// <param name="Resting">Standing still with no input.</param>
    /// <param name="Dancing">The idle flourish is playing.</param>
    /// <param name="LongJump">In the air from a long jump.</param>
    public readonly record struct Situation(PlayerController.PlayerAnimationState Body,
        bool Shooting, bool Pulling, bool TongueHome, bool OnLedge, bool WallSliding,
        bool Resting, bool Dancing, bool LongJump);

    /// <param name="LongDrop">Seconds of falling before he worries.</param>
    /// <param name="SleepyDelay">Seconds of rest before he yawns and dozes. Zero turns it off.</param>
    public readonly record struct Settings(float LongDrop, float SleepyDelay);

    private const float Frame = 1f / 24f;

    private PlayerController.PlayerAnimationState _body;
    private Face _reaction;
    private float _reactionLeft;
    private float _fallen;
    private float _rested;
    private bool _pulled;

    public Face Current { get; private set; }
    /// <summary>Seconds into the current face's clip, already looped or held.</summary>
    public float Time { get; private set; }
    /// <summary>He has yawned and stays drowsy until something happens.</summary>
    public bool Asleep { get; private set; }

    public void Reset()
    {
        _reactionLeft = _fallen = _rested = Time = 0f;
        _pulled = Asleep = false;
        Current = _reaction = Face.Neutral;
    }

    public void Advance(in Situation now, float delta, in Settings settings)
    {
        bool falling = now.Body == PlayerController.PlayerAnimationState.Falling
            && !now.OnLedge && !now.WallSliding && !now.Pulling;
        _fallen = falling ? _fallen + delta : 0f;
        _rested = now.Resting ? _rested + delta : 0f;
        _reactionLeft -= delta;

        // Reactions play through once over whatever he does next, until something stronger cuts in.
        if (now.Body != _body)
        {
            if (now.Body == PlayerController.PlayerAnimationState.Landing && !Reacting(Face.Gulp))
                React(Face.Blink);
            else if (now.Body == PlayerController.PlayerAnimationState.TurnaroundSkid)
                React(Face.Surprised);
            else if (Reacting(Face.Surprised) && now.Body is PlayerController.PlayerAnimationState.JumpStart
                or PlayerController.PlayerAnimationState.SideSomersault or PlayerController.PlayerAnimationState.Falling)
                _reactionLeft = 0f;
        }
        _body = now.Body;

        _pulled |= now.Pulling;
        if (_pulled && now.TongueHome)
        {
            _pulled = false;
            React(Face.Gulp);
        }

        if (!now.Resting || settings.SleepyDelay <= 0f)
            Asleep = false;
        else if (!Asleep && !now.Dancing && _rested >= settings.SleepyDelay)
        {
            Asleep = true;
            React(Face.Yawn);
        }
        if (!Asleep && Reacting(Face.Yawn))
            _reactionLeft = 0f;

        if (now.Shooting || now.Pulling)
            _reactionLeft = 0f;
        Show(_reactionLeft > 0f ? _reaction : Steady(now, settings), delta);
    }

    private Face Steady(in Situation now, in Settings settings)
    {
        if (now.Pulling || now.OnLedge)
            return Face.Strain;
        if (now.Shooting)
            return Face.Determined;
        if (now.WallSliding)
            return Face.Worried;
        switch (now.Body)
        {
            case PlayerController.PlayerAnimationState.Flourish:
                return Face.BigGrin;
            case PlayerController.PlayerAnimationState.JumpRise:
            case PlayerController.PlayerAnimationState.SideSomersault:
                return Face.Wheee;
            case PlayerController.PlayerAnimationState.Falling:
                return _fallen >= settings.LongDrop ? Face.Worried : now.LongJump ? Face.BigGrin : Face.Neutral;
            case PlayerController.PlayerAnimationState.Landing:
                return Face.Neutral;
            case PlayerController.PlayerAnimationState.Locomotion when now.Resting:
                return Asleep ? Face.Sleepy : Face.LookAround;
            default:
                return Face.Determined;
        }
    }

    private bool Reacting(Face face) => _reactionLeft > 0f && _reaction == face;

    private void React(Face face)
    {
        _reaction = face;
        (float from, float to) = Span(face);
        _reactionLeft = to - from;
        // Play it again from the start, even straight after itself.
        if (Current == face)
            Time = from;
    }

    private void Show(Face face, float delta)
    {
        (float from, float to) = Span(face);
        if (face != Current)
        {
            Current = face;
            Time = from;
            return;
        }
        Time += delta;
        if (Time < to)
            return;
        bool once = face is Face.Blink or Face.Surprised or Face.Gulp or Face.Yawn;
        Time = once || to <= from ? to : from + (Time - from) % (to - from);
    }

    /// <summary>The part of each clip that plays. Held faces skip their slow start, because the fade eases them in.</summary>
    public static (float From, float To) Span(Face face)
    {
        (int from, int to) = face switch
        {
            Face.LookAround or Face.Sleepy => (0, 120),
            Face.Yawn => (0, 74),
            Face.BigGrin => (14, 58),
            Face.Determined => (10, 46),
            Face.Wheee => (0, 16),
            Face.Worried => (0, 22),
            Face.Blink => (0, 8),
            Face.Surprised => (5, 36),
            Face.Strain => (0, 24),
            Face.Gulp => (0, 30),
            _ => (0, 0)
        };
        return (from * Frame, to * Frame);
    }
}
