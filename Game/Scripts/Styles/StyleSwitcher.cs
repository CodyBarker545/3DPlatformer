using System.Collections.Generic;
using Godot;

/// <summary>
/// Style test only. Dresses the whole level in a look and puts a sky over it; look 0 puts everything back. The art menu (F2) picks them.
/// It works on copies made while playing, so no scene, material or shader on disk changes, and nothing that can be stood on moves.
/// </summary>
public partial class StyleSwitcher : Node
{
    private const string PaintedSea = "res://Assets/Materials/HarbourWater.gdshader";
    private const string EdgeLine = "res://Assets/Materials/EdgePaint.gdshader";
    private const string PaintedStep = "res://Assets/Materials/PaintedStep.gdshaderinc";

    [Export] public LookStyle[] Styles { get; set; } = [];
    /// <summary>Lamps that are strong already are not pushed past this.</summary>
    [Export] public float BrightestLamp { get; set; } = 9f;
    [Export] public LookSky[] Skies { get; set; } = [];

    private readonly List<(Node Node, StringName Property, Variant Before)> _changed = [];
    private readonly Dictionary<(Material, Cast), Material> _dressed = [];
    private readonly Dictionary<Shader, Shader> _shaders = [];
    private readonly List<Resource> _made = [];
    private readonly List<Node> _arrived = [];
    private readonly List<(ShaderMaterial Material, string Name, Variant Before)> _shared = [];
    private Node _level;
    private ImageTexture _plain, _plainRock;

    /// <summary>0 is the game as it is; 1 and up are the test styles.</summary>
    public int Current { get; private set; }

    /// <summary>0 is the sky each look brings itself; 1 and up are the test skies.</summary>
    public int CurrentSky { get; set; }

    private ColorRect _over;

    public override void _Ready()
    {
        // Below layer 0, so the 3D picture gets drawn over and the health ring and menus do not.
        var under = new CanvasLayer { Layer = -1 };
        _over = new ColorRect { MouseFilter = Control.MouseFilterEnum.Ignore, Visible = false };
        _over.SetAnchorsPreset(Control.LayoutPreset.FullRect);
        under.AddChild(_over);
        AddChild(under);
        _level = GetParent();
        using (Image image = Image.CreateEmpty(4, 4, true, Image.Format.Rgb8))
        {
            image.Fill(new Color(0.65f, 0f, 0f)); // An even stroke, no bare patches, no ink.
            image.GenerateMipmaps();
            _plain = ImageTexture.CreateFromImage(image);
            image.Fill(new Color(0.72f, 0.72f, 0.72f)); // The cliffs read all three colors as paint.
            image.GenerateMipmaps();
            _plainRock = ImageTexture.CreateFromImage(image);
        }
        GetTree().NodeAdded += Arrive;
    }

    public override void _ExitTree()
    {
        GetTree().NodeAdded -= Arrive;
        _seabed = null; // It goes with the level.
        Undress();
        _plain.Dispose();
        _plainRock.Dispose();
    }

    // Robots that come back after a while need the look too.
    public override void _Process(double delta)
    {
        if (_arrived.Count == 0)
            return;
        foreach (Node node in _arrived)
            if (IsInstanceValid(node) && node.IsInsideTree())
                Dress(node, Styles[Current - 1]);
        _arrived.Clear();
    }

    private void Arrive(Node node)
    {
        if (Current > 0 && node is MeshInstance3D { Mesh: { } mesh } && mesh.ResourcePath != "")
            _arrived.Add(node);
    }

    public void ShowSky(int index)
    {
        CurrentSky = index;
        Show(Current);
    }

    public void Show(int index)
    {
        Unfade();
        Undress();
        if (index != Current)
            Reshape(index > 0 ? Styles[index - 1].Crooked : -1f);
        Current = index;
        ColorFrog();
        LookSky sky = CurrentSky > 0 ? Skies[CurrentSky - 1] : null;
        if (index > 0)
            Dress(Styles[index - 1]);
        if (sky != null)
            PutUp(sky);
        if (Water > 0)
            SwapWater();
        if (FrogLine != null || RobotLine != null || index > 0 && Styles[index - 1].InkOff)
            Outline(FrogLineNow, RobotLineNow);
        if (Colors != 1f && _level.GetNode("WorldEnvironment") is WorldEnvironment world)
        {
            var air = Keep((Environment)world.Environment.Duplicate());
            air.AdjustmentSaturation *= Colors;
            Change(world, "environment", air);
        }
    }

