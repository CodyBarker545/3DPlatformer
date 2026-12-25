using Godot;

/// <summary>One short burst of drawn shapes, used again and again. Its look is in its scene; its layout in Pieces.gdshader.</summary>
public partial class EffectBurst : GpuParticles3D
{
    private float _left;
    private Node3D _surface;
    private Transform3D _onSurface;

    public bool IsPlaying => _left > 0f;

    public override void _Ready() => Stop();

    /// <param name="share">Part of its pieces to use, 0 to 1.</param>
    /// <param name="surface">Something that may move and should carry it along, or null.</param>
    public void Play(Transform3D at, float share, uint seed, Node3D surface = null)
    {
        GlobalTransform = at;
        _surface = surface;
        if (surface != null)
            _onSurface = surface.GlobalTransform.AffineInverse() * at;
        AmountRatio = share;
        // A fixed seed also keeps the engine from drawing one out of the random numbers the game uses.
        UseFixedSeed = true;
        Seed = seed;
        _left = (float)Lifetime + 0.05f;
        Visible = true;
        Restart(true);
        SetProcess(true);
    }

    public void Stop()
    {
        _left = 0f;
        _surface = null;
        Visible = false;
        Emitting = false;
        SetProcess(false);
    }

    public override void _Process(double delta)
    {
        _left -= (float)delta;
        if (_left <= 0f)
            Stop();
        else if (_surface != null && IsInstanceValid(_surface) && _surface.IsInsideTree())
            GlobalTransform = _surface.GlobalTransform * _onSurface;
    }
}
