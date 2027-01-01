using System.Collections.Generic;
using Godot;

/// <summary>
/// The caplin are rolling. Tapping the child "Buddy" with the tongue starts it. Waves throw fish up on the sand, now here, now there;
/// he runs along and tongues them. Caplin add points, sculpins take some away. Enough points before the time is up wins.
/// </summary>
public partial class CaplinRun : Challenge
{
    /// <summary>The water's edge in this node's space. The sand is on the side of the buddy, at this node's height.</summary>
    [Export] public Vector3[] Shore = [];
    [Export(PropertyHint.Range, "1,100,1")] public int Goal { get; set; } = 35;
    [Export(PropertyHint.Range, "10,180,1")] public float Seconds { get; set; } = 60f;

    [ExportGroup("Points")]
    [Export] public int SilverPoints { get; set; } = 1;
    [Export] public int GoldPoints { get; set; } = 3;
    [Export] public int SculpinPoints { get; set; } = -2;

    [ExportGroup("Waves")]
    [Export(PropertyHint.Range, "1,15,0.1")] public float WaveEvery { get; set; } = 3.5f;
    [Export(PropertyHint.Range, "1,12,1")] public int FishInWave { get; set; } = 5;
    [Export(PropertyHint.Range, "0,1,0.01")] public float GoldShare { get; set; } = 0.12f;
    [Export(PropertyHint.Range, "0,1,0.01")] public float SculpinShare { get; set; } = 0.28f;
    /// <summary>Seconds the fish lie on the sand.</summary>
    [Export(PropertyHint.Range, "0.5,10,0.1")] public float Stay { get; set; } = 3.2f;
    [Export(PropertyHint.Range, "2,30,0.5")] public float WaveWide { get; set; } = 10f;
    /// <summary>The next wave comes at least this far from the last, so he has to run.</summary>
    [Export(PropertyHint.Range, "0,30,0.5")] public float Apart { get; set; } = 10f;
    /// <summary>The same waves every try. Another number gives other waves.</summary>
    [Export] public int Seed { get; set; } = 3;
    [Export] public float SeaHeight { get; set; } = -1.5f;
    [Export(PropertyHint.Range, "1,20,0.5")] public float TalkDistance { get; set; } = 8f;

    public bool IsRunning { get; private set; }
    public int Score { get; private set; }
    public double Left { get; private set; }

    private const float UpTheSand = 5f;
    private readonly RandomNumberGenerator _random = new();
    private readonly List<Node3D> _things = [];
    private TongueGrapple _tongue;
    private Node3D _buddy, _board;
    private AudioStreamPlayer _good, _bad;
    private double _nextWave;
    private float _lastWave, _length;

    public override void _Ready()
    {
        base._Ready();
        _buddy = GetNode<Node3D>("Buddy");
        _tongue = Player.GetNode<TongueGrapple>("TongueGrapple");
        _tongue.Struck += (_, _, what, _) => Tongued(what);
        AddChild(_good = new AudioStreamPlayer { Stream = SoundBank.Takes("mote", 1.01f), Bus = SoundBank.Sfx });
        AddChild(_bad = new AudioStreamPlayer { Stream = SoundBank.Takes("stamp_block", 1.01f), Bus = SoundBank.Sfx });
        for (int i = 1; i < Shore.Length; i++)
            _length += Shore[i].DistanceTo(Shore[i - 1]);
        Player.Defeated += () => Stop("The caplin will be back. Tap me with your tongue to try again");
        Rules();
    }

