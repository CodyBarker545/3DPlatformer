/// <summary>Decides which robots leave something behind. Luck, but never a long dry run.</summary>
public sealed class DropLuck
{
    private int _misses;

    /// <summary>Call once for each robot. Roll is random from 0 to 1. Every sureAfter-th robot in a row without one gives one for certain; 0 leaves it to luck.</summary>
    public bool Next(float roll, float chance, int sureAfter)
    {
        _misses++;
        if (roll >= chance && (sureAfter <= 0 || _misses < sureAfter))
            return false;
        _misses = 0;
        return true;
    }
}
