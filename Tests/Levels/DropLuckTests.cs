using Xunit;

public class DropLuckTests
{
    [Theory]
    [InlineData(0f, 0.25f, true)]
    [InlineData(0.24f, 0.25f, true)]
    [InlineData(0.25f, 0.25f, false)]
    [InlineData(0f, 0f, false)]
    [InlineData(0.99f, 1f, true)]
    public void DropsWhenTheRollIsUnderTheChance(float roll, float chance, bool drops) =>
        Assert.Equal(drops, new DropLuck().Next(roll, chance, 4));

    [Fact]
    public void TheFourthRobotInARowAlwaysLeavesOne()
    {
        var luck = new DropLuck();
        var drops = Enumerable.Range(0, 9).Select(_ => luck.Next(0.9f, 0.25f, 4));
        Assert.Equal([false, false, false, true, false, false, false, true, false], drops);
    }

    [Fact]
    public void ALuckyDropStartsTheCountAgain()
    {
        var luck = new DropLuck();
        luck.Next(0.9f, 0.25f, 3);
        luck.Next(0.9f, 0.25f, 3);
        Assert.True(luck.Next(0.1f, 0.25f, 3));
        Assert.False(luck.Next(0.9f, 0.25f, 3));
    }

    [Fact]
    public void ZeroLeavesItToLuck()
    {
        var luck = new DropLuck();
        Assert.DoesNotContain(true, Enumerable.Range(0, 50).Select(_ => luck.Next(0.9f, 0.25f, 0)));
    }
}
