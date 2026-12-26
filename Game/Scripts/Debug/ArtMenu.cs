using System;
using System.Collections.Generic;
using Godot;

/// <summary>
/// Debug menu for the style test. F2 opens it on the right; F1 is the movement menu on the left. Pick any look, sky and
/// shape directly. A click on the game returns to play with it still open. It never changes project files.
/// </summary>
public partial class ArtMenu : CanvasLayer
{
    [Export] public Key MenuKey { get; set; } = Key.F2;

    private readonly List<Button> _looks = [], _surfaces = [], _skies = [], _waters = [], _shapes = [];
    private readonly List<Action> _refresh = [];
    private static readonly string[] WaterTitles = ["The look's own water", "Painted", "Regular", "Regular and calm", "Clear and sunny"];
    private StyleSwitcher _style;
    private CrookedShapes _crooked;
    private FrogEffects _effects;
    private Label _status;
    private bool _restyle;

    public override void _Ready()
    {
        Layer = 100;
        _style = GetParent().GetNode<StyleSwitcher>("StyleSwitcher");
        _crooked = GetParent().GetNode<CrookedShapes>("CrookedShapes");
        _effects = GetParent().GetNode<FrogEffects>("FrogEffects");
        Build();
        var hint = new CanvasLayer { Layer = 5 };
        var label = new Label { Text = $"{MenuKey} art menu", AnchorTop = 1f, AnchorBottom = 1f, OffsetLeft = 18f, OffsetTop = -42f };
        label.AddThemeFontSizeOverride("font_size", 18);
        label.AddThemeConstantOverride("outline_size", 8);
        label.AddThemeColorOverride("font_outline_color", Colors.Black);
        hint.AddChild(label);
        AddChild(hint);
        Refresh();
        Visible = false;
    }

    public override void _Input(InputEvent @event)
    {
        if (@event is not InputEventKey { Pressed: true, Echo: false } key || key.PhysicalKeycode != MenuKey)
            return;
        Visible = !Visible;
        Input.MouseMode = Visible ? Input.MouseModeEnum.Visible : Input.MouseModeEnum.Captured;
        GetViewport().SetInputAsHandled();
    }

    // Dressing the whole level is too slow to do for every step of a dragged slider.
    public override void _Process(double delta)
    {
        if (!_restyle)
            return;
        _restyle = false;
        _style.Show(_style.Current);
        Refresh();
    }

