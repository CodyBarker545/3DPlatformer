using Godot;

/// <summary>One sky for the style test, with the sun, shade, fog and sea that belong to it. Any style can wear any sky.</summary>
[GlobalClass]
public partial class LookSky : Resource
{
    [Export] public string Title { get; set; } = "";

    /// <summary>Draws the sky in place of the painted storm. It must take the same color names. Empty keeps the painted one.</summary>
    [Export] public Shader Paint { get; set; }
    /// <summary>Only for the regular sky: how much of it is cloud.</summary>
    [Export(PropertyHint.Range, "0,1,0.05")] public float Cloudy { get; set; } = 0.45f;

    [ExportGroup("Clouds")]
    [Export] public Color Dark { get; set; }
    [Export] public Color Middle { get; set; }
    [Export] public Color Light { get; set; }
    [Export] public Color Crest { get; set; }
    [Export] public Color Horizon { get; set; }
    [Export] public Color NearSun { get; set; }

    [ExportGroup("Light")]
    [Export] public Color SunColor { get; set; } = Colors.White;
    [Export(PropertyHint.Range, "0,4,0.05")] public float SunEnergy { get; set; } = 1.6f;
    /// <summary>The color of everything the sun does not reach. The style decides how deep it is.</summary>
    [Export] public Color Shade { get; set; }
    [Export(PropertyHint.Range, "0.2,3,0.05")] public float ShadeAmount { get; set; } = 1f;
    [Export(PropertyHint.Range, "0,5,0.1")] public float LampEnergy { get; set; } = 1f;

    [ExportGroup("Distance")]
    [Export] public Color Fog { get; set; }
    /// <summary>Times the style's own fog.</summary>
    [Export(PropertyHint.Range, "0,5,0.1")] public float FogAmount { get; set; } = 1f;

    [ExportGroup("Water")]
    [Export] public Color WaterDeep { get; set; }
    [Export] public Color WaterShallow { get; set; }
    [Export] public Color WaterCrest { get; set; }
    [Export] public Color WaterFoam { get; set; }
}
