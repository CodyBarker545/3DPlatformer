using Godot;

/// <summary>
/// Someone friendly who waits beside a thing. When the frog comes in she turns to him, waves and says her line,
/// then points at it. Once he has it she only watches him. Leave and come back without it, and she asks again.
/// </summary>
public partial class Greeter : Node3D
{
    [Export] public string Line { get; set; } = "Hey babe, grab this!";
    /// <summary>What she points at. Nothing is pointed at, and she always greets, if this is empty.</summary>
    [Export] public ExplorationMarker Gift { get; set; }
    [Export(PropertyHint.Range, "1,30,0.5")] public float NoticeDistance { get; set; } = 8f;
    /// <summary>He is on another floor if he is further up or down than this.</summary>
    [Export(PropertyHint.Range, "0.5,10,0.1")] public float NoticeHeight { get; set; } = 1.8f;
    /// <summary>He must get this far away before she greets him again.</summary>
    [Export(PropertyHint.Range, "1,60,0.5")] public float ForgetDistance { get; set; } = 16f;
    [Export(PropertyHint.Range, "0.5,10,0.1")] public float LineTime { get; set; } = 3.5f;
    /// <summary>How far she turns from where she was placed, so she never turns her back on the gift.</summary>
    [Export(PropertyHint.Range, "0,180,5")] public float MostTurn { get; set; } = 70f;
    [Export(PropertyHint.Range, "0.5,3,0.05")] public float BubbleHeight { get; set; } = 1.95f;

    public bool IsTalking => _bubble.Visible;
    public bool HasGreeted { get; private set; }

    private AnimationPlayer _moves;
    private PanelContainer _bubble;
    private float _placedYaw;
    private float _talk;

    public override void _Ready()
    {
        _moves = GetNode<AnimationPlayer>("Model/AnimationPlayer");
        _placedYaw = Rotation.Y;
        // Drawn on the screen, so it is the same easy size near and far and never fills the view.
        var layer = new CanvasLayer { Name = "Speech" };
        _bubble = new PanelContainer { Name = "Bubble", Visible = false, MouseFilter = Control.MouseFilterEnum.Ignore };
        var paper = new StyleBoxFlat { BgColor = new Color("fff6e0"), BorderColor = new Color("16131f") };
        paper.SetBorderWidthAll(4);
        paper.SetCornerRadiusAll(18);
        paper.SetContentMarginAll(12f);
        paper.ContentMarginLeft = paper.ContentMarginRight = 20f;
        _bubble.AddThemeStyleboxOverride("panel", paper);
        var words = new Label { Name = "Words", Text = Line };
        words.AddThemeColorOverride("font_color", new Color("16131f"));
        words.AddThemeFontSizeOverride("font_size", 24);
        _bubble.AddChild(words);
        layer.AddChild(_bubble);
        AddChild(layer);
    }

    public override void _Process(double delta)
    {
        if (GetTree().GetFirstNodeInGroup("player") is not Node3D frog)
            return;
        Vector3 way = frog.GlobalPosition - GlobalPosition;
        float height = Mathf.Abs(way.Y);
        way.Y = 0f;
        float distance = way.Length();
        bool near = distance < NoticeDistance && height < NoticeHeight;
        bool done = Gift is { IsCollected: true };

        if (distance > ForgetDistance || height > ForgetDistance)
            HasGreeted = false;
        if (near && !HasGreeted && !done)
            Greet();
        if (near && distance > 0.3f)
        {
            // Her front is -Z, like the frog's.
            float turn = Mathf.AngleDifference(_placedYaw, Mathf.Atan2(-way.X, -way.Z) - (GlobalRotation.Y - Rotation.Y));
            // Back to how she was placed while she points, or she would point past it.
            float limit = _moves.CurrentAnimation == "Point" ? 0f : Mathf.DegToRad(MostTurn);
            Rotation = new Vector3(0f, Mathf.LerpAngle(Rotation.Y, _placedYaw + Mathf.Clamp(turn, -limit, limit),
                1f - Mathf.Exp(-6f * (float)delta)), 0f);
        }

        _talk = Mathf.Max(0f, _talk - (float)delta);
        PlaceBubble(_talk > 0f && near && !done);
    }

    private void Greet()
    {
        HasGreeted = true;
        _talk = LineTime;
        _moves.ClearQueue();
        _moves.Play("Wave");
        if (Gift != null)
            _moves.Queue("Point");
        _moves.Queue("Idle");
    }

    private void PlaceBubble(bool show)
    {
        Camera3D camera = GetViewport().GetCamera3D();
        Vector3 head = GlobalPosition + Vector3.Up * BubbleHeight;
        _bubble.Visible = show && camera != null && !camera.IsPositionBehind(head);
        if (!_bubble.Visible)
            return;
        Vector2 screen = GetViewport().GetVisibleRect().Size, size = _bubble.Size;
        Vector2 at = camera.UnprojectPosition(head) - new Vector2(size.X * 0.5f, size.Y);
        // Kept on screen, also when she is just past the edge.
        _bubble.Position = at.Clamp(new Vector2(16f, 16f), (screen - size - new Vector2(16f, 16f)).Max(new Vector2(16f, 16f)));
    }
}
