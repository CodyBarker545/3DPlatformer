using Godot;

/// <summary>
/// A platform that goes round a point or swings about it: wheel cars, hanging crates, clock hands, rollers.
/// AnimatableBody3D supplies its speed to riders, also when it turns on the spot.
/// </summary>
public partial class TurningPlatform : AnimatableBody3D
{
    /// <summary>The point it turns about, in metres from where it is placed.</summary>
    [Export] public Vector3 Pivot;
    [Export] public Vector3 Axis = Vector3.Up;
    /// <summary>One turn, or one swing there and back. Negative goes the other way.</summary>
    [Export] public float SecondsPerTurn = 12f;
    /// <summary>How far it swings to each side of where it is placed. 0 goes all the way round.</summary>
    [Export(PropertyHint.Range, "0,170,1")] public float SwingDegrees;
    /// <summary>Where in its turn or swing it begins, 0 to 1.</summary>
    [Export(PropertyHint.Range, "0,1,0.01")] public float Phase;
    /// <summary>On, it stays level like the car of a big wheel. Off, it turns with its arm like a clock hand.</summary>
    [Export] public bool StaysUpright = true;
    /// <summary>Rests this many times a turn, evenly spread, like a ticking hand. 0 turns smoothly.</summary>
    [Export(PropertyHint.Range, "0,24,1")] public int Stops;
    /// <summary>Length of each rest, taken out of the time for one turn.</summary>
    [Export] public float StopSeconds;
    /// <summary>Something to look at that turns with it, such as spokes or a cable. Place it at the pivot.</summary>
    [Export] public Node3D Arm;

    private Transform3D _rest;
    private Basis _armRest;
    private double _elapsed;

    public override void _Ready()
    {
        _rest = Transform;
        if (Arm != null)
            _armRest = Arm.Basis;
        // The transform is updated in physics, so it must not also be deferred to physics.
        SyncToPhysics = false;
        Turn();
    }

    public override void _PhysicsProcess(double delta)
    {
        _elapsed += delta;
        Turn();
    }

    private void Turn()
    {
        if (Mathf.IsZeroApprox(SecondsPerTurn) || Axis.IsZeroApprox())
            return;
        double turns = Mathf.PosMod(_elapsed / SecondsPerTurn + Phase, 1.0);
        float angle = SwingDegrees > 0f
            ? Mathf.DegToRad(SwingDegrees) * Mathf.Sin((float)turns * Mathf.Tau)
            : (float)WithStops(turns) * Mathf.Tau;
        var turn = new Basis(Axis.Normalized(), angle);
        Transform = new Transform3D(StaysUpright ? _rest.Basis : turn * _rest.Basis, _rest.Origin + Pivot - turn * Pivot);
        if (Arm != null)
            Arm.Basis = turn * _armRest;
    }

    private double WithStops(double turns)
    {
        if (Stops <= 0)
            return turns;
        double leg = turns * Stops;
        double rest = Mathf.Clamp(StopSeconds * Stops / Mathf.Abs(SecondsPerTurn), 0.0, 0.95);
        double part = Mathf.Clamp((leg - Mathf.Floor(leg) - rest) / (1.0 - rest), 0.0, 1.0);
        return (Mathf.Floor(leg) + part * part * (3.0 - 2.0 * part)) / Stops;
    }
}
