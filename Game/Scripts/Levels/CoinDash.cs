using System.Collections.Generic;
using Godot;

/// <summary>
/// A timed trail of coins that tours the level. Standing on this node starts it. The coins turn up one stretch at a time;
/// taking all of a stretch adds its seconds, shows the next and becomes the place he returns to. These coins are not counted with the level's own.
/// </summary>
public partial class CoinDash : Challenge
{
    [Export] public PackedScene Coin;

    /// <summary>Every coin in order, in this node's space.</summary>
    [Export] public Vector3[] Places = [];

    /// <summary>How many coins each stretch has, and the seconds it gives.</summary>
    [Export] public int[] Counts = [];
    [Export] public float[] Seconds = [];
    [Export(PropertyHint.Range, "0.5,5,0.1")] public float StartRadius { get; set; } = 1.8f;

    /// <summary>How near his middle, or the tip of his tongue, must come.</summary>
    [Export(PropertyHint.Range, "0.5,4,0.1")] public float Reach { get; set; } = 1.7f;
    [Export(PropertyHint.Range, "0.5,3,0.1")] public float CoinSize { get; set; } = 1.6f;

    public bool IsRunning { get; private set; }
    public int Stretch { get; private set; }
    public int Taken { get; private set; }
    public double Left { get; private set; }
    public double Elapsed { get; private set; }

    /// <summary>The coins still to take in this stretch.</summary>
    public int Showing => _coins.Count;

    private readonly List<Node3D> _coins = [];
    private TongueGrapple _tongue;
    private AudioStreamPlayer _tick;
    private Vector3 _stood;
    private bool _armed = true;

    public override void _Ready()
    {
        base._Ready();
        _tongue = Player.GetNode<TongueGrapple>("TongueGrapple");
        _tick = new AudioStreamPlayer { Stream = SoundBank.Takes("mote", 1.01f), Bus = SoundBank.Sfx };
        AddChild(_tick);
    }

    public override void _PhysicsProcess(double delta)
    {
        if (IsDone)
            return;
        bool onPad = Player.IsOnFloor() && ToLocal(Player.GlobalPosition).Length() < StartRadius;
        if (!IsRunning)
        {
            if (!onPad)
                _armed = true;
            else if (_armed)
                Begin();
            return;
        }

        Elapsed += delta;
        Left -= delta;
        if (Player.IsOnFloor())
            _stood = Player.GlobalPosition;
        Take();
        if (_coins.Count == 0 && !NextStretch())
            return;
        if (Left <= 0)
        {
            Stop();
            Say($"Out of time, {Taken} of {Places.Length} coins. Step on the pad to try again", 5);
            return;
        }
        Say($"Coin dash   {Taken} / {Places.Length}   {Left:0.0} s", 1);
    }

    private void Begin()
    {
        IsRunning = true;
        _armed = false;
        Stretch = Taken = 0;
        Left = Elapsed = 0;
        Show(0);
    }

    // False when that was the last one.
    private bool NextStretch()
    {
        Level.ReturnTo(_stood, -GlobalBasis.Z, "Coin dash");
        if (++Stretch < Counts.Length)
        {
            Show(Stretch);
            return true;
        }
        Stop();
        Finish($"All of them! The whole tour in {Elapsed:0.0} s");
        return false;
    }

    private void Stop()
    {
        IsRunning = false;
        foreach (Node3D coin in _coins)
            coin.QueueFree();
        _coins.Clear();
    }

    private void Show(int stretch)
    {
        Left += Seconds[stretch];
        int first = 0;
        for (int i = 0; i < stretch; i++)
            first += Counts[i];
        for (int i = 0; i < Counts[stretch]; i++)
        {
            var coin = Coin.Instantiate<Node3D>();
            coin.Position = Places[first + i];
            coin.Scale = Vector3.One * CoinSize;
            AddChild(coin);
            _coins.Add(coin);
        }
    }

    private void Take()
    {
        Vector3 middle = Player.GlobalPosition + Vector3.Up * 0.9f;
        bool isOut = _tongue.IsExtending || _tongue.IsAttached;
        for (int i = _coins.Count - 1; i >= 0; i--)
        {
            Vector3 at = _coins[i].GlobalPosition;
            if (at.DistanceTo(middle) > Reach && !(isOut && at.DistanceTo(_tongue.Tip) < Reach))
                continue;
            _coins[i].QueueFree();
            _coins.RemoveAt(i);
            Taken++;
            _tick.PitchScale = 1f + Taken % 8 * 0.06f;
            _tick.Play();
        }
    }
}