    /// <summary>How strong every color is, on top of any look. 1 is the look's own choice.</summary>
    public float Colors { get; set; } = 1f;

    private float? _shapeBefore;

    // Some looks are meant for crooked shapes. Leaving them gives back what was there before; the menu can still change it meanwhile.
    private void Reshape(float amount)
    {
        if (_level.GetNodeOrNull<CrookedShapes>("CrookedShapes") is not { } shapes)
            return;
        if (amount >= 0f)
        {
            _shapeBefore ??= shapes.Amount;
            if (!Mathf.IsEqualApprox(shapes.Amount, amount))
                shapes.Bend(amount);
        }
        else if (_shapeBefore is { } before)
        {
            _shapeBefore = null;
            if (!Mathf.IsEqualApprox(shapes.Amount, before))
                shapes.Bend(before);
        }
    }

    // The camera lends things a clear copy while they are in its way. Those go back first, or a copy would be taken for the thing's own paint.
    private void Unfade()
    {
        if (_level.FindChild("SeeThrough", true, false) is not SeeThrough camera || camera.GetParent() is not ThirdPersonCamera arm)
            return;
        float radius = arm.FadeRadius;
        arm.FadeRadius = 0f;
        camera._Process(0.0);
        arm.FadeRadius = radius;
    }

    /// <summary>0 is the look's own sea, 1 painted, 2 ordinary, 3 ordinary with small waves, 4 clear and sunny over a sandy floor.</summary>
    public int Water { get; private set; }

    public void ShowWater(int kind)
    {
        Water = kind;
        Show(Current);
    }

    // Keeps the colors the look or sky gave the sea, and mirrors whatever sky is up.
    private void SwapWater()
    {
        var sea = (MeshInstance3D)_level.GetNode("Water");
        var water = Keep((ShaderMaterial)(Water == 4 ? GD.Load<Material>("res://Assets/Materials/SunnyWater.tres") : sea.GetActiveMaterial(0)).Duplicate());
        if (Water == 4)
        {
            _seabed = GD.Load<PackedScene>("res://Scenes/Props/Seabed.tscn").Instantiate<Node3D>();
            _level.AddChild(_seabed);
        }
        else
            water.Shader = GD.Load<Shader>(Water == 1 ? PaintedSea : "res://Assets/Materials/RegularWater.gdshader");
        water.SetShaderParameter("height_scale", Water == 3 ? 0.35f : 1f);
        Mirror(sea, water);
    }

    // The sea shows the colors of whatever sky is up.
    private void Mirror(MeshInstance3D sea, ShaderMaterial water = null)
    {
        water ??= Keep((ShaderMaterial)sea.GetActiveMaterial(0).Duplicate());
        if (_level.GetNode("WorldEnvironment").Get("environment").As<Environment>().Sky?.SkyMaterial is ShaderMaterial sky)
        {
            Color low = sky.GetShaderParameter("far").AsColor();
            if (Water == 0) // A look's own warm horizon only tints the game's sea, or the waves turn to sand.
                low = low.Lerp(sky.GetShaderParameter("middle").AsColor(), 0.55f);
            water.SetShaderParameter("sky_low", low);
            water.SetShaderParameter("sky_high", sky.GetShaderParameter("middle"));
        }
        Change(sea, "surface_material_override/0", water);
    }

    // What the art menu sets on top of any look. Null leaves the look's own choice.
    public float? FrogLine { get; set; }
    public float? RobotLine { get; set; }
    public float? SkinColor { get; set; }
    /// <summary>The full-strength red, yellow and green he had before.</summary>
    public bool OldFrogColors { get; set; }

