using Godot;

/// <summary>Stationary practice target: health, hit flash and label; no AI.</summary>
public partial class DreamPulseTestTarget : Area3D, IDamageable
{
    [Export] public float MaximumHealth { get; set; } = 100;
    public float Health { get; private set; }
    public int HitsReceived { get; private set; }
    public bool CanReceiveDamage => Health > 0;
    public ulong LastShotId { get; private set; }
    private float _flash;
    private StandardMaterial3D _material;
    public override void _Ready()
    {
        Health = MaximumHealth;
        var mesh = GetNodeOrNull<MeshInstance3D>("Mesh");
        if (mesh != null)
        {
            _material = new StandardMaterial3D { AlbedoColor = new Color(.8f, .25f, .65f) };
            mesh.MaterialOverride = _material;
        }
        RefreshLabel();
    }
    void IDamageable.ReceiveDamage(in AttackHit hit)
    {
        if (!CanReceiveDamage) return;
        Health = Mathf.Max(0, Health - Mathf.Max(0, hit.Damage));
        HitsReceived++;
        LastShotId = hit.ShotId;
        _flash = .15f;
        RefreshLabel();
    }
    public override void _Process(double delta)
    {
        _flash = Mathf.Max(0, _flash - (float)delta);
        if (_material != null) _material.AlbedoColor = _flash > 0 ? Colors.White : Health > 0 ? new Color(.8f,.25f,.65f) : new Color(.15f,.15f,.15f);
    }
    private void RefreshLabel()
    {
        var label = GetNodeOrNull<Label3D>("HealthLabel");
        if (label != null) label.Text = Health > 0 ? $"Dream Pulse target\n{Health:0} / {MaximumHealth:0}" : "Target depleted";
    }
}
