using System.Collections.Generic;
using System.Linq;
using Godot;

/// <summary>
/// Debug menu for trying movement values while playing. F1 opens it, a click on the game returns to play
/// with it still open, and Esc frees the mouse. It lists every exported number on the player, tongue and
/// camera, so a new export appears here by itself. It never changes project files.
/// </summary>
public partial class MovementTuningMenu : CanvasLayer
{
    private const float AimTime = 0.5f;
    private const float BodyLength = 1.5f;
    private static readonly float[] TongueLengths = [0.5f, 1f, 2f, 3f, 5f];
    private static readonly HashSet<string> HiddenGroups = ["Idle"];
    // Keeps changes when a level reloads. Cleared when the game closes.
    private static readonly Dictionary<string, double> SessionChanges = [];

    private sealed record Row(string Key, GodotObject Target, StringName Property, double Default,
        HSlider Slider, Button Reset);

    public string SavePath { get; set; } = "user://movement_tuning.json";

    private readonly List<Row> _rows = [];
    private PlayerController _player;
    private TongueGrapple _tongue;
    private Control _panel;
    private Label _reach;
    private Label _status;
    private bool _reachChanged;

    /// <summary>True while a number box has the keyboard, so typing does not also move the frog.</summary>
    public static bool IsTyping { get; private set; }

    public override void _Ready()
    {
        Name = "MovementTuningMenu";
        Layer = 100;
        _player = GetParent<PlayerController>();
        _tongue = _player.GetNode<TongueGrapple>("TongueGrapple");
        Build();
        foreach (Row row in _rows)
            if (SessionChanges.TryGetValue(row.Key, out double value))
                Set(row, value);
        Refresh();
        Visible = false;
    }

    public override void _ExitTree() => IsTyping = false;

    public override void _Process(double delta)
    {
        IsTyping = Visible && GetViewport().GuiGetFocusOwner() is LineEdit;
        // Dash distances take many predictions, so work them out once a frame at most.
        if (_reachChanged && Visible)
            UpdateReach();
    }

    public override void _Input(InputEvent @event)
    {
        if (@event is InputEventKey { Pressed: true, Echo: false } key
            && (key.PhysicalKeycode == Key.F1 || key.Keycode == Key.F1))
        {
            Visible = !Visible;
            ReleaseFocus();
            Input.MouseMode = Visible ? Input.MouseModeEnum.Visible : Input.MouseModeEnum.Captured;
            GetViewport().SetInputAsHandled();
        }
        else if (Visible && @event is InputEventMouseButton { Pressed: true } click
            && GetViewport().GuiGetFocusOwner() is LineEdit box && !box.GetGlobalRect().HasPoint(click.Position))
            ReleaseFocus();
    }

    private void ReleaseFocus() => GetViewport().GuiReleaseFocus();

    private void Build()
    {
        _panel = new PanelContainer { Name = "Panel", CustomMinimumSize = new Vector2(430f, 0f) };
        _panel.SetAnchorsPreset(Control.LayoutPreset.LeftWide);
        _panel.AddThemeStyleboxOverride("panel", new StyleBoxFlat
        {
            BgColor = new Color(0.07f, 0.09f, 0.12f, 0.94f),
            ContentMarginLeft = 12f, ContentMarginRight = 12f, ContentMarginTop = 8f, ContentMarginBottom = 8f
        });
        AddChild(_panel);
        var column = new VBoxContainer();
        _panel.AddChild(column);
        column.AddChild(new Label { Text = "Movement tuning   F1 close   Click game to play   Esc mouse" });
        _reach = new Label { Name = "Reach" };
        _reach.AddThemeFontSizeOverride("font_size", 13);
        column.AddChild(_reach);

        var buttons = new HBoxContainer();
        column.AddChild(buttons);
        AddButton(buttons, "Reset all", ResetAll);
        AddButton(buttons, "Save", Save);
        AddButton(buttons, "Load saved", Load);
        AddButton(buttons, "Copy changes", CopyChanges);
        column.AddChild(new Label { Text = $"Tongue length, in frogs ({BodyLength:0.0} m each)" });
        var lengths = new HBoxContainer { Name = "TongueLengths" };
        column.AddChild(lengths);
        _status = new Label { Name = "Status" };
        column.AddChild(_status);

        var scroll = new ScrollContainer
        {
            SizeFlagsVertical = Control.SizeFlags.ExpandFill,
            HorizontalScrollMode = ScrollContainer.ScrollMode.Disabled
        };
        column.AddChild(scroll);
        var list = new VBoxContainer { SizeFlagsHorizontal = Control.SizeFlags.ExpandFill };
        scroll.AddChild(list);
        AddRows(list, _tongue, "Tongue", "Tongue");
        Row range = _rows.Find(row => row.Key == "Tongue/Range");
        foreach (float length in TongueLengths)
            AddButton(lengths, $"{length:0.#}x", () => SetTongueLength(range, length * BodyLength));
        AddButton(lengths, $"Now {range.Default:0.#} m", () => SetTongueLength(range, range.Default));
        AddRows(list, _player, "Player", "Running, Jumping and Sliding");
        AddRows(list, _player.GetNode("CameraPivot/SpringArm3D"), "Camera", "Camera");
    }

