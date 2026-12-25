using Godot;

/// <summary>Puts the dark outline around everything solid under a node. The frog gets his from EdgeLight.tres.</summary>
public static class Ink
{
    public static void Outline(Node model)
    {
        var ink = GD.Load<Material>("res://Assets/Materials/Ink.tres");
        foreach (Node part in model.FindChildren("*", "MeshInstance3D", true, false))
            ((MeshInstance3D)part).MaterialOverlay = ink;
    }
}
