using Godot;

/// <summary>Something the tongue catches or bounces off. Anything without this gets the normal pull.</summary>
public interface ITongueTarget
{
    /// <summary>Returns true if the tongue holds: the frog then zips to <see cref="TonguePerch"/>. False if the hit was blocked.</summary>
    /// <param name="direction">The way the shot was travelling.</param>
    bool TakeTongueHit(Vector3 direction);

    /// <summary>Where the frog's feet arrive.</summary>
    Vector3 TonguePerch { get; }
}
