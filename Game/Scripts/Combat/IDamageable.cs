using Godot;

public readonly record struct AttackHit(float Damage, ulong ShotId, Node Attacker,
    Vector3 Origin, Vector3 Direction, Vector3 Point);

/// <summary>Implement on a collider or one of its ancestor nodes.</summary>
public interface IDamageable
{
    bool CanReceiveDamage { get; }
    void ReceiveDamage(in AttackHit hit);
}
