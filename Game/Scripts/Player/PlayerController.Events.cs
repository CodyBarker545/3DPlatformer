using Godot;

/// <summary>Moments that sound and effects listen for. The controller only announces them.</summary>
public partial class PlayerController
{
    public enum JumpKind { Jump, Long, Somersault, WallKick, SwingLeap }

    [Signal] public delegate void JumpedEventHandler(int kind);
    /// <summary>He sprang off an enemy or its stamp.</summary>
    [Signal] public delegate void BouncedEventHandler();
    /// <summary>A hit that knocked him back.</summary>
    [Signal] public delegate void KnockedEventHandler();
    /// <summary>His feet shove off the wall below a ledge: where they were, and which way the wall faces.</summary>
    [Signal] public delegate void LedgeKickedEventHandler(Vector3 at, Vector3 outward);
    /// <summary>He lost a health or got it back.</summary>
    [Signal] public delegate void HealthChangedEventHandler(int health, int max);
    /// <summary>Out of health and done tumbling. The level puts him back at the checkpoint.</summary>
    [Signal] public delegate void DefeatedEventHandler();
}
