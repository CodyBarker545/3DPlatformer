using Godot;

/// <summary>A platform in the boss arena. The lobster can smash it, and some only rise in later rounds.</summary>
public partial class SmashPlatform : AnimatableBody3D
{
    /// <summary>Hits he must have taken before this one rises.</summary>
    [Export(PropertyHint.Range, "0,2,1")] public int FromRound { get; set; }
    [Export] public bool Unbreakable { get; set; }
    [Export] public Vector3 Size { get; set; } = new(3f, 1.5f, 3f);

    public static readonly StringName Group = "boss_platform";
    private const float RiseTime = 1.2f;
    private float _homeY;
    private Tween _tween;

    public bool IsUp { get; private set; }
    /// <summary>Only a thrown pot: gone for good once smashed.</summary>
    public bool IsLoose { get; set; }
    public float Top => _homeY + Size.Y * 0.5f;

    public override void _Ready()
    {
        AddToGroup(Group);
        SyncToPhysics = false;
        _homeY = Position.Y;
        ShowRound(0, true);
    }

    /// <summary>Puts it up or away to suit a round. A smashed one from an earlier round stays gone unless the fight starts over.</summary>
    public void ShowRound(int round, bool startOver)
    {
        if (startOver)
        {
            _tween?.Kill();
            Position = Position with { Y = _homeY };
            Set(FromRound <= round);
        }
        else if (FromRound == round && !IsUp && !IsLoose)
        {
            Set(true);
            Position = Position with { Y = _homeY - Size.Y - 0.5f };
            _tween = CreateTween().SetProcessMode(Tween.TweenProcessMode.Physics);
            _tween.TweenProperty(this, "position:y", _homeY, RiseTime).SetTrans(Tween.TransitionType.Sine);
        }
    }

    /// <summary>Returns true if it broke.</summary>
    public bool Smash()
    {
        if (!IsUp || Unbreakable)
            return false;
        Set(false);
        if (IsLoose)
            QueueFree();
        return true;
    }

    private void Set(bool up)
    {
        IsUp = Visible = up;
        foreach (Node child in GetChildren())
            if (child is CollisionShape3D shape)
                shape.SetDeferred(CollisionShape3D.PropertyName.Disabled, !up);
    }
}