    public override void _PhysicsProcess(double delta)
    {
        Vector3 way = Player.GlobalPosition - _buddy.GlobalPosition;
        if ((way with { Y = 0f }).Length() > 0.5f)
            _buddy.GlobalRotation = new Vector3(0f, Mathf.LerpAngle(_buddy.GlobalRotation.Y, Mathf.Atan2(way.X, way.Z), 1f - Mathf.Exp(-6f * (float)delta)), 0f);
        // Out of the camera's way when it looks from behind the board.
        if (GetViewport().GetCamera3D() is { } camera)
            _board.Visible = _board.ToLocal(camera.GlobalPosition).Z > 0.5f;
        if (IsDone)
            return;
        if (!IsRunning)
        {
            if (way.Length() < TalkDistance)
                Say($"\"The caplin are rolling! {Goal} points in {Seconds:0} seconds.\nMind the sculpins, look at the board.\nTap me with your tongue to start!\"", 0.3);
            return;
        }

        Left -= delta;
        _nextWave -= delta;
        if (_nextWave <= 0 && Left > RollingFish.SwimTime + RollingFish.RollTime)
        {
            _nextWave += WaveEvery;
            Wave();
        }
        if (Left <= 0)
            Stop($"\"Time! {Score} of {Goal}. Tap me to go again\"");
        else
            Say($"Caplin   {Score} / {Goal}   {Left:0.0} s", 1);
    }

    private void Tongued(Node3D what)
    {
        if (what == _buddy && !IsRunning && !IsDone)
            Begin();
        else if (IsRunning && what is RollingFish { IsCaught: false } fish)
        {
            fish.Take(_tongue);
            int points = fish.Is switch { RollingFish.Kind.Silver => SilverPoints, RollingFish.Kind.Gold => GoldPoints, _ => SculpinPoints };
            Score = Mathf.Max(0, Score + points);
            AudioStreamPlayer sound = points > 0 ? _good : _bad;
            sound.PitchScale = fish.Is == RollingFish.Kind.Gold ? 1.4f : 1f;
            sound.Play();
            Float(points, fish.GlobalPosition);
            if (Score < Goal)
                return;
            IsRunning = false;
            Clear();
            Finish($"\"What a feed! {Score} points, with {Left:0.0} s to spare\"");
        }
    }

    private void Begin()
    {
        Clear();
        IsRunning = true;
        Score = 0;
        Left = Seconds;
        _nextWave = 0;
        _lastWave = -99f;
        _random.Seed = (ulong)Seed;
        Vector3 toSea = -Along(_length / 2f).Inland;
        Level.ReturnTo(_buddy.GlobalPosition with { Y = GlobalPosition.Y + 0.1f } + GlobalBasis * toSea * 2.5f, GlobalBasis * toSea, "Caplin");
    }

    private void Stop(string why)
    {
        if (!IsRunning)
            return;
        IsRunning = false;
        Clear();
        Say(why, 5);
    }

    private void Clear()
    {
        foreach (Node3D thing in _things)
            if (IsInstanceValid(thing) && thing is not RollingFish { IsCaught: true })
                thing.QueueFree();
        _things.Clear();
    }

    private void Wave()
    {
        float half = WaveWide / 2f, middle;
        do
            middle = _random.RandfRange(half, _length - half);
        while (Mathf.Abs(middle - _lastWave) < Mathf.Min(Apart, _length / 3f));
        _lastWave = middle;
        Swell(middle);
        for (int i = 0; i < FishInWave; i++)
        {
            // Spread evenly, so that they do not lie on top of each other.
            var (edge, inland) = Along(middle + WaveWide * ((i + _random.RandfRange(0.2f, 0.8f)) / FishInWave - 0.5f));
            float luck = _random.Randf();
            var kind = luck < GoldShare ? RollingFish.Kind.Gold : luck < GoldShare + SculpinShare ? RollingFish.Kind.Sculpin : RollingFish.Kind.Silver;
            var fish = RollingFish.Make(kind, edge, inland, _random.RandfRange(1.8f, UpTheSand), Stay + _random.RandfRange(-0.4f, 0.4f), SeaHeight);
            AddChild(fish);
            _things.Add(fish);
        }
    }

