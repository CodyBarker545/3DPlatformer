using Godot;

/// <summary>The spoon tick when its mote is collected. Motes picked up in quick succession climb in pitch.</summary>
public partial class MoteSound : AudioStreamPlayer3D
{
    /// <summary>Seconds in which the next mote still counts as part of a chain.</summary>
    [Export(PropertyHint.Range, "0,20,0.5")] public float ChainTime { get; set; } = 4f;
    [Export(PropertyHint.Range, "0,0.2,0.005")] public float ChainPitchStep { get; set; } = 0.06f;
    [Export(PropertyHint.Range, "1,1.5,0.01")] public float PitchRange { get; set; } = 1.01f;

    private static ulong _lastFrame;
    private static int _chain;

    public override void _Ready()
    {
        Stream = SoundBank.Takes("mote", PitchRange);
        Bus = SoundBank.Sfx;
        GetParent<ExplorationMarker>().Collected += () =>
        {
            ulong frame = Engine.GetPhysicsFrames();
            _chain = frame - _lastFrame <= (ulong)(ChainTime * Engine.PhysicsTicksPerSecond) ? Mathf.Min(_chain + 1, 8) : 0;
            _lastFrame = frame;
            PitchScale = 1f + _chain * ChainPitchStep;
            Play();
        };
    }
}