    private const float GameLine = 1f; // As Ink.gdshader starts.
    private const float GameSkin = 0.68f; // As FrogSkin.gdshader starts.
    private LookStyle Look => Current > 0 ? Styles[Current - 1] : null;
    public float FrogLineNow => FrogLine ?? (Look == null ? GameLine : Look.InkOff ? Look.OutlineFrog : Look.ActorInk);
    public float RobotLineNow => RobotLine ?? (Look == null ? GameLine : Look.InkOff ? Look.OutlineRobots : Look.ActorInk);
    /// <summary>How much the look is drawn in ink. Null is the look's own choice.</summary>
    public float? ComicInk { get; private set; }
    public bool HasComicInk => Look?.ComicInk >= 0f;
    public float ComicInkNow => HasComicInk ? ComicInk ?? Look.ComicInk : 0f;

    /// <summary>What such a look is made of, as its shaders name it. The menu can switch each one off.</summary>
    public static readonly (string Name, string Title)[] ComicParts = [("colored", "Colored shadows"), ("skylit", "Sky light on edges"), ("brushed", "Brushed shadow edge")];
    private readonly HashSet<string> _off = [];

    public bool PartIsOn(string name) => !_off.Contains(name);

    // Both change what is dressed already, so a slider can be dragged.
    public void DrawInk(float? amount)
    {
        ComicInk = amount;
        SetDials();
    }

    public void SwitchPart(string name, bool on)
    {
        if (on ? _off.Remove(name) : _off.Add(name))
            SetDials();
    }

    /// <summary>The surface test: the same look with other marks on the scenery. The shaders know them by number.</summary>
    public static readonly string[] Surfaces = ["Painted", "Flat", "Graphic", "Natural"];
    public int Surface { get; private set; }

    public void ShowSurface(int kind)
    {
        Surface = kind;
        SetDials();
    }

    private static int Stuff(string material) => material.GetFile() switch
    {
        "AnchorPainted.tres" or "MooringPostPainted.tres" or "PulleyPainted.tres" or "TubPainted.tres" or "BuoyPainted.tres" => 1,
        "RopeCoilPainted.tres" => 2,
        "BootPainted.tres" or "CodPainted.tres" => 3,
        _ => 0
    };

    private void SetDials()
    {
        foreach (Resource made in _made)
            if (made is ShaderMaterial paint)
                SetDials(paint);
    }

    private void SetDials(ShaderMaterial paint)
    {
        paint.SetShaderParameter("comic", ComicInkNow);
        paint.SetShaderParameter("surface", Surface);
        foreach (var (name, _) in ComicParts)
            paint.SetShaderParameter(name, PartIsOn(name) ? 1f : 0f);
    }

    public float SkinColorNow => SkinColor ?? (OldFrogColors ? 1f : GameSkin);

    private void ColorFrog()
    {
        const string frog = "res://Assets/Characters/Frog/";
        if (SkinColor != null || OldFrogColors)
            Share(frog + "FrogSkinMaterial.tres", "color_strength", SkinColorNow);
        if (!OldFrogColors)
            return;
        Share(frog + "FrogSkinMaterial.tres", "feet_shade", 1f);
        foreach (var (now, before) in new[] { ("FrogSweater", "FrogNewfie_Newfie_sweater"), ("FrogHat", "FrogNewfie_Newfie_hat") })
        {
            var cloth = GD.Load<StandardMaterial3D>($"{frog}{now}Material.tres");
            _cloth.Add((cloth, cloth.AlbedoTexture));
            cloth.AlbedoTexture = GD.Load<Texture2D>($"{frog}{before}_Color.png");
        }
    }

    private Node3D _seabed; // Only while the sunny water is up.
    private readonly List<(StandardMaterial3D Cloth, Texture2D Before)> _cloth = [];

    private void Dress(LookStyle style)
    {
        if (style.InkOff)
        {
            foreach (Node node in _level.FindChildren("*", "GeometryInstance3D", true, false))
                TakeInkOff((GeometryInstance3D)node);
            Share("res://Assets/Materials/InkScenery.tres", "pixels", 0f);
            Share("res://Assets/Materials/InkScenery.tres", "thinnest", 0f);
            return;
        }
        foreach (Node node in _level.FindChildren("*", "GeometryInstance3D", true, false))
            Dress(node, style);
        foreach (Node node in _level.FindChildren("*", "Light3D", true, false))
            Relight((Light3D)node, style);
        Change(_level.GetNode("WorldEnvironment"), "environment", style.Sky);
        if (style.SceneryInk > 0f) // The game itself has no lines on scenery since 25 December 2026.
            Share("res://Assets/Materials/InkLid.tres", "shown", 1f);
        Share("res://Assets/Materials/Ink.tres", "pixels", style.ActorInk);
        Share("res://Assets/Materials/Ink.tres", "thinnest", style.ActorInk > 0f ? 0.004f : 0f);
        Share("res://Assets/Characters/Frog/EdgeLight.tres", "strength", style.EdgeLight);
        if (style.OwnPaint != "" && style.Sky.Sky?.SkyMaterial is ShaderMaterial { Shader.ResourcePath: var dome } && dome.StartsWith("res://Assets/Styles/"))
            Mirror((MeshInstance3D)_level.GetNode("Water")); // The game's own sea is mixed for its own sky already.
        Lean(style);
        _over.Material = style.Over;
        _over.Visible = style.Over != null;
    }

