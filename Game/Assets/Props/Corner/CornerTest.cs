using System.Collections.Generic;
using Godot;

/// <summary>
/// Look test only. C swaps the new side between two colour versions, and the frog's outline becomes a soft rim of light on the new side.
/// It only puts other materials on things in this scene; no shared material is changed.
/// </summary>
public partial class CornerTest : Node
{
    [Export] public Material[] Calmer { get; set; } = [];
    /// <summary>In the same order as Calmer.</summary>
    [Export] public Material[] Natural { get; set; } = [];
    [Export] public Material OldEdge { get; set; }
    [Export] public Material Rim { get; set; }
    [Export] public NodePath PlayerPath { get; set; } = "../Player";
    [Export] public NodePath LabelPath { get; set; } = "../HUD/Colors";

    private readonly List<(MeshInstance3D Mesh, int Surface, int Which)> _worn = [];
    private readonly List<MeshInstance3D> _frog = [];
    private Node3D _player;

    public bool IsNatural { get; private set; }
    public bool OnNewSide { get; private set; }

    public override void _Ready()
    {
        _player = GetNode<Node3D>(PlayerPath);
        foreach (Node node in GetParent().FindChildren("*", "MeshInstance3D", true, false))
        {
            var mesh = (MeshInstance3D)node;
            if (_player.IsAncestorOf(mesh))
                _frog.Add(mesh);
            else
                for (int i = 0; i < (mesh.Mesh?.GetSurfaceCount() ?? 0); i++)
                    if (System.Array.IndexOf(Calmer, mesh.GetActiveMaterial(i)) is >= 0 and int which)
                        _worn.Add((mesh, i, which));
        }
        Show(false);
    }

    public override void _UnhandledInput(InputEvent @event)
    {
        if (@event is InputEventKey { Pressed: true, Echo: false, PhysicalKeycode: Key.C })
            Show(!IsNatural);
    }

    public void Show(bool natural)
    {
        IsNatural = natural;
        foreach (var (mesh, surface, which) in _worn)
            mesh.SetSurfaceOverrideMaterial(surface, natural ? Natural[which] : Calmer[which]);
        GetNode<Label>(LabelPath).Text = $"New side colours: {(natural ? "Natural" : "Calmer")}   (C to switch)";
    }

    public override void _Process(double delta)
    {
        OnNewSide = _player.GlobalPosition.X > 0f;
        // Every frame, because a hit flash puts back whatever he wore when it began.
        foreach (MeshInstance3D part in _frog)
            if (part.MaterialOverlay == (OnNewSide ? OldEdge : Rim))
                part.MaterialOverlay = OnNewSide ? Rim : OldEdge;
    }
}
