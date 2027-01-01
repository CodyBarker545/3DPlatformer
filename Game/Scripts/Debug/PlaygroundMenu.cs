using System;
using System.Collections.Generic;
using Godot;

/// <summary>
/// Debug menu for trying things out in a level: spawn robots, go to a station, and compare the two ways to heal. F4 opens it
/// on the right, a click on the game returns to play with it still open, and Esc frees the mouse. G spawns the last kind again.
/// Put one in a level. Stations are Marker3Ds in the group playground_station, the arena is one in enemy_arena; both are optional.
/// </summary>
public partial class PlaygroundMenu : CanvasLayer
{
    private sealed record Kind(string Title, string Scene, float Height, float Spacing);

    private sealed class Spawned
    {
        public Kind Kind;
        public Vector3 At;
        public Node3D Holder; // His shock waves and burst go in here too.
        public Node3D Robot;
        public double Gone;
    }

    // The claw only flips over. It has no health of its own, so Clear all is the way to be rid of it.
    private static readonly Kind[] Kinds =
    [
        new("Clocker", "res://Scenes/Enemies/Clocker.tscn", 0.05f, 2.2f),
        new("Lookout", "res://Scenes/Enemies/Lookout.tscn", 1.4f, 2.5f),
        new("Stamper", "res://Scenes/Enemies/Stamper.tscn", 0.05f, 3f),
        new("Loose claw", "res://Scenes/Enemies/LooseClaw.tscn", 0.05f, 3.5f),
    ];
    private static readonly int[] Counts = [1, 3, 5];
    private static readonly float[] FrontDistances = [4.5f, 6f, 3.5f, 7.5f];
    private static readonly Color Gold = new(1f, 0.8f, 0.3f);
    private const float AimReach = 40f;
    private const float Closest = 3f; // Nobody appears right on top of him.
    private const float RobotRadius = 0.6f, RobotHeight = 1.5f;
    private const float ClawLeash = 25f;
    private const float BurstTime = 3f;
    private const float FarBelow = 8f;
    private const uint WorldAndEnemies = 3;

    [Export] public Key MenuKey { get; set; } = Key.F4;
    [Export] public Key AgainKey { get; set; } = Key.G;
    /// <summary>The line at the bottom left that names the two keys. The keys work without it.</summary>
    [Export] public bool ShowHint { get; set; } = true;
    /// <summary>Seconds until a destroyed robot is back, when that is ticked.</summary>
    [Export(PropertyHint.Range, "0.5,20,0.5")] public float ReturnDelay { get; set; } = 3f;
    [ExportGroup("Healing At The Start")]
    [Export] public bool PickupsAtStart { get; set; } = true;
    [Export] public bool DropsAtStart { get; set; } = true;
    /// <summary>How often a destroyed robot leaves a healing jar.</summary>
    [Export(PropertyHint.Range, "0,1,0.05")] public float DropChance { get; set; } = 0.25f;
    /// <summary>This many robots in a row never go by without one. 0 leaves it to luck.</summary>
    [Export(PropertyHint.Range, "0,20,1")] public int SureDropAfter { get; set; } = 4;

    private readonly List<Spawned> _spawned = [];
    private readonly List<Button> _countButtons = [];
    private readonly PackedScene[] _scenes = new PackedScene[Kinds.Length]; // Held, so spawning never waits for the disk.
    private Node _level;
    private PlayerController _player;
    private LevelFloor _floor;
    private HealDrops _drops;
    private Transform3D _start;
    private Container _stations;
    private Control _stationRow;
    private Button _atCrosshair, _inArena;
    private CheckButton _comeBack, _cannotBeHurt, _pickups, _robotsDrop;
    private Label _status, _mark;
    private int _lastKind;
    private int _count = 1;

    /// <summary>Spawned robots that are in the level right now.</summary>
    public int SpawnedCount => _spawned.FindAll(one => IsThere(one)).Count;

    private bool HasPlayer => IsInstanceValid(_player);
    private Vector2 Crosshair => _player.GetNode<TongueGrapple>("TongueGrapple").ReticleScreenPoint;

