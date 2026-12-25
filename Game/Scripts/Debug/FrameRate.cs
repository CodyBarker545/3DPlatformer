using System.Collections.Generic;
using Godot;

/// <summary>
/// Frame rate in the bottom right of every level, in debug builds. The target is 60. "low" is the slowest single
/// frame of the last two seconds, which is what a stutter feels like. F3 hides it.
/// </summary>
public partial class FrameRate : CanvasLayer
{
    public const float Target = 60f;
    private const double Span = 2.0, Refresh = 0.25;

    private static readonly Color Good = new("7ee06a"), Close = new("ffd34d"), Bad = new("ff5a4d");

    /// <summary>Frames per second over the last two seconds.</summary>
    public float Average { get; private set; }

    /// <summary>The slowest frame of the last two seconds, as frames per second.</summary>
    public float Low { get; private set; }

    private readonly Queue<double> _frames = new();
    private double _total;
    private double _untilRefresh;
    private ulong _last;
    private Label _fps;
    private Label _low;

    public override void _Ready()
    {
        if (!OS.IsDebugBuild())
        {
            QueueFree();
            return;
        }
        Name = "FrameRate";
        Layer = 90;
        ProcessMode = ProcessModeEnum.Always; // Also while the game is paused.
        var box = new VBoxContainer { MouseFilter = Control.MouseFilterEnum.Ignore };
        box.AddThemeConstantOverride("separation", -4);
        box.SetAnchorsAndOffsetsPreset(Control.LayoutPreset.BottomRight, Control.LayoutPresetMode.Minsize, 14);
        box.GrowHorizontal = Control.GrowDirection.Begin;
        box.GrowVertical = Control.GrowDirection.Begin;
        AddChild(box);
        _fps = AddLine(box, 26);
        _low = AddLine(box, 15);
        // Not in the pictures that tools take.
        foreach (string argument in OS.GetCmdlineArgs())
            if (argument is "--script" or "-s")
                Visible = false;
    }

    private static Label AddLine(Container box, int size)
    {
        var line = new Label { HorizontalAlignment = HorizontalAlignment.Right, MouseFilter = Control.MouseFilterEnum.Ignore };
        line.AddThemeFontSizeOverride("font_size", size);
        line.AddThemeConstantOverride("outline_size", 7);
        line.AddThemeColorOverride("font_outline_color", new Color("16131f"));
        box.AddChild(line);
        return line;
    }

    public override void _Input(InputEvent @event)
    {
        if (@event is InputEventKey { Pressed: true, Echo: false, PhysicalKeycode: Key.F3 })
            Visible = !Visible;
    }

    public override void _Process(double delta)
    {
        // The real clock. Godot's delta is smoothed and capped, which would hide the stutters.
        ulong now = Time.GetTicksUsec();
        double frame = (now - _last) / 1e6;
        bool first = _last == 0;
        _last = now;
        if (first)
            return;
        _frames.Enqueue(frame);
        _total += frame;
        while (_total > Span && _frames.Count > 1)
            _total -= _frames.Dequeue();
        _untilRefresh -= frame;
        if (_untilRefresh > 0.0)
            return;
        _untilRefresh = Refresh;
        double slowest = 0.0;
        foreach (double one in _frames)
            slowest = Mathf.Max(slowest, one);
        Average = (float)(_frames.Count / _total);
        Low = (float)(1.0 / slowest);
        Write(_fps, $"{Average:0} FPS", Average, 0.97f, 0.8f);
        Write(_low, $"low {Low:0}", Low, 0.75f, 0.5f); // Under half is two frames missed in a row.
    }

    private static void Write(Label line, string text, float rate, float good, float close)
    {
        line.Text = text;
        line.AddThemeColorOverride("font_color", rate >= Target * good ? Good : rate >= Target * close ? Close : Bad);
    }
}
