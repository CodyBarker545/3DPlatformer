using Godot;

public partial class PlayerController
{
    private const float StrongestWind = 12f;
    private Vector3 _wind;

    /// <summary>Wind shoves him this fast for one tick, on top of his own movement. Call it every tick it blows; several add up.</summary>
    public void Blow(Vector3 wind) => _wind += wind with { Y = 0f };

    // Moves him without touching his velocity, so his running and jumping stay exactly as tuned.
    private void AdvanceWind(float step)
    {
        Vector3 wind = _wind.LimitLength(StrongestWind);
        _wind = Vector3.Zero;
        // His tongue and his grip on a ledge hold him.
        if (wind == Vector3.Zero || _tongue.IsAttached || _ledge.HasValue || IsSwinging)
            return;
        Vector3 rest = wind * step;
        for (int slides = 0; slides < 2 && MoveAndCollide(rest) is KinematicCollision3D hit; slides++)
            rest = hit.GetRemainder().Slide(hit.GetNormal());
    }
}