    private void Build()
    {
        var panel = new PanelContainer { Name = "Panel", CustomMinimumSize = new Vector2(330f, 0f) };
        panel.SetAnchorsPreset(Control.LayoutPreset.RightWide);
        panel.GrowHorizontal = Control.GrowDirection.Begin;
        panel.AddThemeStyleboxOverride("panel", new StyleBoxFlat
        {
            BgColor = new Color(0.07f, 0.09f, 0.12f, 0.94f),
            ContentMarginLeft = 12f, ContentMarginRight = 12f, ContentMarginTop = 8f, ContentMarginBottom = 8f
        });
        AddChild(panel);
        var column = new VBoxContainer();
        panel.AddChild(column);
        column.AddChild(new Label { Text = $"Art menu   {MenuKey} close   Click game to play" });
        var buttons = new HBoxContainer();
        column.AddChild(buttons);
        AddButton(buttons, "Reset all", ResetAll);
        AddButton(buttons, "Copy settings", Copy);
        _status = new Label { Name = "Status" };
        _status.AddThemeFontSizeOverride("font_size", 13);
        column.AddChild(_status);
        var scroll = new ScrollContainer
        {
            SizeFlagsVertical = Control.SizeFlags.ExpandFill,
            HorizontalScrollMode = ScrollContainer.ScrollMode.Disabled
        };
        column.AddChild(scroll);
        var list = new VBoxContainer { SizeFlagsHorizontal = Control.SizeFlags.ExpandFill };
        scroll.AddChild(list);

        AddHeading(list, "Dust, splats and hit stars");
        var effects = new CheckButton { Name = "Effects", Text = "Effects", FocusMode = Control.FocusModeEnum.None };
        effects.Toggled += on => _effects.Enabled = on;
        _refresh.Add(() => effects.SetPressedNoSignal(_effects.Enabled));
        list.AddChild(effects);
        AddHeading(list, "Look");
        AddChoices(list, _looks, "Look", ["The game now", .. Array.ConvertAll(_style.Styles, style => style.Title)], _style.Show);
        AddSlider(list, "Color strength", 0.4, 1.4, 0.05, () => _style.Colors, value => { _style.Colors = (float)value; _restyle = true; });
        HSlider ink = AddSlider(list, "Comic ink", 0, 1, 0.05, () => _style.ComicInkNow, value => _style.DrawInk((float)value));
        _refresh.Add(() => ink.GetParent<Control>().Visible = _style.HasComicInk);
        foreach (var (name, title) in StyleSwitcher.ComicParts)
        {
            var part = new CheckButton { Name = title.ToPascalCase(), Text = title, FocusMode = Control.FocusModeEnum.None };
            part.Toggled += on => _style.SwitchPart(name, on);
            _refresh.Add(() => { part.Visible = _style.HasComicInk; part.SetPressedNoSignal(_style.PartIsOn(name)); });
            list.AddChild(part);
        }
        var surface = new HBoxContainer { Name = "Surface" };
        list.AddChild(surface);
        surface.AddChild(new Label { Text = "Surface" });
        AddChoices(surface, _surfaces, "Surface", StyleSwitcher.Surfaces, _style.ShowSurface);
        _refresh.Add(() =>
        {
            surface.Visible = _style.HasComicInk;
            for (int i = 0; i < _surfaces.Count; i++)
                _surfaces[i].SetPressedNoSignal(i == _style.Surface);
        });
        AddHeading(list, "Sky");
        AddChoices(list, _skies, "Sky", ["The look's own sky", .. Array.ConvertAll(_style.Skies, sky => sky.Title)], _style.ShowSky);
        AddHeading(list, "Water");
        AddChoices(list, _waters, "Water", WaterTitles, _style.ShowWater);
        AddHeading(list, "Shapes");
        AddChoices(list, _shapes, "Shape", ["Straight", .. Array.ConvertAll(_crooked.Titles, title => title.Capitalize())], _crooked.Show);
        AddSlider(list, "Crooked amount", 0, 1.5, 0.05, () => _crooked.Amount, value => _crooked.Bend((float)value));
        AddHeading(list, "Frog and robots");
        AddSlider(list, "Frog outline", 0, 6, 0.1, () => _style.FrogLineNow, value => { _style.FrogLine = (float)value; _restyle = true; });
        AddSlider(list, "Robot outline", 0, 6, 0.1, () => _style.RobotLineNow, value => { _style.RobotLine = (float)value; _restyle = true; });
        AddSlider(list, "Frog skin color", 0, 1.2, 0.02, () => _style.SkinColorNow, value => { _style.SkinColor = (float)value; _restyle = true; });
        var bright = new CheckButton { Name = "OldColors", Text = "His old bright colors", FocusMode = Control.FocusModeEnum.None };
        bright.Toggled += on => { _style.OldFrogColors = on; _restyle = true; };
        _refresh.Add(() => bright.SetPressedNoSignal(_style.OldFrogColors));
        list.AddChild(bright);
    }

    private static void AddHeading(Container list, string text)
    {
        var heading = new Label { Text = text };
        heading.AddThemeColorOverride("font_color", new Color(1f, 0.8f, 0.3f));
        list.AddChild(heading);
    }

    private static Button AddButton(Container parent, string text, Action action)
    {
        var button = new Button { Text = text, FocusMode = Control.FocusModeEnum.None };
        button.Pressed += action;
        parent.AddChild(button);
        return button;
    }

    private void AddChoices(Container list, List<Button> made, string name, string[] titles, Action<int> pick)
    {
        for (int i = 0; i < titles.Length; i++)
        {
            int index = i;
            Button button = AddButton(list, titles[i], () => { pick(index); Refresh(); });
            button.Name = $"{name}{i}";
            button.ToggleMode = true;
            foreach (string state in new[] { "font_pressed_color", "font_hover_pressed_color" })
                button.AddThemeColorOverride(state, new Color(1f, 0.8f, 0.3f));
            button.Alignment = HorizontalAlignment.Left;
            made.Add(button);
        }
    }

