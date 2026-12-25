using Godot;

public partial class PlayerController
{
    [ExportGroup("Health")]
    /// <summary>Hits he can take. The circle on screen splits into this many parts.</summary>
    [Export(PropertyHint.Range, "1,8,1")] public int MaxHealth = 3;

    /// <summary>Seconds he tumbles with no control after the last hit, before he is back at the checkpoint.</summary>
    [Export(PropertyHint.Range, "0.1,3,0.1")] public float DefeatTime = 0.9f;

    private float _defeatRemaining;

    public int Health { get; private set; }
    public bool IsDefeated => Health <= 0;
    public bool CanHeal => !IsDefeated && Health < MaxHealth;

    /// <summary>For testing: hits pass him by and falls cost nothing.</summary>
    public bool CannotBeHurt { get; set; }

    public override void _EnterTree() => Health = MaxHealth; // Before the circle reads it.

    /// <summary>Falling out of the level costs one, even while he is safe from hits. The level puts him back.</summary>
    public void TakeFall()
    {
        if (!IsDefeated && !CannotBeHurt)
            LoseHealth();
    }

    /// <summary>Gives back health. Returns false when he is full or already defeated.</summary>
    public bool Heal(int amount = 1)
    {
        if (!CanHeal || amount <= 0)
            return false;
        Health = Mathf.Min(MaxHealth, Health + amount);
        EmitSignal(SignalName.HealthChanged, Health, MaxHealth);
        return true;
    }

    /// <summary>Fills his health. The level calls this as it returns him to the checkpoint.</summary>
    public void Revive()
    {
        Health = MaxHealth;
        _hitSafeRemaining = HitSafeTime;
        EmitSignal(SignalName.HealthChanged, Health, MaxHealth);
    }

    /// <summary>The usual safe time without a hit first, for a level that puts him back somewhere dangerous.</summary>
    public void StaySafe() => _hitSafeRemaining = HitSafeTime;

    private void LoseHealth()
    {
        Health--;
        _defeatRemaining = DefeatTime;
        EmitSignal(SignalName.HealthChanged, Health, MaxHealth);
    }

    /// <summary>Counts down a defeat. Returns true on the tick he starts over.</summary>
    private bool AdvanceDefeat(float step)
    {
        if (!IsDefeated)
            return false;
        _tongueRequested = false;
        _defeatRemaining -= step;
        if (_defeatRemaining > 0f)
            return false;
        EmitSignal(SignalName.Defeated);
        if (IsDefeated) // A test scene may have no level to put him back.
            Revive();
        return true;
    }
}
