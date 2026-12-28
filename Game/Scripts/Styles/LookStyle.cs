using Godot;

/// <summary>One whole look for the style test: light, line, surface, color and sky together. See Docs/Archive/Look/StyleTest.md.</summary>
[GlobalClass]
public partial class LookStyle : Resource
{
    [Export] public string Title { get; set; } = "";
    [Export] public Environment Sky { get; set; }
    /// <summary>Takes the place of PaintedStep.gdshaderinc in every painted shader.</summary>
    [Export] public ShaderInclude Light { get; set; }

    /// <summary>
    /// A folder that replaces the paint instead of the light. A shader there takes the place of the game's shader with the same
    /// file name, a picture that of the picture with the same name; Frog, Robot and Thing are for ordinary materials.
    /// </summary>
    [Export(PropertyHint.Dir)] public string OwnPaint { get; set; } = "";
    /// <summary>Where a look with its own paint finds what its own folder lacks.</summary>
    [Export(PropertyHint.Dir)] public string SharedPaint { get; set; } = "";
    /// <summary>With OwnPaint: scenery keeps the game's own shaders and pictures under Light. Only the frog, robots and plain things use the folders.</summary>
    [Export] public bool KeepPaint { get; set; }
    /// <summary>Where the menu's comic ink slider starts. Below 0 the look has no such slider.</summary>
    [Export(PropertyHint.Range, "-1,1,0.05")] public float ComicInk { get; set; } = -1f;

    /// <summary>Drawn over the finished picture, under the menus. Empty for none.</summary>
    [Export] public ShaderMaterial Over { get; set; }

    /// <summary>The game as it is, with every ink line taken off. Only OutlineFrog and OutlineRobots below are used with it.</summary>
    [Export] public bool InkOff { get; set; }
    /// <summary>With InkOff: the line that stays round him, in pixels at 720 lines, so he is never lost. 0 is none.</summary>
    [Export(PropertyHint.Range, "0,6,0.1")] public float OutlineFrog { get; set; }
    /// <summary>The same for the robots. Thinner than his, so he stays the strongest shape.</summary>
    [Export(PropertyHint.Range, "0,6,0.1")] public float OutlineRobots { get; set; }

    [ExportGroup("Light")]
    [Export] public Color SunColor { get; set; } = Colors.White;
    [Export(PropertyHint.Range, "0,4,0.05")] public float SunEnergy { get; set; } = 1.6f;
    [Export(PropertyHint.Range, "0,5,0.1")] public float LampEnergy { get; set; } = 1f;
    [Export(PropertyHint.Range, "0.5,2,0.05")] public float LampReach { get; set; } = 1f;

    [ExportGroup("Surface")]
    /// <summary>No brush strokes at all: each part is one plain color.</summary>
    [Export] public bool FlatPaint { get; set; }
    /// <summary>How far small marks are blurred out of the frog's and robots' pictures. 0 keeps them.</summary>
    [Export(PropertyHint.Range, "0,5,0.25")] public float ActorSmooth { get; set; }
    /// <summary>How much of the skin's wrinkles and the sweater's knit the light finds.</summary>
    [Export(PropertyHint.Range, "0,2,0.05")] public float ActorBumps { get; set; }
    /// <summary>A light only the frog and robots get. It follows the camera, so they always stand out.</summary>
    [Export(PropertyHint.Range, "0,1,0.05")] public float ActorLight { get; set; }
    /// <summary>What the robots' bodies are made of in this look. Their eyes and lamps keep their color.</summary>
    [Export] public Color RobotMetal { get; set; } = new(0.7f, 0.75f, 0.8f);
    /// <summary>Only the floor boards lose their strokes.</summary>
    [Export] public bool QuietFloor { get; set; }

    [ExportGroup("Line")]
    /// <summary>Width of the line round scenery, in pixels at 720 lines. 0 is none.</summary>
    [Export(PropertyHint.Range, "0,6,0.1")] public float SceneryInk { get; set; }
    /// <summary>0 is an even line, 1 swells a little, 2 is a loose brush.</summary>
    [Export(PropertyHint.Range, "0,3,0.1")] public float InkWild { get; set; } = 1f;
    /// <summary>The same for the frog and the robots.</summary>
    [Export(PropertyHint.Range, "0,6,0.1")] public float ActorInk { get; set; } = 2f;
    [Export(PropertyHint.Range, "0,2,0.05")] public float EdgeLight { get; set; } = 0.55f;

    [ExportGroup("Shape")]
    /// <summary>Degrees the far sheds and cliffs lean, turn about. Only things he can never reach.</summary>
    [Export(PropertyHint.Range, "0,20,0.5")] public float ShoreLean { get; set; }
    [Export(PropertyHint.Range, "0.5,2,0.05")] public float ShoreStretch { get; set; } = 1f;
    /// <summary>How far CrookedShapes bends the wharf when this look is picked. Below 0 leaves it alone.</summary>
    [Export(PropertyHint.Range, "-1,1.5,0.05")] public float Crooked { get; set; } = -1f;

    [ExportGroup("Water")]
    /// <summary>Leaves the sea and puddles as the game has them. The colors below are then unused.</summary>
    [Export] public bool KeepSea { get; set; }
    [Export] public Color WaterDeep { get; set; }
    [Export] public Color WaterShallow { get; set; }
    [Export] public Color WaterCrest { get; set; }
    [Export] public Color WaterFoam { get; set; }
}
