using Godot;

/// <summary>Stationary damageable capsule for weapon tests. No AI or input.</summary>
public partial class TestEnemy : CharacterBody3D, IDamageable
{
    [Export] public string DisplayName { get; set; } = "Test enemy";
    [Export(PropertyHint.Range, "1,20,1")] public float MaximumHealth { get; set; } = 3;
    // Preserve existing weapon damage: its default 25 units remove one test HP.
    [Export(PropertyHint.Range, "0.1,100,0.1")] public float DamageUnitsPerHP { get; set; } = 25;
    [Export] public float KnockbackSpeed { get; set; } = 3;
    [Export] public float GroundDrag { get; set; } = 14;
    [Export] public float Gravity { get; set; } = 24;
    public float Health { get; private set; }
    public int HitsReceived { get; private set; }
    public bool CanReceiveDamage => Health > 0;
    public bool IsDying { get; private set; }
    public bool IsFlashing => _flash > 0;
    private float _flash;
    private MeshInstance3D _mesh;
    private Label3D _label;
    private StandardMaterial3D _material;
    private static readonly Color Red = new(1f, .025f, .025f);

    public override void _Ready()
    {
        Health = MaximumHealth;
        _mesh = GetNode<MeshInstance3D>("Mesh");
        _label = GetNode<Label3D>("HealthLabel");
        _material = (StandardMaterial3D)_mesh.MaterialOverride.Duplicate();
        _mesh.MaterialOverride = _material;
        UpdateLabel();
    }

    void IDamageable.ReceiveDamage(in AttackHit hit)
    {
        if (!CanReceiveDamage || hit.Damage <= 0) return;
        Health = Mathf.Max(0, Health - hit.Damage / Mathf.Max(.1f, DamageUnitsPerHP));
        HitsReceived++;
        _flash = .12f;
        Vector3 away = GlobalPosition - hit.Origin;
        away.Y = 0;
        if (away.LengthSquared() < .0001f) away = new Vector3(hit.Direction.X, 0, hit.Direction.Z);
        away = away.Normalized();
        Velocity += away * KnockbackSpeed;
        UpdateLabel();
        if (Health <= 0) Die();
    }

    public override void _PhysicsProcess(double delta)
    {
        Vector3 velocity = Velocity;
        velocity.X = Mathf.MoveToward(velocity.X, 0, GroundDrag * (float)delta);
        velocity.Z = Mathf.MoveToward(velocity.Z, 0, GroundDrag * (float)delta);
        velocity.Y = IsOnFloor() ? -.1f : velocity.Y - Gravity * (float)delta;
        Velocity = velocity;
        MoveAndSlide();
    }

    public override void _Process(double delta)
    {
        _flash = Mathf.Max(0, _flash - (float)delta);
        _material.AlbedoColor = IsFlashing ? Colors.White : IsDying ? new Color(.35f,.02f,.02f) : Red;
    }

    private void Die()
    {
        IsDying = true;
        _label.Text = $"{DisplayName}\nDefeated";
        // Animate only the mesh; retain a stable collision capsule until removal.
        var reaction = CreateTween().SetParallel();
        reaction.TweenProperty(_mesh, "scale", Vector3.One * .15f, .3).SetTrans(Tween.TransitionType.Quad);
        reaction.TweenProperty(_mesh, "rotation:z", Mathf.Pi * .5f, .3);
        reaction.TweenProperty(_mesh, "position:y", .2f, .3);
        reaction.Chain().TweenCallback(Callable.From(QueueFree));
    }

    private void UpdateLabel() => _label.Text = $"{DisplayName}\n{Health:0.#} / {MaximumHealth:0} HP";
}