    public override void _Ready()
    {
        if (!OS.IsDebugBuild())
        {
            QueueFree();
            return;
        }
        Layer = 100;
        for (int i = 0; i < Kinds.Length; i++)
            _scenes[i] = GD.Load<PackedScene>(Kinds[i].Scene);
        _level = GetParent();
        _drops = GetNode<HealDrops>("HealDrops");
        Build();
        AddHint();
        Visible = false;
        // The level and the frog may start up after this node.
        Callable.From(Begin).CallDeferred();
    }

    private void Begin()
    {
        if (!FindPlayer())
            return;
        _start = _player.GlobalTransform;
        SetPickups(PickupsAtStart);
        SetDrops(DropsAtStart);
        Refresh();
    }

    private bool FindPlayer()
    {
        if (HasPlayer)
            return true;
        foreach (Node node in GetTree().GetNodesInGroup("player"))
            if (node is PlayerController player && _level.IsAncestorOf(player))
            {
                _player = player;
                _floor = new LevelFloor(_level, player);
                _drops.Setup(_level, player);
                return true;
            }
        return false;
    }

    public override void _Input(InputEvent @event)
    {
        if (@event is not InputEventKey { Pressed: true, Echo: false, AltPressed: false, CtrlPressed: false } key || MovementTuningMenu.IsTyping)
            return;
        if (key.PhysicalKeycode == MenuKey)
        {
            Visible = !Visible;
            Input.MouseMode = Visible ? Input.MouseModeEnum.Visible : Input.MouseModeEnum.Captured;
            if (Visible)
                Refresh();
        }
        else if (key.PhysicalKeycode == AgainKey)
            Spawn(_lastKind, _count, _inArena.ButtonPressed);
        else
            return;
        GetViewport().SetInputAsHandled();
    }

    // His own crosshair hides while the mouse is free, just when a spawn button is clicked. This one stands in for it.
    public override void _Process(double delta)
    {
        _mark.Visible = Visible && HasPlayer && Input.MouseMode != Input.MouseModeEnum.Captured;
        if (_mark.Visible)
            _mark.Position = Crosshair - _mark.Size * 0.5f;
    }

    // Spawning -----------------------------------------------------------------------------------------------------------

    /// <summary>Puts robots where the crosshair points, or in front of him, or in the arena. Returns how many found room.</summary>
    public int Spawn(int kind, int count, bool inArena)
    {
        if (!FindPlayer() || kind < 0 || kind >= Kinds.Length)
            return 0;
        _lastKind = kind;
        Kind what = Kinds[kind];
        Vector3? arena = inArena ? Arena()?.GlobalPosition : null;
        string where = arena != null ? "in the arena" : "at the crosshair";
        List<Vector3> places = PlacesAround(arena ?? AimedFloor(), what, count);
        if (places.Count == 0 && arena == null)
        {
            where = "in front of him";
            foreach (float distance in FrontDistances)
                if (places.Count == 0)
                    places = PlacesAround(FloorInFront(distance), what, count);
        }
        foreach (Vector3 place in places)
        {
            var holder = new Node3D { Name = what.Title.ToPascalCase() };
            GetNode("Robots").AddChild(holder, true);
            holder.GlobalPosition = place;
            var one = new Spawned { Kind = what, At = place, Holder = holder };
            Bring(one);
            _spawned.Add(one);
        }
        _status.Text = places.Count == 0 ? $"No room for a {what.Title} here"
            : $"{places.Count} {what.Title}{(places.Count > 1 ? "s" : "")} {where}" + (places.Count < count ? $", no room for {count - places.Count}" : "");
        return places.Count;
    }

    public void ClearSpawned()
    {
        foreach (Spawned one in _spawned)
            one.Holder.QueueFree();
        _spawned.Clear();
        _status.Text = "Spawned robots cleared";
    }

    private void Bring(Spawned one)
    {
        var robot = _scenes[Array.IndexOf(Kinds, one.Kind)].Instantiate<Node3D>();
        robot.Position = Vector3.Up * one.Kind.Height;
        Vector3 toFrog = _player.GlobalPosition - one.At;
        robot.Rotation = new Vector3(0f, Mathf.Atan2(-toFrog.X, -toFrog.Z), 0f);
        if (robot is LooseClaw claw)
            claw.Leash = ClawLeash;
        one.Robot = robot;
        one.Gone = 0;
        one.Holder.AddChild(robot);
    }

