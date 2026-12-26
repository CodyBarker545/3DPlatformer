using Godot;

/// <summary>Puts the dark outline around everything solid under a node. The frog gets his from EdgeLight.tres.</summary>
public static class Ink
{
    /// <summary>Puts paint on every part that wears the model's own picture. Eyes and dials keep theirs.</summary>
    public static void Paint(Node model, Material paint)
    {
        if (paint == null)
            return;
        foreach (Node node in model.FindChildren("*", "MeshInstance3D", true, false))
        {
            var part = (MeshInstance3D)node;
            for (int i = 0; i < part.Mesh.GetSurfaceCount(); i++)
                if (part.Mesh.SurfaceGetMaterial(i) is BaseMaterial3D { AlbedoTexture: not null })
                    part.SetSurfaceOverrideMaterial(i, paint);
        }
    }

    public static void Outline(Node model, Material edge = null)
    {
        Material ink = edge ?? GD.Load<Material>("res://Assets/Materials/Ink.tres");
        foreach (Node part in model.FindChildren("*", "MeshInstance3D", true, false))
            ((MeshInstance3D)part).MaterialOverlay = ink;
    }
}