    /// <summary>Hangs a sky over whatever is showing. The style's own contrast, depth of shade and thickness of fog stay.</summary>
    private void PutUp(LookSky sky)
    {
        Node world = _level.GetNode("WorldEnvironment");
        // The test skies were mixed against the old storm, so the wharf's own air starts from there.
        bool ownAir = Current == 0 || Styles[Current - 1].InkOff;
        var air = Keep((Environment)(ownAir ? GD.Load<Environment>("res://Scenes/Levels/WharfStorm.tres")
            : world.Get("environment").As<Environment>()).Duplicate());
        var paint = Keep((ShaderMaterial)air.Sky.SkyMaterial.Duplicate());
        if (sky.Paint != null)
        {
            paint.Shader = sky.Paint;
            paint.SetShaderParameter("cloudy", sky.Cloudy);
        }
        else if (!ownAir && Look.OwnPaint != "")
            paint.Shader = GD.Load<Shader>("res://Scenes/Levels/StormSky.gdshader"); // These skies were mixed for it.
        paint.SetShaderParameter("dark", sky.Dark);
        paint.SetShaderParameter("middle", sky.Middle);
        paint.SetShaderParameter("light", sky.Light);
        paint.SetShaderParameter("cream", sky.Crest);
        paint.SetShaderParameter("far", sky.Horizon);
        paint.SetShaderParameter("warm", sky.NearSun);
        var dome = Keep((Sky)air.Sky.Duplicate());
        dome.SkyMaterial = paint;
        air.Sky = dome;
        air.AmbientLightColor = sky.Shade;
        air.AmbientLightEnergy *= sky.ShadeAmount;
        air.FogLightColor = sky.Fog;
        air.FogDensity *= sky.FogAmount;
        Change(world, "environment", air);
        foreach (Node node in _level.FindChildren("*", "Light3D", true, false))
        {
            if (node is DirectionalLight3D)
            {
                Change(node, "light_color", sky.SunColor);
                Change(node, "light_energy", sky.SunEnergy);
            }
            else if (node is OmniLight3D lamp)
                Change(lamp, "light_energy", Mathf.Max(lamp.LightEnergy, Mathf.Min(lamp.LightEnergy * sky.LampEnergy, BrightestLamp)));
        }
        Node sea = _level.GetNode("Water");
        var water = Keep((ShaderMaterial)((MeshInstance3D)sea).GetActiveMaterial(0).Duplicate());
        water.SetShaderParameter("deep", sky.WaterDeep);
        water.SetShaderParameter("shallow", sky.WaterShallow);
        water.SetShaderParameter("crest", sky.WaterCrest);
        water.SetShaderParameter("foam", sky.WaterFoam);
        water.SetShaderParameter("sky_low", sky.Horizon);
        water.SetShaderParameter("sky_high", sky.Middle);
        Change(sea, "surface_material_override/0", water);
    }

    private void Undress()
    {
        _over.Visible = false;
        _over.Material = null;
        if (IsInstanceValid(_seabed))
            _seabed.Free();
        _seabed = null;
        for (int i = _changed.Count - 1; i >= 0; i--)
            if (IsInstanceValid(_changed[i].Node))
                _changed[i].Node.Set(_changed[i].Property, _changed[i].Before);
        for (int i = _shared.Count - 1; i >= 0; i--) // Backwards, because one setting can be changed twice.
            _shared[i].Material.SetShaderParameter(_shared[i].Name, _shared[i].Before);
        foreach (var (cloth, before) in _cloth)
            cloth.AlbedoTexture = before;
        _cloth.Clear();
        if (_edge != null)
            _edge.NextPass = _edgeLine;
        _edge = null;
        _edgeLine = null;
        // Let go now. Left to the garbage collector, materials can crash the game as it closes.
        foreach (Resource made in _made)
            made.Dispose();
        _changed.Clear();
        _shared.Clear();
        _made.Clear();
        _dressed.Clear();
        _shaders.Clear();
        _arrived.Clear();
    }