    private static bool IsThere(Spawned one) => IsInstanceValid(one.Robot) && !one.Robot.IsQueuedForDeletion();

    public override void _PhysicsProcess(double delta)
    {
        if (!HasPlayer)
            return;
        for (int i = _spawned.Count - 1; i >= 0; i--)
        {
            Spawned one = _spawned[i];
            if (IsThere(one))
            {
                if (one.Robot.GlobalPosition.Y < Mathf.Min(_floor.Lowest, one.At.Y) - FarBelow)
                    one.Robot.QueueFree();
                continue;
            }
            one.Gone += delta;
            if (_comeBack.ButtonPressed)
            {
                if (one.Gone >= ReturnDelay && _player.GlobalPosition.DistanceTo(one.At) > Closest)
                    Bring(one);
            }
            else if (one.Gone > Math.Max(BurstTime, ReturnDelay))
            {
                one.Holder.QueueFree();
                _spawned.RemoveAt(i);
            }
        }
    }

    private Marker3D Arena()
    {
        foreach (Node node in GetTree().GetNodesInGroup("enemy_arena"))
            if (node is Marker3D marker && _level.IsAncestorOf(marker))
                return marker;
        return null;
    }

    private Vector3? AimedFloor()
    {
        Camera3D camera = GetViewport().GetCamera3D();
        if (camera == null)
            return null;
        Vector2 crosshair = Crosshair;
        Vector3 from = camera.ProjectRayOrigin(crosshair);
        using var query = PhysicsRayQueryParameters3D.Create(from, from + camera.ProjectRayNormal(crosshair) * AimReach, 1, [_player.GetRid()]);
        var hit = _player.GetWorld3D().DirectSpaceState.IntersectRay(query);
        if (hit.Count == 0)
            return null;
        return _floor.Under(hit["position"].AsVector3() + Vector3.Up * 0.1f, 0.3f);
    }

    private Vector3? FloorInFront(float distance)
    {
        Vector3 ahead = GetViewport().GetCamera3D() is { } camera ? -camera.GlobalBasis.Z : -_player.GlobalBasis.Z;
        ahead.Y = 0f;
        Vector3 chest = _player.GlobalPosition + Vector3.Up * 0.9f, over = chest + ahead.Normalized() * distance;
        return _floor.IsClear(chest, over) ? _floor.Under(over, 4f) : null;
    }

    // Spread out from the middle, on floor of about the same height, with nothing in between and room for each.
    private List<Vector3> PlacesAround(Vector3? middle, Kind what, int count)
    {
        var places = new List<Vector3>();
        if (middle is not { } center)
            return places;
        Vector3 over = center + Vector3.Up;
        foreach (Vector3 offset in HexSpread.Offsets(3, what.Spacing))
        {
            if (places.Count >= count)
                break;
            if ((offset == Vector3.Zero || _floor.IsClear(over, over + offset)) && _floor.Under(over + offset, 2.5f) is { } floor
                && _player.GlobalPosition.DistanceTo(floor) >= Closest
                && _floor.HasRoom(floor + Vector3.Up * what.Height, RobotRadius, RobotHeight, WorldAndEnemies)
                && !_spawned.Exists(one => one.At.DistanceTo(floor) < what.Spacing * 0.7f && (IsThere(one) || _comeBack.ButtonPressed)))
                places.Add(floor);
        }
        return places;
    }

    // Stations, frog and healing ----------------------------------------------------------------------------------------

    public void GoTo(Marker3D station)
    {
        if (!FindPlayer() || !IsInstanceValid(station))
            return;
        BackToCheckpoint(); // Also ends a splash or a defeat.
        Vector3 place = station.GlobalPosition + Vector3.Up * 0.05f, way = -station.GlobalBasis.Z;
        _player.PlaceAt(place, way);
        (_level as Playground)?.ReturnTo(place, way, station.Name); // So a fall there does not send him back across the level.
        _status.Text = $"At {station.Name}";
    }

