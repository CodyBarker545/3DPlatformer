using Godot;
using Xunit;

public class HexSpreadTests
{
    [Theory]
    [InlineData(0, 1)]
    [InlineData(1, 7)]
    [InlineData(3, 37)]
    public void EveryPlaceIsAFullSpacingFromTheOthers(int rings, int count)
    {
        var places = HexSpread.Offsets(rings, 2.2f);
        Assert.Equal(count, places.Count);
        for (int i = 0; i < places.Count; i++)
            for (int j = 0; j < i; j++)
                Assert.True(places[i].DistanceTo(places[j]) > 2.19f);
    }

    [Fact]
    public void TheMiddleComesFirstAndTheFarOnesLast()
    {
        var places = HexSpread.Offsets(2, 1f);
        Assert.Equal(Vector3.Zero, places[0]);
        for (int i = 1; i < places.Count; i++)
            Assert.True(places[i].Length() >= places[i - 1].Length() - 0.001f);
    }
}