    private void Change(Node node, StringName property, Variant value)
    {
        _changed.Add((node, property, node.Get(property)));
        node.Set(property, value);
    }

    private void Share(string path, string name, Variant value)
    {
        var material = GD.Load<ShaderMaterial>(path);
        Variant before = material.GetShaderParameter(name);
        _shared.Add((material, name, before));
        material.SetShaderParameter(name, value);
    }

    private void Dress(Node node, LookStyle style)
    {
        var shape = (GeometryInstance3D)node;
        _who = Who(node);
        if (style.OwnPaint != "" && shape is MeshInstance3D { MaterialOverride: null } rim && rim.Mesh?.GetSurfaceCount() > 0
            && rim.GetActiveMaterial(0) is ShaderMaterial { Shader.ResourcePath: EdgeLine } || shape.MaterialOverride is ShaderMaterial { Shader.ResourcePath: EdgeLine } && style.OwnPaint != "")
            Change(shape, "visible", false); // A block that is nothing but a drawn line.
        if (shape.MaterialOverlay is ShaderMaterial { ResourcePath: "res://Assets/Materials/InkLid.tres" } lid)
            Change(shape, "material_overlay", style.SceneryInk > 0f ? lid : default);
        if (shape.MaterialOverride is { } over)
        {
            if (Dressed(over, style) is { } worn)
                Change(shape, "material_override", worn);
        }
        else if (shape is MeshInstance3D { Mesh: { } mesh } model)
        {
            for (int i = 0; i < mesh.GetSurfaceCount(); i++)
                if (model.GetActiveMaterial(i) is { } own && Dressed(own, style) is { } next)
                    Change(shape, $"surface_material_override/{i}", next);
        }
        else if (shape is CsgPrimitive3D && shape.Get("material").As<Material>() is { } solid && Dressed(solid, style) is { } painted)
            Change(shape, "material", painted);
    }

    // The frog, the robots and everything else each have their own way of being drawn.
    private enum Cast { Thing, Frog, Robot }
    private Cast _who;

    private static Cast Who(Node node)
    {
        for (; node != null; node = node.GetParent())
        {
            if (node is PlayerController)
                return Cast.Frog;
            if (node is Clocker or Lookout or Stamper)
                return Cast.Robot;
        }
        return Cast.Thing;
    }

    /// <summary>The same material in this style, or null when it should stay as it is.</summary>
    private Material Dressed(Material material, LookStyle style)
    {
        if (_dressed.TryGetValue((material, _who), out Material done))
            return done;
        Material result = material switch
        {
            StandardMaterial3D { ShadingMode: not BaseMaterial3D.ShadingModeEnum.Unshaded, Transparency: BaseMaterial3D.TransparencyEnum.Disabled } plain
                => Actor(plain.AlbedoTexture, plain.NormalTexture, plain.NormalTexture != null ? plain.RoughnessTexture : null, plain.AlbedoColor, 0f, plain.NextPass, style, plain.VertexColorUseAsAlbedo),
            ShaderMaterial { ResourcePath: "res://Assets/Characters/Frog/FrogSkinMaterial.tres" } skin
                => Actor(skin.GetShaderParameter("color_map").As<Texture2D>(), skin.GetShaderParameter("normal_map").As<Texture2D>(), skin.GetShaderParameter("surface_map").As<Texture2D>(), Godot.Colors.White, 1f, skin.NextPass, style),
            // Without a file it belongs to a script that keeps changing it, like the squeezebox.
            ShaderMaterial { ResourcePath: not "" } painted => Painted(painted, style),
            _ => null
        };
        _dressed[(material, _who)] = result;
        return result;
    }