    public void BackToCheckpoint()
    {
        if (!FindPlayer())
            return;
        if (_level is Playground playground)
            playground.ReturnToCheckpoint();
        else if (_level is TestCourse course)
            course.ReturnToCheckpoint();
        else
            _player.PlaceAt(_start.Origin, -_start.Basis.Z);
        _status.Text = "Back at the checkpoint";
    }

    private void FillHealth()
    {
        if (FindPlayer())
            _status.Text = _player.Heal(_player.MaxHealth) ? "Health is full" : "Health was full already";
    }

    private void SetPickups(bool on)
    {
        foreach (Node node in GetTree().GetNodesInGroup(HealPickup.Group))
            if (node is HealPickup { IsDrop: false } pickup && _level.IsAncestorOf(pickup))
                pickup.On = on;
    }

    private void SetDrops(bool on)
    {
        _drops.Chance = DropChance;
        _drops.SureAfter = SureDropAfter;
        _drops.Enabled = on;
        if (!on)
            _drops.Clear();
    }

    // The panel ---------------------------------------------------------------------------------------------------------

    private void Build()
    {
        // Below the health circle and above the frame rate.
        var panel = new PanelContainer
        {
            Name = "Panel", AnchorLeft = 1f, AnchorRight = 1f, AnchorBottom = 1f,
            OffsetLeft = -372f, OffsetTop = 116f, OffsetBottom = -80f, GrowHorizontal = Control.GrowDirection.Begin,
            Theme = new Theme { DefaultFontSize = 14 }
        };
        panel.AddThemeStyleboxOverride("panel", new StyleBoxFlat
        {
            BgColor = new Color(0.07f, 0.09f, 0.12f, 0.94f),
            ContentMarginLeft = 12f, ContentMarginRight = 12f, ContentMarginTop = 8f, ContentMarginBottom = 8f
        });
        AddChild(panel);
        _mark = new Label { Name = "SpawnMark", Text = "+", MouseFilter = Control.MouseFilterEnum.Ignore };
        _mark.AddThemeFontSizeOverride("font_size", 30);
        _mark.AddThemeConstantOverride("outline_size", 6);
        _mark.AddThemeColorOverride("font_color", Gold);
        _mark.AddThemeColorOverride("font_outline_color", Colors.Black);
        AddChild(_mark);
        var column = new VBoxContainer();
        panel.AddChild(column);
        column.AddChild(new Label { Text = $"Playground   {MenuKey} close   Click game to play   Esc mouse" });
        _status = new Label { Name = "Status", Text = $"{AgainKey} spawns the last kind again", ClipText = true };
        _status.AddThemeColorOverride("font_color", new Color(0.7f, 0.85f, 1f));
        column.AddChild(_status);
        var scroll = new ScrollContainer
        {
            SizeFlagsVertical = Control.SizeFlags.ExpandFill, HorizontalScrollMode = ScrollContainer.ScrollMode.Disabled
        };
        column.AddChild(scroll);
        var list = new VBoxContainer { SizeFlagsHorizontal = Control.SizeFlags.ExpandFill };
        scroll.AddChild(list);

        Container spawn = AddRow(list, "Spawn");
        for (int i = 0; i < Kinds.Length; i++)
        {
            int kind = i;
            AddButton(spawn, "Spawn" + Kinds[i].Title.ToPascalCase(), Kinds[i].Title, () => Spawn(kind, _count, _inArena.ButtonPressed));
        }
        Container many = AddRow(list, "How many");
        foreach (int count in Counts)
        {
            Button button = AddChoice(many, $"Count{count}", $"  {count}  ", () => { _count = count; Refresh(); });
            _countButtons.Add(button);
        }
        AddButton(many, "ClearSpawned", "Clear all spawned", ClearSpawned);
        Container where = AddRow(list, "Where");
        _atCrosshair = AddChoice(where, "AtCrosshair", "At the crosshair", () => PickArena(false));
        _inArena = AddChoice(where, "InArena", "In the arena", () => PickArena(true));
        PickArena(false);
        _comeBack = AddTick(AddRow(list, ""), "ComeBack", "They come back after being destroyed", _ => { });
        _stations = AddRow(list, "Go to");
        _stationRow = _stations.GetParent<Control>();
        Container frog = AddRow(list, "Frog");
        AddButton(frog, "FillHealth", "Fill health", FillHealth);
        AddButton(frog, "BackToCheckpoint", "Back to checkpoint", BackToCheckpoint);
        _cannotBeHurt = AddTick(AddRow(list, ""), "CannotBeHurt", "Cannot be hurt", on => { if (FindPlayer()) _player.CannotBeHurt = on; });
        _pickups = AddTick(AddRow(list, "Healing"), "PickupsOn", "Pickups on", SetPickups);
        _robotsDrop = AddTick(AddRow(list, ""), "RobotsDrop", "Robots drop health", SetDrops);
        _pickups.SetPressedNoSignal(PickupsAtStart);
        _robotsDrop.SetPressedNoSignal(DropsAtStart);
    }