    private void SetTongueLength(Row range, double metres)
    {
        Set(range, metres);
        _status.Text = $"Tongue is now {metres:0.##} m";
    }

    private static void AddButton(Container parent, string text, System.Action action)
    {
        var button = new Button { Text = text, FocusMode = Control.FocusModeEnum.None };
        button.Pressed += action;
        parent.AddChild(button);
    }

    private void AddRows(Container list, GodotObject target, string owner, string firstGroup)
    {
        string group = firstGroup;
        string shownGroup = null;
        foreach (Godot.Collections.Dictionary property in target.GetPropertyList())
        {
            var usage = (PropertyUsageFlags)property["usage"].AsInt64();
            string name = property["name"].AsString();
            // Each class starts a category, which ends the previous class's group.
            if (usage.HasFlag(PropertyUsageFlags.Category))
                group = firstGroup;
            else if (usage.HasFlag(PropertyUsageFlags.Group))
                group = name.Length > 0 ? name : firstGroup;
            if (!usage.HasFlag(PropertyUsageFlags.ScriptVariable) || !usage.HasFlag(PropertyUsageFlags.Editor)
                || property["type"].As<Variant.Type>() != Variant.Type.Float || HiddenGroups.Contains(group))
                continue;
            if (group != shownGroup)
            {
                var heading = new Label { Text = group };
                heading.AddThemeColorOverride("font_color", new Color(1f, 0.8f, 0.3f));
                list.AddChild(heading);
                shownGroup = group;
            }
            AddRow(list, target, owner, name, property["hint_string"].AsString());
        }
    }

    private void AddRow(Container list, GodotObject target, string owner, string name, string hint)
    {
        double initial = target.Get(name).AsDouble();
        // Exports without a range get one around their starting value.
        double minimum = initial < 0 ? initial * 3 : 0;
        double maximum = initial < 0 ? 0 : System.Math.Max(1, System.Math.Ceiling(initial * 3));
        double step = System.Math.Abs(initial) < 1 ? 0.01 : 0.1;
        string[] range = hint.Split(',');
        if (range.Length >= 2 && range[0].IsValidFloat() && range[1].IsValidFloat())
        {
            minimum = range[0].ToFloat();
            maximum = range[1].ToFloat();
            if (range.Length > 2 && range[2].IsValidFloat())
                step = System.Math.Round(range[2].ToFloat(), 4);
        }

        var line = new HBoxContainer { Name = $"{owner}_{name}" };
        list.AddChild(line);
        line.AddChild(new Label
        {
            Text = name.Capitalize(), CustomMinimumSize = new Vector2(165f, 0f), ClipText = true,
            TooltipText = name, MouseFilter = Control.MouseFilterEnum.Pass
        });
        var slider = new HSlider
        {
            Name = "Slider", MinValue = minimum, MaxValue = maximum, Step = step, Scrollable = false,
            AllowGreater = true, FocusMode = Control.FocusModeEnum.None,
            SizeFlagsHorizontal = Control.SizeFlags.ExpandFill, SizeFlagsVertical = Control.SizeFlags.ShrinkCenter
        };
        line.AddChild(slider);
        slider.SetValueNoSignal(initial);
        var number = new SpinBox { Name = "Number", CustomMinimumSize = new Vector2(88f, 0f) };
        line.AddChild(number);
        slider.Share(number);
        number.GetLineEdit().TextSubmitted += _ => ReleaseFocus();
        var reset = new Button { Name = "Reset", Text = "Reset", FocusMode = Control.FocusModeEnum.None };
        line.AddChild(reset);

        var row = new Row($"{owner}/{name}", target, name, initial, slider, reset);
        _rows.Add(row);
        slider.ValueChanged += value =>
        {
            target.Set(name, value);
            if (IsChanged(row))
                SessionChanges[row.Key] = value;
            else
                SessionChanges.Remove(row.Key);
            Refresh();
        };
        reset.Pressed += () => ResetRow(row);
    }