    private HSlider AddSlider(Container list, string text, double least, double most, double step, Func<double> now, Action<double> set)
    {
        var line = new HBoxContainer();
        list.AddChild(line);
        line.AddChild(new Label { Text = text, CustomMinimumSize = new Vector2(130f, 0f) });
        var slider = new HSlider
        {
            Name = text.ToPascalCase(), MinValue = least, MaxValue = most, Step = step, Scrollable = false,
            FocusMode = Control.FocusModeEnum.None,
            SizeFlagsHorizontal = Control.SizeFlags.ExpandFill, SizeFlagsVertical = Control.SizeFlags.ShrinkCenter
        };
        line.AddChild(slider);
        var number = new Label { CustomMinimumSize = new Vector2(40f, 0f), HorizontalAlignment = HorizontalAlignment.Right };
        line.AddChild(number);
        bool dragging = false;
        slider.DragStarted += () => dragging = true;
        slider.DragEnded += _ => { dragging = false; set(slider.Value); Refresh(); };
        slider.ValueChanged += value =>
        {
            number.Text = value.ToString("0.0#");
            if (!dragging)
                set(value);
        };
        _refresh.Add(() => { slider.SetValueNoSignal(now()); number.Text = now().ToString("0.0#"); });
        return slider;
    }

    private void Refresh()
    {
        for (int i = 0; i < _looks.Count; i++)
            _looks[i].SetPressedNoSignal(i == _style.Current);
        for (int i = 0; i < _skies.Count; i++)
            _skies[i].SetPressedNoSignal(i == _style.CurrentSky);
        for (int i = 0; i < _waters.Count; i++)
            _waters[i].SetPressedNoSignal(i == _style.Water);
        for (int i = 0; i < _shapes.Count; i++)
            _shapes[i].SetPressedNoSignal(Mathf.IsEqualApprox(_crooked.Amount, i == 0 ? 0f : _crooked.Amounts[i - 1]));
        foreach (Action refresh in _refresh)
            refresh();
    }

    public void ResetAll()
    {
        _style.FrogLine = _style.RobotLine = _style.SkinColor = null;
        _style.OldFrogColors = false;
        _style.Colors = 1f;
        _style.CurrentSky = 0;
        _style.DrawInk(null);
        foreach (var (name, _) in StyleSwitcher.ComicParts)
            _style.SwitchPart(name, true);
        _style.ShowSurface(0);
        _style.Show(0);
        _style.ShowWater(0);
        _crooked.Bend(_crooked.StartAmount);
        _effects.Enabled = true;
        Refresh();
        _status.Text = "Everything is back to the game now";
    }

    /// <summary>Every choice in words, as Copy settings gives them.</summary>
    public string Describe() => $"Look: {_looks[_style.Current].Text}\nColor strength: {_style.Colors:0.0#}\n{(_style.HasComicInk ? $"Comic ink: {_style.ComicInkNow:0.0#}\n{Parts()}Surface: {StyleSwitcher.Surfaces[_style.Surface]}\n" : "")}Sky: {_skies[_style.CurrentSky].Text}\n"
        + $"Water: {WaterTitles[_style.Water]}\nCrooked: {_crooked.Amount:0.0#}\nFrog outline: {_style.FrogLineNow:0.0#}\nRobot outline: {_style.RobotLineNow:0.0#}\n"
        + $"Frog skin color: {_style.SkinColorNow:0.0#}\nOld bright colors: {(_style.OldFrogColors ? "yes" : "no")}\n"
        + $"Effects: {(_effects.Enabled ? "on" : "off")}";

    private string Parts() => string.Concat(Array.ConvertAll(StyleSwitcher.ComicParts, part => $"{part.Title}: {(_style.PartIsOn(part.Name) ? "on" : "off")}\n"));

    private void Copy()
    {
        DisplayServer.ClipboardSet(Describe());
        _status.Text = "Copied. Paste it to Claude to keep this look";
    }
}