    // For a look with a folder of its own: the shader there with this name, or null.
    private static Shader Own(LookStyle style, string name) => Find(style, name) is { } path ? GD.Load<Shader>(path) : null;

    private static string Find(LookStyle style, string name)
    {
        foreach (string folder in new[] { style.OwnPaint, style.SharedPaint })
            if (style.OwnPaint != "" && folder != "" && ResourceLoader.Exists(folder + name))
                return folder + name;
        return null;
    }

    private Texture2D Own(LookStyle style, Texture2D picture)
    {
        string name = picture?.ResourcePath.GetFile() ?? "";
        // Scenery keeps the pictures its own shader was made for.
        string path = name.EndsWith(".png") ? style.SharedPaint != "" && _who != Cast.Robot ? style.OwnPaint + name : Find(style, name) : null;
        return path != null && ResourceLoader.Exists(path) ? GD.Load<Texture2D>(path) : picture;
    }

    private ShaderMaterial Repainted(ShaderMaterial made, LookStyle style)
    {
        if (Find(style, "Marks.png") is { } marks)
            made.SetShaderParameter("marks", GD.Load<Texture2D>(marks));
        if (HasComicInk)
            foreach (string name in new[] { "Bold", "Grain", "Rough" })
                made.SetShaderParameter($"{name.ToLower()}_marks", GD.Load<Texture2D>($"{style.OwnPaint}{name}.png"));
        SetDials(made);
        foreach (string picture in new[] { "parts", "picture", "boards", "paint" })
            if (made.GetShaderParameter(picture).Obj is Texture2D before)
                made.SetShaderParameter(picture, Own(style, before));
        return made;
    }

    private ShaderMaterial Actor(Texture2D picture, Texture2D bumps, Texture2D surface, Color tint, float wet, Material nextPass, LookStyle style, bool vertexPaint = false)
    {
        var made = Keep(new ShaderMaterial
        {
            Shader = Own(style, _who + ".gdshader") ?? Restyled(GD.Load<Shader>("res://Assets/Styles/StyledActor.gdshader"), style),
            NextPass = nextPass
        });
        if (style.OwnPaint != "")
        {
            picture = Own(style, picture);
            Repainted(made, style);
        }
        if (picture != null)
            made.SetShaderParameter("color_map", picture);
        if (bumps != null)
        {
            made.SetShaderParameter("bump_map", bumps);
            made.SetShaderParameter("bumps", style.ActorBumps);
            if (surface != null)
                made.SetShaderParameter("surface_map", surface);
        }
        made.SetShaderParameter("vertex_paint", vertexPaint ? 1f : 0f);
        made.SetShaderParameter("who", (int)_who);
        made.SetShaderParameter("metal", style.RobotMetal);
        made.SetShaderParameter("frog_color", SkinColorNow * 1.3f);
        made.SetShaderParameter("own_light", _who == Cast.Frog ? style.ActorLight : _who == Cast.Robot ? style.ActorLight * 0.4f : 0f);
        made.SetShaderParameter("tint", tint);
        made.SetShaderParameter("wet", wet);
        made.SetShaderParameter("smooth_paint", style.ActorSmooth);
        return made;
    }

