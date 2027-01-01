using System.Collections.Generic;
using Godot;

/// <summary>
/// Plays a robot's sounds from where he stands. A child of the robot: it listens to his signals,
/// his mood and his moving legs, and leaves the bang behind when he is destroyed.
/// </summary>
public partial class RobotSounds : Node3D
{
    /// <summary>Every sound started, for checks and debugging.</summary>
    [Signal] public delegate void PlayedEventHandler(StringName sound);

    [ExportGroup("Levels")]
    [Export(PropertyHint.Range, "-40,6,0.5")] public float VolumeDb { get; set; } = 0f;
    [Export(PropertyHint.Range, "-40,6,0.5")] public float TickDb { get; set; } = -8f;
    [Export(PropertyHint.Range, "-40,6,0.5")] public float HumDb { get; set; } = -10f;
    [Export(PropertyHint.Range, "1,1.5,0.01")] public float PitchRange { get; set; } = 1.06f;
    [ExportGroup("Distance")]
    /// <summary>Metres at which a sound plays at its set level. The camera is the listener.</summary>
    [Export(PropertyHint.Range, "1,30,0.5")] public float UnitSize { get; set; } = 8f;
    [Export(PropertyHint.Range, "5,80,1")] public float MaxDistance { get; set; } = 35f;

    private readonly Dictionary<StringName, AudioStreamPlayer3D> _shots = new();
    private Node3D _robot;
    private Clocker _clocker;
    private Lookout _lookout;
    private Stamper _stamper;
    private DeskFan _fan;
    private AudioStreamPlayer3D _hum;
    private Node3D _leftLeg, _rightLeg;
    private float _leftRest, _rightRest;
    private FootContact _left, _right;
    private StamperBrain.Mood _mood;

    public override void _Ready()
    {
        _robot = GetParent<Node3D>();
        switch (_robot)
        {
            case Clocker clocker:
                _clocker = clocker;
                Add("clock_notice", VolumeDb);
                Add("clock_tick", TickDb);
                _leftLeg = clocker.GetNode<Node3D>("Visual/Model/LeftLeg");
                _rightLeg = clocker.GetNode<Node3D>("Visual/Model/RightLeg");
                _leftRest = _leftLeg.Position.Y;
                _rightRest = _rightLeg.Position.Y;
                clocker.Startled += () => Play("clock_notice");
                clocker.Destroyed += Burst;
                break;
            case Lookout lookout:
                _lookout = lookout;
                Add("lamp_startle", VolumeDb);
                StartHum();
                lookout.Startled += () => Play("lamp_startle");
                lookout.Destroyed += Burst;
                break;
            case Stamper stamper:
                _stamper = stamper;
                Add("stamp_heave", VolumeDb);
                Add("stamp_block", VolumeDb);
                // The smack and its wave come from where the stamp lands.
                var ahead = new Vector3(0f, 0.3f, -Stamper.StampAhead);
                Add("stamp_smack", VolumeDb).Position = ahead;
                Add("stamp_wave", VolumeDb).Position = ahead;
                stamper.Slammed += () => { Play("stamp_smack"); Play("stamp_wave"); };
                stamper.Blocked += () => Play("stamp_block");
                stamper.Destroyed += Burst;
                break;
            case DeskFan fan:
                // Borrowed from the Lookout and Stamper until it has its own.
                _fan = fan;
                Add("stamp_heave", VolumeDb);
                Add("stamp_block", VolumeDb);
                StartHum();
                fan.WoundUp += () => Play("stamp_heave");
                fan.Blocked += () => Play("stamp_block");
                fan.Destroyed += Burst;
                break;
            case CoffeeMachine machine:
                // Borrowed from the Lookout and Stamper until it has its own.
                Add("lamp_startle", VolumeDb);
                Add("stamp_block", VolumeDb);
                machine.Boiled += () => Play("lamp_startle");
                machine.Blocked += () => Play("stamp_block");
                machine.Destroyed += Burst;
                break;
            case Stapler stapler:
                // Borrowed from the Stamper until it has its own.
                Add("stamp_heave", VolumeDb);
                Add("stamp_block", VolumeDb);
                stapler.Crouched += () => Play("stamp_heave");
                stapler.Snapped += () => Play("stamp_block");
                stapler.Blocked += () => Play("stamp_block");
                stapler.Destroyed += Burst;
                break;
            case Swivel swivel:
                // Borrowed from the others until it has its own.
                Add("clock_notice", VolumeDb);
                Add("stamp_block", VolumeDb);
                swivel.WoundUp += () => Play("clock_notice");
                swivel.Bonked += () => Play("stamp_block");
                swivel.Blocked += () => Play("stamp_block");
                swivel.Destroyed += Burst;
                break;
        }
    }

