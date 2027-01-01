using Godot;

/// <summary>The boss turns up at this node once another challenge is done, and his squeezebox when he is beaten. He starts his own fight over.</summary>
public partial class BossGate : Challenge
{
    [Export] public Challenge After;
    [Export] public PackedScene Boss;
    /// <summary>What goes away when he comes, to give him room.</summary>
    [Export] public Node Clears;

    public LobsterBoss Fighter { get; private set; }

    public override void _PhysicsProcess(double delta)
    {
        if (IsDone || Fighter != null || !After.IsDone)
            return;
        Fighter = Boss.Instantiate<LobsterBoss>();
        Fighter.Destroyed += () => Finish("The company's lobster is scrap!");
        AddChild(Fighter);
        Clears?.QueueFree();
        Say("He broke in, so the company sends the boss", 6);
    }
}
