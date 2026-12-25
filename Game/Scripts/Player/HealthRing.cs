using System;
using Godot;

/// <summary>His health as one circle in the corner, split into a part per hit. A lost part flashes, then shrinks away. One he gets back grows in with one short pulse.</summary>
public partial class HealthRing : Control
{
    [Export] public Color Full { get; set; } = new(0.42f, 0.72f, 0.24f);
    [Export] public Color Empty { get; set; } = new(0.09f, 0.11f, 0.15f, 0.7f);
    [Export] public Color Ink { get; set; } = new(0.05f, 0.05f, 0.08f);
    [Export] public Color Rim { get; set; } = new(0.95f, 0.9f, 0.76f);
    [Export(PropertyHint.Range, "0.1,2,0.05")] public float LoseTime { get; set; } = 0.45f;
    [Export(PropertyHint.Range, "0.1,2,0.05")] public float GainTime { get; set; } = 0.5f;

    private const int Points = 72;
    private PlayerController _player;
    private float _losing; // 1 just after a hit, falling to 0.
    private float _gaining; // 1 just after healing, falling to 0.
    private int _gainedFrom;
    private float _time;

    public int Shown { get; private set; }

    public override void _Ready()
    {
        _player = GetOwner<PlayerController>();
        Shown = _player.Health;
        _player.HealthChanged += (health, _) =>
        {
            _losing = health < Shown ? 1f : 0f;
            // Starting over after a defeat is not healing.
            _gaining = health > Shown && Shown > 0 ? 1f : 0f;
            _gainedFrom = Shown;
            Shown = health;
        };
    }

    public override void _Process(double delta)
    {
        Visible = GetViewport().GetCamera3D() is Camera3D camera && _player.IsAncestorOf(camera);
        _time += (float)delta;
        _losing = Mathf.Max(0f, _losing - (float)delta / LoseTime);
        _gaining = Mathf.Max(0f, _gaining - (float)delta / GainTime);
        QueueRedraw();
    }

    public override void _Draw()
    {
        int parts = Math.Max(1, _player.MaxHealth);
        float radius = Size.X * 0.5f;
        // One slow swell on the last part. The empty parts already say it, so this is only a nudge.
        float swell = Shown == 1 ? 1f + 0.05f * Mathf.Sin(_time * 5f) : 1f;
        var shake = new Vector2(Mathf.Sin(_time * 70f), Mathf.Cos(_time * 57f)) * _losing * 5f;
        swell += 0.12f * Mathf.Sin(_gaining * Mathf.Pi);
        DrawSetTransform(Size * 0.5f + shake, 0f, Vector2.One * swell);

        DrawColoredPolygon(Wedge(0f, 1f, radius, 0f), Ink);
        DrawColoredPolygon(Wedge(0f, 1f, radius * 0.93f, 0f), Rim);
        DrawColoredPolygon(Wedge(0f, 1f, radius * 0.83f, 0f), Ink);
        for (int i = 0; i < parts; i++)
        {
            float from = (float)i / parts, to = (i + 1f) / parts;
            float gap = parts > 1 ? radius * 0.045f : 0f;
            DrawColoredPolygon(Wedge(from, to, radius * 0.76f, gap), Empty.Lerp(Rim, 0.12f));
            if (i < Shown && i >= _gainedFrom && _gaining > 0f)
                DrawColoredPolygon(Wedge(from, to, radius * 0.76f * Mathf.Max(0.1f, 1f - _gaining * _gaining), gap), Full.Lerp(Rim, _gaining));
            else if (i < Shown)
                DrawColoredPolygon(Wedge(from, to, radius * 0.76f, gap), Full);
            else if (i == Shown && _losing > 0f)
                DrawColoredPolygon(Wedge(from, to, radius * 0.76f * _losing, gap), Rim);
        }
    }

    /// <summary>A slice from one fraction of the circle to another, clockwise from the top, with a slightly hand-cut edge.</summary>
    private static Vector2[] Wedge(float from, float to, float radius, float gap)
    {
        bool whole = to - from >= 1f;
        int steps = Mathf.Max(3, Mathf.CeilToInt(Points * (to - from)));
        var points = new Vector2[whole ? steps : steps + 2];
        float middle = Mathf.Tau * (from + to) * 0.5f;
        Vector2 push = whole ? Vector2.Zero : new Vector2(Mathf.Sin(middle), -Mathf.Cos(middle)) * gap;
        int start = 0;
        if (!whole)
            points[start++] = push;
        for (int i = 0; i < points.Length - start; i++)
        {
            float angle = Mathf.Tau * Mathf.Lerp(from, to, (float)i / steps);
            float cut = 1f + 0.012f * Mathf.Sin(angle * 5f + 0.7f) + 0.008f * Mathf.Sin(angle * 11f);
            points[start + i] = push + new Vector2(Mathf.Sin(angle), -Mathf.Cos(angle)) * radius * cut;
        }
        return points;
    }
}
