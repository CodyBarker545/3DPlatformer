using Godot;

/// <summary>A low ring that spreads over the ground and knocks the frog back unless he is above it. Walls shelter him.</summary>
public partial class ShockWave : Node3D
{
    [Export] public float Speed { get; set; } = 9f;
    [Export] public float Reach { get; set; } = 9f;
    [Export] public float Height { get; set; } = 0.5f;
    [Export] public float PushSpeed { get; set; } = 9f;
    [Export] public float PushLift { get; set; } = 5f;

    private const uint WorldLayer = 1;
    private MeshInstance3D _ring;
    private ShaderMaterial _material;

    public float Radius { get; private set; }

    public override void _Ready()
    {
        _ring = GetNode<MeshInstance3D>("Ring");
        _material = (ShaderMaterial)_ring.MaterialOverride.Duplicate();
        _ring.MaterialOverride = _material;
        Show(0f);
    }

    public override void _PhysicsProcess(double delta)
    {
        float before = Radius;
        Radius += Speed * (float)delta;
        if (GetTree().GetFirstNodeInGroup("player") is PlayerController player)
        {
            Vector3 offset = player.GlobalPosition - GlobalPosition;
            Vector3 flat = new(offset.X, 0f, offset.Z);
            if (StamperBrain.WaveCatches(before, Radius, flat.Length(), offset.Y, Height) && !IsSheltered(player))
                player.KnockBack(flat.Normalized() * PushSpeed + Vector3.Up * PushLift);
        }
        if (Radius >= Reach)
            QueueFree();
        else
            Show(Radius / Reach);
    }

    private bool IsSheltered(PlayerController player)
    {
        Vector3 up = Vector3.Up * 0.3f;
        var query = PhysicsRayQueryParameters3D.Create(GlobalPosition + up, player.GlobalPosition + up, WorldLayer, [player.GetRid()]);
        return GetWorld3D().DirectSpaceState.IntersectRay(query).Count > 0;
    }

    // Full height until the last stretch, so what you see is what hits you.
    private void Show(float along)
    {
        float radius = Mathf.Max(0.05f, Radius);
        _ring.Scale = new Vector3(radius, Height, radius);
        _material.SetShaderParameter("strength", Mathf.Min(1f, (1f - along) * 4f));
        _material.SetShaderParameter("radius", radius);
    }
}
