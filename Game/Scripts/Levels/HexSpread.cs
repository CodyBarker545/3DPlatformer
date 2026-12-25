using System.Collections.Generic;
using Godot;

/// <summary>Places on flat ground around a middle, nearest first, that all keep the same distance from each other.</summary>
public static class HexSpread
{
    private static readonly float RowHeight = Mathf.Sqrt(3f) * 0.5f;

    public static List<Vector3> Offsets(int rings, float spacing)
    {
        var offsets = new List<Vector3>();
        for (int row = -rings; row <= rings; row++)
            for (int column = -rings; column <= rings; column++)
                if (Mathf.Abs(row + column) <= rings)
                    offsets.Add(new Vector3(column + row * 0.5f, 0f, row * RowHeight) * spacing);
        offsets.Sort((a, b) => a.LengthSquared().CompareTo(b.LengthSquared()));
        return offsets;
    }
}
