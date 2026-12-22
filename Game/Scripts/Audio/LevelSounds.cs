using Godot;

/// <summary>
/// The level's own sounds: the checkpoint squeeze-box and the harbour. It rides in the player scene
/// and reads the level around him, so level scenes need no change.
/// </summary>
public partial class LevelSounds : Node
{
    /// <summary>Every one-shot started, for checks and debugging.</summary>
    [Signal] public delegate void PlayedEventHandler(StringName sound);

    [Export(PropertyHint.Range, "-40,6,0.5")] public float CheckpointDb { get; set; } = -5f;
    [ExportGroup("Harbour Ambience")]
    /// <summary>Levels that get water and wind, matched against part of the scene's file name.</summary>
    [Export] public string[] AmbienceLevels { get; set; } = ["WharfLevel"];
    [Export(PropertyHint.Range, "-40,6,0.5")] public float WaterDb { get; set; } = -10f;
    [Export(PropertyHint.Range, "-40,6,0.5")] public float WindDb { get; set; } = -14f;

    // A level can put him inside a checkpoint as it loads.
    private const float QuietStart = 0.5f;

    private AudioStreamPlayer _checkpoint;
    private Playground _level;
    private string _active;
    private float _time;

    public override void _Ready()
    {
        _checkpoint = new AudioStreamPlayer
        {
            Name = "Checkpoint", Stream = SoundBank.Takes("checkpoint", 1f), VolumeDb = CheckpointDb, Bus = SoundBank.Sfx
        };
        AddChild(_checkpoint);
        Node level = GetParent().GetParent();
        _level = level as Playground;
        string file = level?.SceneFilePath.GetFile() ?? "";
        foreach (string name in AmbienceLevels)
        {
            if (!file.Contains(name))
                continue;
            AddLoop("wharf_water", WaterDb);
            AddLoop("wharf_wind", WindDb);
            break;
        }
    }

    private void AddLoop(string name, float volumeDb)
    {
        var player = new AudioStreamPlayer
        {
            Name = name, Stream = SoundBank.Loop(name), VolumeDb = volumeDb, Bus = SoundBank.Ambience, Autoplay = true
        };
        AddChild(player);
    }

    public override void _PhysicsProcess(double delta)
    {
        if (_level == null)
            return;
        _time += (float)delta;
        if (_level.ActiveCheckpoint == _active)
            return;
        _active = _level.ActiveCheckpoint;
        if (_time < QuietStart)
            return;
        _checkpoint.Play();
        EmitSignal(SignalName.Played, new StringName("checkpoint"));
    }
}
