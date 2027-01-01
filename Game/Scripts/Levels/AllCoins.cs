/// <summary>The squeezebox for every coin in the level. Coins of a Coin dash are not among them.</summary>
public partial class AllCoins : Challenge
{
    public override void _PhysicsProcess(double delta)
    {
        if (!IsDone && Level.TotalMarkers > 0 && Level.CollectedMarkers == Level.TotalMarkers)
            Finish($"All {Level.TotalMarkers} coins! Something woke up in the square");
    }
}
