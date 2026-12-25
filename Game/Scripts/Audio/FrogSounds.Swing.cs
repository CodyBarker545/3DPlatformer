using Godot;
using static PlayerMovement.MovementState;

/// <summary>
/// The sounds of swinging under a ring: the catch, the tongue letting out, the air and creaks while he swings,
/// and the leap off it. Catching ring after ring without coming down raises the catch's note.
/// </summary>
public partial class FrogSounds
{
    [ExportGroup("Swing")]
    [Export(PropertyHint.Range, "-40,6,0.5")] public float CatchDb { get; set; } = -3f;
    [Export(PropertyHint.Range, "-40,6,0.5")] public float TwangDb { get; set; } = -4f;
    [Export(PropertyHint.Range, "1,1.5,0.01")] public float CatchPitchRange { get; set; } = 1.06f;
    [Export(PropertyHint.Range, "-40,6,0.5")] public float StretchDb { get; set; } = -4f;
    /// <summary>Stretch pitch gained for each metre the tongue has let out.</summary>
    [Export(PropertyHint.Range, "0,0.4,0.01")] public float StretchPitchPerMetre { get; set; } = 0.12f;
    /// <summary>The air loop at SwingFullSpeed. It is silent at SwingQuietSpeed and below.</summary>
    [Export(PropertyHint.Range, "-40,6,0.5")] public float WhooshDb { get; set; } = -8f;
    [Export(PropertyHint.Range, "0,10,0.5")] public float SwingQuietSpeed { get; set; } = 2f;
    [Export(PropertyHint.Range, "8,25,0.5")] public float SwingFullSpeed { get; set; } = 16f;
    [Export(PropertyHint.Range, "0.3,1.5,0.01")] public float WhooshSlowPitch { get; set; } = 0.75f;
    [Export(PropertyHint.Range, "0.5,2,0.01")] public float WhooshFastPitch { get; set; } = 1.3f;
    [Export(PropertyHint.Range, "-40,6,0.5")] public float CreakDb { get; set; } = -5f;
    /// <summary>Seconds on one ring before the air and creaks start to sit back, so a long hang is easy on the ear.</summary>
    [Export(PropertyHint.Range, "0,60,0.5")] public float SwingSettleAfter { get; set; } = 6f;
    /// <summary>How far they sit back, over the four seconds after that.</summary>
    [Export(PropertyHint.Range, "-24,0,0.5")] public float SwingSettleDb { get; set; } = -7f;
    [Export(PropertyHint.Range, "-40,6,0.5")] public float ReleaseDb { get; set; } = -5f;
    [Export(PropertyHint.Range, "-40,6,0.5")] public float FlyDb { get; set; } = -5f;
    /// <summary>Leaving at this speed or slower gives the small release.</summary>
    [Export(PropertyHint.Range, "0,20,0.5")] public float SlowReleaseSpeed { get; set; } = 8f;
    /// <summary>Leaving at this speed or faster gives the biggest one.</summary>
    [Export(PropertyHint.Range, "10,30,0.5")] public float FastReleaseSpeed { get; set; } = 20f;

    // Semitones over the first catch: a major pentatonic, so any run of them is a tune. The last one holds.
    private static readonly int[] ChainNotes = [0, 2, 4, 7, 9, 12];
    private const float BodyMiddle = 0.9f; // Where the tongue holds him, as in the controller.
    private const float StretchAfter = 0.2f; // Metres. Less than this is only the tongue going tight.
    private const float StretchSpeed = 2.5f; // Metres a second of letting out that counts.
    private const float CreakAngle = 15f;

    private AudioStreamPlayer _stretch, _whoosh;
    private SwingHook _ring, _lastRing;
    private int _chain = -1; // Rings caught since he was last down, less one.
    private float _ringTime, _ringLength, _letOut, _angle, _creakWait;
    private bool _risingAngle;

    /// <summary>Which note the last catch played, 0 for the first of a chain.</summary>
    public int ChainStep => Mathf.Clamp(_chain, 0, ChainNotes.Length - 1);

    private void AddSwingSounds()
    {
        Add("swing_catch", CatchDb, CatchPitchRange);
        Add("swing_twang", TwangDb, 1f); // In tune: the chain sets its pitch.
        _shots["swing_twang"].MaxPolyphony = 1; // A new note must not bend the last one's tail.
        Add("swing_creak", CreakDb, 1.08f);
        Add("swing_release", ReleaseDb, 1.03f);
        Add("swing_fly", FlyDb, 1.05f);
        _stretch = AddLoop("swing_stretch");
        _whoosh = AddLoop("swing_whoosh");
    }

