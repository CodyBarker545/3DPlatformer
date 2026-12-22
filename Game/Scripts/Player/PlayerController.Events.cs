using Godot;

/// <summary>Moments that sound and effects listen for. The controller only announces them.</summary>
public partial class PlayerController
{
    public enum JumpKind { Jump, Long, Somersault, WallKick }

    [Signal] public delegate void JumpedEventHandler(int kind);
    /// <summary>He sprang off an enemy or its stamp.</summary>
    [Signal] public delegate void BouncedEventHandler();
    /// <summary>A hit that knocked him back.</summary>
    [Signal] public delegate void KnockedEventHandler();
}
