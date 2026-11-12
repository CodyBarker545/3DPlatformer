using System.Collections.Generic;

/// <summary>One registry per blast, shared across every collider belonging to a target.</summary>
public sealed class ShotHitRegistry
{
    private readonly HashSet<ulong> _targets = new();
    public int Count => _targets.Count;
    public bool Contains(ulong target) => _targets.Contains(target);
    public bool TryRegister(ulong target) => _targets.Add(target);
}
