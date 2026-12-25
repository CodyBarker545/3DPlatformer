using Godot;

/// <summary>F11 or Alt+Enter switches between fullscreen and a window, in every level. The game remembers the choice.</summary>
public partial class GameWindow : Node
{
    private const string SavePath = "user://window.cfg";

    /// <summary>False where there is no window of our own: checks without a screen, or play inside the Godot editor.</summary>
    public static bool CanSwitch => DisplayServer.GetName() != "headless" && !Engine.IsEmbeddedInEditor();

    public static bool IsFullscreen => DisplayServer.WindowGetMode() is DisplayServer.WindowMode.Fullscreen or DisplayServer.WindowMode.ExclusiveFullscreen;

    public override void _Ready()
    {
        ProcessMode = ProcessModeEnum.Always; // Also while the game is paused.
        // Tools that take pictures and measure set their own window size.
        foreach (string argument in OS.GetCmdlineArgs())
            if (argument is "--script" or "-s" or "--fullscreen" or "-f" or "--windowed" or "-w")
                return;
        using var saved = new ConfigFile();
        if (CanSwitch && saved.Load(SavePath) == Error.Ok && saved.GetValue("window", "fullscreen", false).AsBool())
            DisplayServer.WindowSetMode(DisplayServer.WindowMode.Fullscreen);
    }

    public override void _Input(InputEvent @event)
    {
        if (@event is not InputEventKey { Pressed: true, Echo: false } key
            || key.PhysicalKeycode != Key.F11 && !(key.PhysicalKeycode == Key.Enter && key.AltPressed))
            return;
        Switch();
        GetViewport().SetInputAsHandled();
    }

    public void Switch()
    {
        if (Engine.IsEmbeddedInEditor())
        {
            OpenOwnWindow();
            return;
        }
        if (!CanSwitch)
            return;
        bool full = !IsFullscreen;
        DisplayServer.WindowSetMode(full ? DisplayServer.WindowMode.Fullscreen : DisplayServer.WindowMode.Windowed);
        using var saved = new ConfigFile();
        saved.SetValue("window", "fullscreen", full);
        saved.Save(SavePath);
    }

    /// <summary>
    /// The editor holds its game window and it can't go fullscreen. So start this level again
    /// in a fullscreen window of its own and close the one in the editor. Returns the new process id, or -1.
    /// </summary>
    public int OpenOwnWindow()
    {
        string level = GetTree().CurrentScene?.SceneFilePath ?? "";
        if (level == "")
            return -1;
        int id = OS.CreateProcess(OS.GetExecutablePath(),
            ["--path", ProjectSettings.GlobalizePath("res://"), "--fullscreen", "--screen", DisplayServer.WindowGetCurrentScreen().ToString(), level]);
        if (id > 0)
            GetTree().Quit();
        else
            GD.PushWarning("Could not open the level in its own window.");
        return id;
    }
}
