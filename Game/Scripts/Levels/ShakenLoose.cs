using Godot;

/// <summary>A piece of the level that is missing until the frog passes through this area, such as a shortcut plank.</summary>
public partial class ShakenLoose : Area3D
{
    [Export] public CsgShape3D Piece { get; set; }
    public bool IsLoose { get; private set; }

    public override void _Ready()
    {
        Set(false);
        BodyEntered += body =>
        {
            if (body is PlayerController && !IsLoose)
                Callable.From(() => Set(true)).CallDeferred();
        };
    }

    private void Set(bool loose)
    {
        IsLoose = loose;
        Piece.Visible = loose;
        Piece.UseCollision = loose;
    }
}
