using Godot;

/// <summary>Loads the WAVs made by Tools/make_sfx.py: numbered takes of one-shots, and loops.</summary>
public static class SoundBank
{
    public const string Folder = "res://Assets/Audio/Sfx/";
    public static readonly StringName Sfx = "Sfx";
    public static readonly StringName Ambience = "Ambience";

    /// <summary>All takes of a sound as one stream that avoids repeats and varies the pitch.</summary>
    /// <param name="pitchRange">Highest pitch multiplier; 1.08 means up to about 8% either way.</param>
    public static AudioStreamRandomizer Takes(string name, float pitchRange)
    {
        var stream = new AudioStreamRandomizer
        {
            RandomPitch = Mathf.Max(1f, pitchRange),
            RandomVolumeOffsetDb = 1.5f
        };
        for (int take = 1; ResourceLoader.Exists($"{Folder}{name}_{take}.wav"); take++)
            stream.AddStream(-1, GD.Load<AudioStream>($"{Folder}{name}_{take}.wav"));
        if (stream.StreamsCount == 0)
            GD.PushWarning($"No sound files for '{name}' in {Folder}");
        return stream;
    }

    public static AudioStream Loop(string name)
    {
        var stream = GD.Load<AudioStreamWav>($"{Folder}{name}_loop.wav");
        stream.LoopMode = AudioStreamWav.LoopModeEnum.Forward;
        stream.LoopBegin = 0;
        stream.LoopEnd = Mathf.RoundToInt(stream.GetLength() * stream.MixRate);
        return stream;
    }

    /// <summary>Fades a loop toward a level, stopping it when it has gone silent.</summary>
    public static void Fade(AudioStreamPlayer player, bool wanted, float volumeDb, float delta, float seconds = 0.06f)
    {
        float level = player.Playing ? Mathf.DbToLinear(player.VolumeDb) : 0f;
        float full = Mathf.DbToLinear(volumeDb);
        level = Mathf.MoveToward(level, wanted ? full : 0f, full * delta / Mathf.Max(seconds, 0.001f));
        if (level <= 0.0001f)
        {
            player.Stop();
            return;
        }
        player.VolumeDb = Mathf.LinearToDb(level);
        if (!player.Playing)
            player.Play();
    }
}