    private ShaderMaterial Painted(ShaderMaterial from, LookStyle style)
    {
        string kind = from.Shader.ResourcePath.GetFile();
        bool water = kind is "HarbourWater.gdshader" or "RegularWater.gdshader";
        if (style.KeepSea && (water || kind == "Puddle.gdshader"))
            return null;
        if (kind == "Puddle.gdshader")
        {
            var puddle = Keep((ShaderMaterial)from.Duplicate());
            puddle.SetShaderParameter("sky_low", style.WaterShallow);
            puddle.SetShaderParameter("sky_high", style.WaterDeep);
            puddle.SetShaderParameter("streak", style.WaterCrest);
            return puddle;
        }
        if (style.OwnPaint != "" && !style.KeepPaint)
        {
            if (Own(style, kind) is not { } own)
                return null;
            var copy = Keep((ShaderMaterial)from.Duplicate());
            copy.Shader = own;
            copy.NextPass = from.NextPass != null && HasComicInk ? Line(style) : null; // Otherwise shapes read by light and dark alone.
            copy.SetShaderParameter("stuff", Stuff(from.ResourcePath));
            return Repainted(copy, style);
        }
        if (!water && !from.Shader.Code.Contains(PaintedStep))
            return null;
        var made = Keep((ShaderMaterial)from.Duplicate());
        if (water)
        {
            made.Shader = GD.Load<Shader>(PaintedSea); // These looks were made with the painted sea.
            made.SetShaderParameter("deep", style.WaterDeep);
            made.SetShaderParameter("shallow", style.WaterShallow);
            made.SetShaderParameter("crest", style.WaterCrest);
            made.SetShaderParameter("foam", style.WaterFoam);
            return made;
        }
        made.Shader = Restyled(from.Shader, style);
        if (style.FlatPaint)
        {
            bool rock = kind == "Cliff.gdshader";
            made.SetShaderParameter(rock ? "strokes" : "mask", rock ? _plainRock : _plain);
            made.SetShaderParameter("keep", 0f);
            made.SetShaderParameter("worn_amount", 0.35f);
        }
        if (style.FlatPaint || style.QuietFloor)
            made.SetShaderParameter("calm", style.FlatPaint ? 1f : 0.55f);
        if (from.NextPass != null)
            made.NextPass = style.SceneryInk > 0f ? Line(style) : null;
        return made;
    }

    // Lines are drawn three ways: a fatter copy behind the shape, a dark overlay on edges, and seams in the paint itself.
    private void TakeInkOff(GeometryInstance3D shape)
    {
        if (shape.MaterialOverlay is ShaderMaterial { Shader.ResourcePath: EdgeLine })
            Change(shape, "material_overlay", default);
        if (shape.MaterialOverride is { } over)
        {
            if (Uninked(over) is { } bare)
                Change(shape, "material_override", bare);
        }
        else if (shape is MeshInstance3D { Mesh: { } mesh } model)
        {
            for (int i = 0; i < mesh.GetSurfaceCount(); i++)
                if (model.GetActiveMaterial(i) is { } own && Uninked(own) is { } next)
                    Change(shape, $"surface_material_override/{i}", next);
        }
        else if (shape is CsgPrimitive3D && shape.Get("material").As<Material>() is { } solid && Uninked(solid) is { } painted)
            Change(shape, "material", painted);
    }

    // Only the frog and the robots keep a line. His is his own copy, so it can be heavier than theirs.
    private void Outline(float frog, float robots)
    {
        const string ink = "res://Assets/Materials/Ink.tres";
        Share(ink, "pixels", robots);
        Share(ink, "thinnest", robots > 0f ? 0.004f : 0f);
        _edge = GD.Load<ShaderMaterial>("res://Assets/Characters/Frog/EdgeLight.tres");
        _edgeLine = _edge.NextPass;
        if (frog <= 0f)
        {
            _edge.NextPass = null;
            return;
        }
        var line = Keep((ShaderMaterial)GD.Load<ShaderMaterial>(ink).Duplicate());
        line.SetShaderParameter("pixels", frog);
        line.SetShaderParameter("thinnest", 0.004f * frog);
        line.SetShaderParameter("thickest", 0.026f * frog);
        _edge.NextPass = line;
    }

    private ShaderMaterial _edge;
    private Material _edgeLine;

    private Material Uninked(Material material)
    {
        if (_dressed.TryGetValue((material, Cast.Thing), out Material done))
            return done;
        ShaderMaterial made = null;
        const string seams = "max(paint.b, groove) * 0.9";
        if (material is ShaderMaterial { ResourcePath: not "" } from)
        {
            bool line = from.NextPass is ShaderMaterial { Shader.ResourcePath: "res://Assets/Materials/Ink.gdshader" };
            bool drawn = from.Shader.Code.Contains(seams);
            if (line || drawn)
            {
                made = Keep((ShaderMaterial)from.Duplicate());
                if (line)
                    made.NextPass = null;
                if (drawn)
                {
                    if (!_shaders.TryGetValue(from.Shader, out Shader plain))
                        plain = _shaders[from.Shader] = Keep(new Shader { Code = from.Shader.Code.Replace(seams, "0.0") });
                    made.Shader = plain;
                }
            }
        }
        _dressed[(material, Cast.Thing)] = made;
        return made;
    }

    private ShaderMaterial _line;

