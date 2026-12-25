using Godot;

/// <summary>
/// A look at the lobster model on its own. Keys 1 to 3 play the test clips, 0 stops them.
/// Drag to turn, wheel to zoom.
/// </summary>
public partial class LobsterPreview : Node3D
{
    [Export] public float Distance { get; set; } = 26f;
    [Export] public float Height { get; set; } = 7f;

    private Camera3D _camera;
    private AnimationPlayer _clips;
    private float _turn = 0.6f, _tip = 0.12f;

    public override void _Ready()
    {
        _camera = GetNode<Camera3D>("Camera");
        _clips = GetNode<AnimationPlayer>("Lobster/Clips");
        _clips.Play("Idle");
    }

    public override void _UnhandledInput(InputEvent input)
    {
        if (input is InputEventMouseMotion move && (move.ButtonMask & MouseButtonMask.Left) != 0)
        {
            _turn -= move.Relative.X * 0.006f;
            _tip = Mathf.Clamp(_tip + move.Relative.Y * 0.004f, -0.25f, 1.3f);
        }
        else if (input is InputEventMouseButton { Pressed: true } button)
        {
            if (button.ButtonIndex == MouseButton.WheelUp) Distance = Mathf.Max(4f, Distance * 0.9f);
            if (button.ButtonIndex == MouseButton.WheelDown) Distance = Mathf.Min(60f, Distance * 1.1f);
        }
        else if (input is InputEventKey { Pressed: true, Echo: false } key)
        {
            string clip = key.Keycode switch { Key.Key1 => "Idle", Key.Key2 => "SlamLeft", Key.Key3 => "TailSnap", _ => "" };
            if (clip != "") { _clips.Play(clip, 0.2); if (clip != "Idle") _clips.Queue("Idle"); }
            else if (key.Keycode == Key.Key0) _clips.Play("RESET", 0.3);
        }
    }

    public override void _Process(double delta)
    {
        Vector3 away = new Vector3(Mathf.Sin(_turn) * Mathf.Cos(_tip), Mathf.Sin(_tip), Mathf.Cos(_turn) * Mathf.Cos(_tip));
        Vector3 middle = Vector3.Up * Height;
        Vector3 at = middle + away * Distance;
        _camera.LookAtFromPosition(at with { Y = Mathf.Max(0.4f, at.Y) }, middle);
    }
}