    private static bool IsChanged(Row row) =>
        System.Math.Abs(row.Target.Get(row.Property).AsDouble() - row.Default) > row.Slider.Step * 0.01;

    private static void Set(Row row, double value) => row.Slider.Value = value;

    private static void ResetRow(Row row)
    {
        Set(row, row.Default);
        // The slider rounds to its step. Put back the exact starting value.
        row.Target.Set(row.Property, row.Default);
        row.Reset.Modulate = Colors.Transparent;
        SessionChanges.Remove(row.Key);
    }

    public void ResetAll()
    {
        foreach (Row row in _rows)
            ResetRow(row);
        Refresh();
        _status.Text = "All values reset";
    }

    public void Save()
    {
        var values = new Godot.Collections.Dictionary();
        foreach (Row row in _rows.Where(IsChanged))
            values[row.Key] = row.Slider.Value;
        using FileAccess file = FileAccess.Open(SavePath, FileAccess.ModeFlags.Write);
        if (file == null)
        {
            _status.Text = $"Could not save: {FileAccess.GetOpenError()}";
            return;
        }
        file.StoreString(Json.Stringify(values, "  "));
        _status.Text = $"Saved {values.Count} changed values";
    }

    public void Load()
    {
        if (!FileAccess.FileExists(SavePath)
            || Json.ParseString(FileAccess.GetFileAsString(SavePath)) is not { VariantType: Variant.Type.Dictionary } saved)
        {
            _status.Text = "Nothing saved yet";
            return;
        }
        Godot.Collections.Dictionary values = saved.AsGodotDictionary();
        ResetAll();
        foreach (Row row in _rows)
            if (values.TryGetValue(row.Key, out Variant value))
                Set(row, value.AsDouble());
        _status.Text = $"Loaded {values.Count} changed values";
    }

    private void CopyChanges()
    {
        string text = string.Join("\n", _rows.Where(IsChanged)
            .Select(row => $"{row.Key}: {row.Default:0.###} -> {row.Slider.Value:0.###}"));
        DisplayServer.ClipboardSet(text);
        _status.Text = text.Length > 0 ? "Copied. Paste it to Claude to keep the values" : "Nothing changed";
    }

    private void Refresh()
    {
        foreach (Row row in _rows)
            row.Reset.Modulate = IsChanged(row) ? Colors.White : Colors.Transparent;
        _reachChanged = true;
    }

    private void UpdateReach()
    {
        _reachChanged = false;
        PlayerMovement.Settings settings = _player.MovementSettings;
        var kickValues = new MovementReach.WallKick(_player.WallJumpVerticalVelocity,
            _player.WallJumpHorizontalVelocity, _player.WallJumpControlLock);
        float fall = _player.MaximumFallSpeed;
        // The pull lets go after its timeout, so a slow pull shortens the useful reach.
        float pull = _tongue.PullSpeed * _tongue.PullTimeout;
        float range = Mathf.Min(_tongue.Range, pull);
        string Describe(string label, MovementReach.Launch launch)
        {
            MovementReach.Arc arc = MovementReach.Predict(launch, settings, kickValues, fall);
            float dash = MovementReach.BestDashDistance(launch, settings, kickValues, fall);
            float tongue = MovementReach.TongueReach(arc, AimTime, range);
            return $"{label}: {arc.Height:0.0} m up, {arc.Distance:0.0} m far, {dash:0.0} with dash, {tongue:0.0} with tongue";
        }
        _reach.Text = Describe("Jump", MovementReach.Launch.Jump) + "\n"
            + Describe("Long jump", MovementReach.Launch.LongJump) + "\n"
            + Describe("Wall kick", MovementReach.Launch.WallKick) + "\n"
            + (pull < _tongue.Range
                ? $"Tongue: the pull gives out after {pull:0.0} m, before its full range"
                : $"Tongue: farthest wall if fired {AimTime:0.0} s after launch");
    }
}