    private void PlayCatch(SwingHook hook)
    {
        // The same ring again keeps its note.
        if (hook != _lastRing || _chain < 0)
            _chain++;
        _lastRing = hook;
        _shots["swing_twang"].PitchScale = Mathf.Pow(2f, ChainNotes[ChainStep] / 12f);
        Play("swing_catch");
        Play("swing_twang");
    }

    private void PlayRelease()
    {
        float speed = _player.Velocity.Length();
        float big = Mathf.Clamp((speed - SlowReleaseSpeed) / Mathf.Max(1f, FastReleaseSpeed - SlowReleaseSpeed), 0f, 1f);
        AudioStreamPlayer boing = _shots["swing_release"], fly = _shots["swing_fly"];
        boing.VolumeDb = ReleaseDb - 5f * (1f - big);
        boing.PitchScale = Mathf.Lerp(1.15f, 0.92f, big);
        fly.VolumeDb = FlyDb - 16f * (1f - big);
        fly.PitchScale = Mathf.Lerp(0.85f, 1.15f, big);
        Play("swing_release");
        Play("swing_fly");
    }

    private void ResetSwingSounds()
    {
        _chain = -1;
        _lastRing = _ring = null;
        _stretch?.Stop();
        _whoosh?.Stop();
    }

    private void UpdateSwing(float delta, bool grounded, PlayerMovement.MovementState state)
    {
        SwingHook ring = _player.IsSwinging ? _tongue.Hook : null;
        // A shot from the ground drags him along it for a moment, so only coming down off the ring ends a chain.
        if (_tongue.Hook == null && (grounded || state is LedgeHang))
        {
            _chain = -1;
            _lastRing = null;
        }

        float speed = ring == null ? 0f : _player.SwingVelocity.Length();
        float angle = _player.SwingAngle;
        float length = ring == null ? 0f
            : (_player.GlobalPosition + Vector3.Up * BodyMiddle - ring.GlobalPosition).Length();
        if (ring != _ring)
        {
            _ring = ring;
            _ringTime = _letOut = _creakWait = 0f;
            _ringLength = length;
            _angle = angle;
            _risingAngle = false;
        }
        _ringTime += delta;
        _creakWait = Mathf.Max(0f, _creakWait - delta);

        float growth = length - _ringLength;
        _ringLength = length;
        bool stretching = false;
        if (ring != null && growth > StretchSpeed * delta)
        {
            _letOut += growth;
            stretching = _letOut >= StretchAfter;
        }
        if (stretching)
            _stretch.PitchScale = 0.8f + StretchPitchPerMetre * _letOut;
        float stretchDb = StretchDb + Mathf.LinearToDb(Mathf.Clamp(growth / delta / 10f, 0.4f, 1f));
        SoundBank.Fade(_stretch, stretching, stretchDb, delta, 0.04f);

        float settle = SwingSettleDb * Mathf.Clamp((_ringTime - SwingSettleAfter) / 4f, 0f, 1f);
        UpdateWhoosh(delta, ring != null, speed, settle);

        // The top of a swing: the angle stops growing.
        bool rising = angle > _angle + 0.02f;
        bool falling = angle < _angle - 0.02f;
        if (ring != null && falling && _risingAngle && angle > CreakAngle && _ringTime > 0.35f && _creakWait <= 0f)
        {
            _shots["swing_creak"].VolumeDb = CreakDb + settle + Mathf.LinearToDb(Mathf.Clamp(angle / 55f, 0.3f, 1f));
            Play("swing_creak");
            _creakWait = 0.5f;
        }
        if (rising || falling)
            _risingAngle = rising;
        _angle = angle;
    }

    // Loudness and pitch follow his speed, so it swells through the bottom and dies away at each turn.
    private void UpdateWhoosh(float delta, bool swinging, float speed, float settleDb)
    {
        float share = Mathf.Clamp((speed - SwingQuietSpeed) / Mathf.Max(1f, SwingFullSpeed - SwingQuietSpeed), 0f, 1f);
        float full = Mathf.DbToLinear(WhooshDb);
        float wanted = swinging ? full * Mathf.DbToLinear(settleDb) * Mathf.Pow(share, 1.5f) : 0f;
        float level = _whoosh.Playing ? Mathf.DbToLinear(_whoosh.VolumeDb) : 0f;
        level = Mathf.MoveToward(level, wanted, full * delta / (swinging ? 0.12f : 0.08f));
        if (level <= 0.001f)
        {
            _whoosh.Stop();
            return;
        }
        _whoosh.VolumeDb = Mathf.LinearToDb(level);
        _whoosh.PitchScale = Mathf.Lerp(WhooshSlowPitch, WhooshFastPitch, share);
        if (!_whoosh.Playing)
            _whoosh.Play();
    }
}
