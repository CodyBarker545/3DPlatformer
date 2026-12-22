using Godot;

/// <summary>A slow, eased ferry. AnimatableBody3D supplies platform velocity to riders.</summary>
public partial class ShuttlePlatform : AnimatableBody3D
{
    [Export] public Vector3 Travel = new(0, 0, 4.5f);
    [Export] public double OneWaySeconds = 4.0;
    [Export] public double DockPauseSeconds = 1.5;
    /// <summary>Stays at its first dock until the player stands on it, and at the far dock until he steps off.</summary>
    [Export] public bool WaitsForRider;
    private Vector3 _origin;
    private double _elapsed;
    private const float EdgeRoom = 0.4f;
    private CollisionShape3D _deck;
    private Node3D _player;

    public override void _Ready()
    {
        _origin = Position;
        // Position is updated in physics, so it must not also be deferred to physics.
        SyncToPhysics = false;
        _deck = FindChild("*Collision*", owned: false) as CollisionShape3D;
    }

    public override void _PhysicsProcess(double delta)
    {
        double leg = OneWaySeconds + DockPauseSeconds;
        if (WaitsForRider)
        {
            bool ridden = HasRider();
            bool parked = _elapsed % leg <= DockPauseSeconds;
            bool farDock = _elapsed >= leg;
            // Parked, he sets it off from the first dock, and the wait at the far one starts once he is gone.
            if (parked && (farDock ? ridden : !ridden))
            {
                _elapsed = farDock ? leg : 0.0;
                delta = 0.0;
            }
        }
        _elapsed = (_elapsed + delta) % (2.0 * leg);
        bool returning = _elapsed >= leg;
        double legTime = returning ? _elapsed - leg : _elapsed;
        float progress = (float)Mathf.Clamp((legTime - DockPauseSeconds) / OneWaySeconds, 0, 1);
        progress = progress * progress * (3f - 2f * progress);
        Position = _origin + Travel * (returning ? 1f - progress : progress);
    }

    // Anywhere just above the deck counts, so a hop on the spot does not send it off without him.
    private bool HasRider()
    {
        _player ??= GetTree().GetFirstNodeInGroup("player") as Node3D;
        if (_player == null || _deck?.Shape is not BoxShape3D box)
            return false;
        Vector3 offset = _deck.ToLocal(_player.GlobalPosition);
        Vector3 half = box.Size * 0.5f;
        return Mathf.Abs(offset.X) < half.X + EdgeRoom && Mathf.Abs(offset.Z) < half.Z + EdgeRoom
            && offset.Y > half.Y - 0.2f && offset.Y < half.Y + 3f;
    }
}
