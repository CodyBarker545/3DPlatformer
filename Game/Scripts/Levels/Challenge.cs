using Godot;

/// <summary>A task with a squeezebox at the end of it, which stays out of sight until the task is done.</summary>
public abstract partial class Challenge : Node3D
{
    [Export] public LanternReward Prize;

    public bool IsDone { get; private set; }

    protected PlayerController Player { get; private set; }
    protected Playground Level { get; private set; }

    private Label _label;
    private double _until;

    public override void _Ready()
    {
        Node parent = GetParent();
        while (parent is not Playground)
            parent = parent.GetParent();
        Level = (Playground)parent;
        Player = Level.GetNode<PlayerController>("Player");
        _label = Level.GetNodeOrNull<Label>("HUD/Challenge");
        if (Prize == null)
            return;
        Prize.Visible = false;
        Prize.Monitoring = false;
    }

    public override void _Process(double delta)
    {
        if (_until <= 0)
            return;
        _until -= delta;
        if (_until <= 0 && _label != null)
            _label.Text = "";
    }

    /// <summary>Shows a line at the top of the screen for a while.</summary>
    protected void Say(string text, double seconds = 4)
    {
        if (_label == null)
            return;
        _label.Text = text;
        _until = seconds;
    }

    protected void Finish(string text)
    {
        if (IsDone)
            return;
        IsDone = true;
        Say(text, 6);
        if (Prize == null)
            return;
        Prize.Visible = true;
        Prize.SetDeferred(Area3D.PropertyName.Monitoring, true);
        Prize.Scale = Vector3.One * 0.01f;
        CreateTween().SetTrans(Tween.TransitionType.Back).SetEase(Tween.EaseType.Out)
            .TweenProperty(Prize, "scale", Vector3.One, 0.6);
    }
}
