/// <summary>
/// Every robot destroyed this session. The ending needs it (Docs/Enemies.md), so count from the first level
/// and never show it to the player. Not saved yet; that comes with the save system.
/// </summary>
public static class RobotTally
{
    public static int Destroyed { get; private set; }

    public static void Add() => Destroyed++;
}