    // The water: a hump that comes in from the sea and shows where to run, then foam that slides up the sand and back.
    private void Swell(float middle)
    {
        var (edge, inland) = Along(middle);
        var wave = new Node3D { Position = edge, Rotation = new Vector3(0f, Mathf.Atan2(inland.X, inland.Z), 0f) };
        var hump = new MeshInstance3D
        {
            Mesh = new CapsuleMesh { Radius = 1.1f, Height = WaveWide + 2f, RadialSegments = 12, Rings = 4 }, Rotation = new Vector3(0f, 0f, Mathf.Pi / 2f),
            Position = new Vector3(0f, SeaHeight - 0.2f, -16f), MaterialOverride = new StandardMaterial3D { AlbedoColor = new Color("bfeaf5"), Roughness = 0.3f }
        };
        var foam = new MeshInstance3D
        {
            Mesh = new BoxMesh { Size = new Vector3(WaveWide + 1f, 0.06f, 1f) }, Position = new Vector3(0f, 0.05f, 0f), Scale = new Vector3(1f, 1f, 0.01f), Visible = false,
            MaterialOverride = new StandardMaterial3D { AlbedoColor = new Color(0.93f, 0.98f, 1f, 0.75f), Transparency = BaseMaterial3D.TransparencyEnum.Alpha }
        };
        wave.AddChild(hump);
        wave.AddChild(foam);
        AddChild(wave);
        _things.Add(wave);
        void Reach(float far)
        {
            foam.Scale = foam.Scale with { Z = far };
            foam.Position = foam.Position with { Z = far / 2f };
        }
        Tween tween = wave.CreateTween();
        tween.TweenProperty(hump, "position:z", -1.2f, RollingFish.SwimTime);
        tween.TweenCallback(Callable.From(() => { hump.Visible = false; foam.Visible = true; }));
        tween.TweenMethod(Callable.From<float>(Reach), 0.01f, UpTheSand + 1f, RollingFish.RollTime).SetEase(Tween.EaseType.Out).SetTrans(Tween.TransitionType.Quad);
        tween.TweenMethod(Callable.From<float>(Reach), UpTheSand + 1f, 0.01f, Stay * 0.7f).SetEase(Tween.EaseType.In).SetTrans(Tween.TransitionType.Quad);
        tween.TweenCallback(Callable.From(wave.QueueFree));
    }

    // A place on the water's edge, so many metres along it, and the way up the sand there.
    private (Vector3 Edge, Vector3 Inland) Along(float far)
    {
        int i = 1;
        while (i < Shore.Length - 1 && far > Shore[i].DistanceTo(Shore[i - 1]))
            far -= Shore[i].DistanceTo(Shore[i++ - 1]);
        Vector3 way = Shore[i] - Shore[i - 1];
        Vector3 edge = Shore[i - 1] + way * Mathf.Clamp(far / way.Length(), 0f, 1f);
        Vector3 inland = way.Cross(Vector3.Up).Normalized();
        return (edge, inland.Dot(_buddy.Position - edge) < 0f ? -inland : inland);
    }

    private void Float(int points, Vector3 at)
    {
        var text = new Label3D
        {
            Text = points.ToString("+0;-0"), FontSize = 96, OutlineSize = 24, PixelSize = 0.012f, Billboard = BaseMaterial3D.BillboardModeEnum.Enabled, NoDepthTest = true,
            Modulate = points > 0 ? new Color("fff27a") : new Color("ff6a4a")
        };
        AddChild(text);
        text.GlobalPosition = at + Vector3.Up * 0.8f;
        Tween tween = text.CreateTween();
        tween.TweenProperty(text, "position:y", text.Position.Y + 1.6f, 0.8);
        tween.TweenCallback(Callable.From(text.QueueFree));
    }

    // The fish themselves on the board, beside what they are worth.
    private void Rules()
    {
        _board = GetNode<Node3D>("Board");
        (RollingFish.Kind, int)[] kinds = [(RollingFish.Kind.Silver, SilverPoints), (RollingFish.Kind.Gold, GoldPoints), (RollingFish.Kind.Sculpin, SculpinPoints)];
        for (int i = 0; i < kinds.Length; i++)
        {
            float high = 3.3f - i * 1.05f;
            Node3D look = RollingFish.Look(kinds[i].Item1);
            look.Position = new Vector3(-0.8f, high, 0.45f);
            look.Scale = Vector3.One * 0.8f;
            _board.AddChild(look);
            _board.AddChild(new Label3D { Text = kinds[i].Item2.ToString("+0;-0"), FontSize = 96, OutlineSize = 20, PixelSize = 0.009f, DoubleSided = false, Position = new Vector3(0.85f, high, 0.35f) });
        }
    }
}