    private void StartHum()
    {
        _hum = new AudioStreamPlayer3D
        {
            Name = "Hum", Stream = SoundBank.Loop("lamp_hum"), Bus = SoundBank.Sfx,
            VolumeDb = HumDb, UnitSize = UnitSize * 0.5f, MaxDistance = MaxDistance * 0.5f
        };
        AddChild(_hum);
        _hum.Play();
    }

    private AudioStreamPlayer3D Make(string name, float volumeDb) => new()
    {
        Name = name, Stream = SoundBank.Takes(name, PitchRange), Bus = SoundBank.Sfx,
        VolumeDb = volumeDb, UnitSize = UnitSize, MaxDistance = MaxDistance, MaxPolyphony = 2
    };

    private AudioStreamPlayer3D Add(string name, float volumeDb)
    {
        AudioStreamPlayer3D player = Make(name, volumeDb);
        AddChild(player);
        return _shots[name] = player;
    }

    private void Play(StringName name)
    {
        _shots[name].Play();
        EmitSignal(SignalName.Played, name);
    }

    // The robot is freed this tick, so the bang is left with whatever holds him.
    private void Burst()
    {
        AudioStreamPlayer3D bang = Make("robot_burst", VolumeDb);
        Vector3 position = GlobalPosition + Vector3.Up * 0.6f;
        _robot.GetParent().AddChild(bang);
        bang.GlobalPosition = position;
        bang.Finished += bang.QueueFree;
        bang.Play();
        EmitSignal(SignalName.Played, new StringName("robot_burst"));
    }

    public override void _Process(double delta)
    {
        if (_clocker != null && !_clocker.IsDying)
        {
            bool walking = new Vector2(_clocker.Velocity.X, _clocker.Velocity.Z).Length() > 0.1f;
            bool left = _left.Update(_leftLeg.Position.Y - _leftRest, 0.03f, 0.005f);
            bool right = _right.Update(_rightLeg.Position.Y - _rightRest, 0.03f, 0.005f);
            if (walking && (left || right))
                Play("clock_tick");
        }
        else if (_lookout != null)
        {
            // The propeller winds up with his fright and idles while he dozes.
            float pitch = _lookout.Mood switch
            {
                LookoutBrain.Mood.Doze => 0.8f,
                LookoutBrain.Mood.Startled => 1.45f,
                _ => 1.05f
            };
            _hum.PitchScale = Mathf.MoveToward(_hum.PitchScale, pitch, (float)delta * 3f);
            if (_lookout.IsDying)
                _hum.Stop();
        }
        else if (_fan != null)
        {
            bool blowing = _fan.Mood is DeskFanBrain.Mood.WindUp or DeskFanBrain.Mood.Blow;
            _hum.PitchScale = Mathf.MoveToward(_hum.PitchScale, blowing ? 1.7f : 0.6f, (float)delta * 1.5f);
            if (_fan.IsDying)
                _hum.Stop();
        }
        else if (_stamper != null && _stamper.Mood != _mood)
        {
            _mood = _stamper.Mood;
            if (_mood == StamperBrain.Mood.Raise)
                Play("stamp_heave");
        }
    }
}
