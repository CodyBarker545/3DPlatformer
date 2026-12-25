using System.Collections.Generic;
using Godot;

/// <summary>Remembers every robot in a level so a defeat can put them all back. Skips robots that already come back on their own.</summary>
public sealed class RobotReset
{
    private readonly List<(Node Parent, Node Fresh)> _robots = new();

    /// <summary>Call from the level's _EnterTree, before the robots start up and add parts to themselves.</summary>
    public RobotReset(Node level) => Remember(level);

    private void Remember(Node node)
    {
        foreach (Node child in node.GetChildren())
        {
            if (child is RobotRespawner or LobsterBoss)
                continue;
            if (child.HasSignal(Clocker.SignalName.Destroyed))
                _robots.Add((node, child.Duplicate()));
            else
                Remember(child);
        }
    }

    public void PutBack()
    {
        foreach ((Node parent, Node fresh) in _robots)
        {
            if (parent.GetNodeOrNull(fresh.Name.ToString()) is Node old)
            {
                parent.RemoveChild(old);
                old.QueueFree();
            }
            parent.AddChild(fresh.Duplicate());
        }
    }

    public void Free()
    {
        foreach ((_, Node fresh) in _robots)
            fresh.Free();
        _robots.Clear();
    }
}
