using System;
using Godot;

/// <summary>
/// Every robot destroyed this session. The ending needs it (Docs/Enemies.md), so count from the first level
/// and never show it to the player. Not saved yet; that comes with the save system.
/// </summary>
public static class RobotTally
{
    public static int Destroyed { get; private set; }

    /// <summary>A robot was just destroyed, and is still where it was. Healing drops listen.</summary>
    public static event Action<Node3D> RobotDestroyed;

    public static void Add(Node3D robot = null)
    {
        Destroyed++;
        if (robot != null)
            RobotDestroyed?.Invoke(robot);
    }
}
