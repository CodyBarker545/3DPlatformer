/// <summary>Turns the height of an animated part into single hits: lift it, then it must come down.</summary>
public struct FootContact
{
    private bool _lifted;

    /// <returns>True on the tick it comes down.</returns>
    public bool Update(float height, float liftAbove, float contactBelow)
    {
        if (height > liftAbove)
            _lifted = true;
        else if (_lifted && height <= contactBelow)
        {
            _lifted = false;
            return true;
        }
        return false;
    }

    public void Reset() => _lifted = false;
}