    private ShaderMaterial Line(LookStyle style)
    {
        if (_line == null || !_made.Contains(_line))
        {
            if (Own(style, "Line.gdshader") is { } drawn)
            {
                _line = Keep(new ShaderMaterial { Shader = drawn });
                SetDials(_line);
                return _line;
            }
            _line = Keep(new ShaderMaterial { Shader = GD.Load<Shader>("res://Assets/Styles/ComicInk.gdshader") });
            _line.SetShaderParameter("pixels", style.SceneryInk);
            _line.SetShaderParameter("wild", style.InkWild);
        }
        return _line;
    }

    private Shader Restyled(Shader from, LookStyle style)
    {
        if (_shaders.TryGetValue(from, out Shader done))
            return done;
        string code = from.Code.Replace(PaintedStep, style.Light.ResourcePath);
        if (style.FlatPaint) // The fish box's strokes are in its picture; a tiny copy of it keeps only the big colors.
            code = code.Replace("texture(picture, UV)", "textureLod(picture, UV, 5.0)").Replace("texture(parts, UV)", "textureLod(parts, UV, 2.0)");
        // What each shader already knows: a place that moves with the thing, and the baked folds and corners.
        bool actor = code.Contains("STYLE_ACTOR");
        bool baked = code.Contains("vec2 baked");
        if (baked || actor)
            code = code.Insert(code.IndexOf('\n') + 1, "#define STYLE_BAKED\n");
        if (style.FlatPaint)
            code = code.Insert(code.IndexOf('\n') + 1, "#define STYLE_FLAT\n");
        string at = code.Contains("vec3 place") ? "place" : "(INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz";
        string open = actor ? "open" : baked ? "baked.r" : "1.0";
        string edge = actor ? "edge" : baked ? "baked.g" : "1.0";
        string own = actor ? " + own" : "";
        // fragment() is the last thing in every painted shader, so its closing brace is the last one.
        code = code.Insert(code.LastIndexOf('}'),
            $"""
                vec3 style_a = ALBEDO;
                vec3 style_e = EMISSION;
                vec3 style_facing = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
                style_rough = style_finish(style_a, style_e, {at}, style_facing, {open}, {edge});
                ALBEDO = style_a;
                EMISSION = style_e{own};

            """);
        return _shaders[from] = Keep(new Shader { Code = code });
    }

    private T Keep<T>(T made) where T : Resource
    {
        _made.Add(made);
        return made;
    }

    private void Relight(Light3D light, LookStyle style)
    {
        if (light is DirectionalLight3D)
        {
            Change(light, "light_color", style.SunColor);
            Change(light, "light_energy", style.SunEnergy);
        }
        else if (light is OmniLight3D lamp)
        {
            Change(lamp, "light_energy", Mathf.Max(lamp.LightEnergy, Mathf.Min(lamp.LightEnergy * style.LampEnergy, BrightestLamp)));
            Change(lamp, "omni_range", lamp.OmniRange * style.LampReach);
        }
    }

    private void Lean(LookStyle style)
    {
        if (style.ShoreLean == 0f && style.ShoreStretch == 1f)
            return;
        foreach (Node node in _level.GetNode("Shore").GetChildren())
        {
            string name = node.Name;
            bool shed = name.StartsWith("FarShed");
            if (node is not Node3D thing || !shed && !name.StartsWith("Cliff"))
                continue;
            int number = name[shed ? 7 : 5] - '0'; // A shed's boards and panes share its number, so they lean with it.
            float lean = Mathf.DegToRad(style.ShoreLean) * (number % 2 == 0 ? 1f : -1f) * (shed ? 1f : 0.6f);
            Basis basis = new Basis(Vector3.Back, lean) * Basis.FromScale(new Vector3(1f, style.ShoreStretch, 1f)) * thing.Basis;
            var solid = new List<(Node3D Body, Transform3D At)>();
            foreach (Node body in thing.FindChildren("*", "StaticBody3D", true, false))
                solid.Add(((Node3D)body, ((Node3D)body).GlobalTransform));
            Change(thing, "transform", new Transform3D(basis, thing.Position));
            foreach (var (body, at) in solid) // Only the picture leans.
                Change(body, "transform", body.GetParent<Node3D>().GlobalTransform.AffineInverse() * at);
        }
    }
}
