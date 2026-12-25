using Godot;

/// <summary>
/// Shows that a hit landed: a bright flash, then he blinks for exactly as long as nothing can hit him.
/// It only shows and hides him, so it never touches play.
/// </summary>
public partial class HitBlink : Node
{
    [Export(PropertyHint.Range, "0,0.5,0.01")] public float FlashTime { get; set; } = 0.1f;
    [Export] public Color FlashColor { get; set; } = new(1f, 0.95f, 0.85f, 0.85f);
    /// <summary>Seconds from one blink to the next. Never under a third: faster flashing can harm some players (Docs/Effects.md).</summary>
    [Export(PropertyHint.Range, "0.34,1,0.01")] public float BlinkTime { get; set; } = 0.36f;
    /// <summary>Share of each blink that he is hidden.</summary>
    [Export(PropertyHint.Range, "0.1,0.7,0.05")] public float HiddenShare { get; set; } = 0.45f;

    private readonly System.Collections.Generic.List<(GeometryInstance3D Mesh, Material Overlay)> _body = [];
    private PlayerController _player;
    private Node3D _visual;
    private StandardMaterial3D _flash;
    private float _flashRemaining;
    private float _phase;

    public bool IsFlashing => _flashRemaining > 0f;
    public bool IsHidden => !_visual.Visible;

    public override void _Ready()
    {
        _player = GetParent<PlayerController>();
        _visual = _player.GetNode<Node3D>("VisualRoot");
        _flash = new StandardMaterial3D
        {
            ShadingMode = BaseMaterial3D.ShadingModeEnum.Unshaded,
            Transparency = BaseMaterial3D.TransparencyEnum.Alpha,
            AlbedoColor = FlashColor
        };
        foreach (Node node in _visual.FindChildren("*", "GeometryInstance3D", true, false))
            _body.Add(((GeometryInstance3D)node, null));
        _player.Knocked += Flash;
    }

    // Let go of the materials now. Left to the garbage collector, they can crash the game as it closes.
    public override void _ExitTree()
    {
        if (IsFlashing)
            Paint(false);
        _body.Clear();
        _flash.Dispose();
    }

    public override void _Process(double delta)
    {
        float step = (float)delta;
        if (IsFlashing)
        {
            _flashRemaining -= step;
            if (!IsFlashing)
                Paint(false);
        }
        // The last hit has its own tumble, and he should be seen doing it.
        if (IsFlashing || _player.IsDefeated || !_player.IsSafeFromHits)
        {
            _phase = 0f;
            _visual.Visible = true;
            return;
        }
        _phase = (_phase + step / BlinkTime) % 1f;
        _visual.Visible = _phase >= HiddenShare;
    }

    private void Flash()
    {
        // His ink line is drawn the same way, and can change while playing, so note it as each flash starts.
        if (!IsFlashing)
            for (int i = 0; i < _body.Count; i++)
                _body[i] = (_body[i].Mesh, _body[i].Mesh.MaterialOverlay);
        _flashRemaining = FlashTime;
        if (IsFlashing)
            Paint(true);
    }

    private void Paint(bool lit)
    {
        foreach (var (mesh, overlay) in _body)
            mesh.MaterialOverlay = lit ? _flash : overlay;
    }
}