    private void AddHint()
    {
        if (!ShowHint)
            return;
        var hint = new CanvasLayer { Name = "Hint", Layer = 5 };
        var label = new Label { Text = $"{MenuKey} playground menu   {AgainKey} spawn again", AnchorTop = 1f, AnchorBottom = 1f, OffsetLeft = 18f, OffsetTop = -42f };
        label.AddThemeFontSizeOverride("font_size", 18);
        label.AddThemeConstantOverride("outline_size", 8);
        label.AddThemeColorOverride("font_outline_color", Colors.Black);
        hint.AddChild(label);
        AddChild(hint);
    }

    private void PickArena(bool arena)
    {
        _atCrosshair.SetPressedNoSignal(!arena);
        _inArena.SetPressedNoSignal(arena);
    }

    private void Refresh()
    {
        for (int i = 0; i < Counts.Length; i++)
            _countButtons[i].SetPressedNoSignal(Counts[i] == _count);
        bool arena = Arena() != null;
        _inArena.Visible = arena;
        if (!arena)
            PickArena(false);
        if (HasPlayer)
            _cannotBeHurt.SetPressedNoSignal(_player.CannotBeHurt);

        foreach (Node old in _stations.GetChildren())
        {
            _stations.RemoveChild(old);
            old.QueueFree();
        }
        foreach (Node node in GetTree().GetNodesInGroup("playground_station"))
            if (node is Marker3D station && _level.IsAncestorOf(station))
                AddButton(_stations, $"GoTo{station.Name}", station.Name, () => GoTo(station));
        _stationRow.Visible = _stations.GetChildCount() > 0;
    }

    private static Container AddRow(Container list, string title)
    {
        var line = new HBoxContainer();
        list.AddChild(line);
        var heading = new Label { Text = title, CustomMinimumSize = new Vector2(72f, 28f), SizeFlagsVertical = Control.SizeFlags.ShrinkBegin };
        heading.VerticalAlignment = VerticalAlignment.Center;
        heading.AddThemeColorOverride("font_color", Gold);
        line.AddChild(heading);
        var things = new HFlowContainer { SizeFlagsHorizontal = Control.SizeFlags.ExpandFill };
        line.AddChild(things);
        return things;
    }

    private static Button AddButton(Container parent, string name, string text, Action action)
    {
        var button = new Button { Name = name, Text = text, FocusMode = Control.FocusModeEnum.None };
        button.Pressed += action;
        parent.AddChild(button);
        return button;
    }

    private static Button AddChoice(Container parent, string name, string text, Action action)
    {
        Button button = AddButton(parent, name, text, action);
        button.ToggleMode = true;
        foreach (string state in new[] { "font_pressed_color", "font_hover_pressed_color" })
            button.AddThemeColorOverride(state, Gold);
        return button;
    }

    private static CheckButton AddTick(Container parent, string name, string text, Action<bool> set)
    {
        var tick = new CheckButton { Name = name, Text = text, FocusMode = Control.FocusModeEnum.None };
        tick.Toggled += on => set(on);
        parent.AddChild(tick);
        return tick;
    }
}
