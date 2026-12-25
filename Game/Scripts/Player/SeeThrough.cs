using System.Collections.Generic;
using System.Linq;
using Godot;

/// <summary>
/// Things that are not solid, such as flags, nets, ropes, the anchor's flukes and the squeezebox, do not stop the camera. When one is
/// between the camera and the frog, only the part in the way turns clear. It is a smooth fade, never dots, so nothing shimmers.
/// A thing wears its own material until then, so the painted look is untouched, and the borrowed copy differs only near that line.
/// </summary>
public partial class SeeThrough : Node
{
    private sealed record Thing(GeometryInstance3D Node, Aabb Box);

    private const int SolidSamples = 48;
    private const float SolidReach = 0.3f; // Metres a dressing may stand off the solid shape it covers.
    private const float DressingShare = 0.85f;
    private const float Smallest = 0.7f, Thinnest = 0.1f, Largest = 100f;
    private const float KeepMargin = 0.4f;
    private const float LensClear = 1.1f, LensSolid = 1.9f;

    // The same sum as AlphaAt. body is seen from the camera, which is at zero.
    private const string Fade = """

        uniform vec3 see_body;
        uniform float see_radius;
        float see_through(vec3 at, vec3 body) {
            float far = max(length(body), 0.01);
            float along = dot(at, body) / far;
            float off = length(at - body * clamp(along / far, 0.0, 1.0));
            float aside = max(smoothstep(see_radius * 0.55, see_radius, off), smoothstep(far - 0.7, far - 0.25, along));
            return aside * smoothstep(LENS_CLEAR, LENS_SOLID, length(at));
        }

        """;
    private const string Use = """

            if (!IN_SHADOW_PASS) {
                ALPHA = see_through(VERTEX, (VIEW_MATRIX * vec4(see_body, 1.0)).xyz);
                if (ALPHA < 0.02) {
                    discard;
                }
            }

        """;
    private const string Plain = """
        shader_type spatial;
        render_mode depth_draw_opaque;
        uniform vec4 paint : source_color;
        uniform vec3 glow : source_color;
        uniform float rough;
        uniform float metal;
        void fragment() {
            ALBEDO = paint.rgb;
            EMISSION = glow;
            ROUGHNESS = rough;
            METALLIC = metal;
        }
        """;

    private readonly List<Thing> _things = [];
    private readonly Dictionary<Thing, System.Action> _faded = [];
    private readonly Dictionary<Material, ShaderMaterial> _copies = [];
    private readonly Dictionary<string, Shader> _shaders = [];
    private readonly List<(ShaderMaterial From, ShaderMaterial To, StringName[] Names)> _live = [];
    private ThirdPersonCamera _arm;
    private Camera3D _camera;
    private Node3D _player;
    private Vector3 _eye;
    private Vector3 _body;
    private int _wait = 3; // Physics steps until the level's solid shapes can be asked about.

    public override void _Ready()
    {
        _arm = GetParent<ThirdPersonCamera>();
        _camera = _arm.GetNode<Camera3D>("Camera3D");
        _player = _arm.GetParent().GetParent<Node3D>();
    }

    public override void _PhysicsProcess(double delta)
    {
        if (--_wait > 0)
            return;
        SetPhysicsProcess(false);
        Gather();
    }

    public override void _Process(double delta)
    {
        _eye = _camera.GlobalPosition;
        _body = _arm.GlobalPosition;
        float radius = _arm.FadeRadius;
        for (int i = _things.Count - 1; i >= 0; i--)
        {
            Thing thing = _things[i];
            bool faded = _faded.ContainsKey(thing);
            if (!IsInstanceValid(thing.Node))
            {
                _things.RemoveAt(i);
                _faded.Remove(thing);
                continue;
            }
            if (!thing.Node.IsInsideTree())
                continue;
            Aabb box = thing.Node.GlobalTransform * thing.Box;
            bool near = radius > 0f && _camera.Current && thing.Node.IsVisibleInTree() && thing.Node is not CsgShape3D { UseCollision: true }
                && Touches(box.Grow(radius + (faded ? KeepMargin : 0f)));
            if (near && !faded)
                _faded[thing] = Dress(thing.Node);
            else if (!near && faded)
            {
                _faded[thing]();
                _faded.Remove(thing);
            }
        }
        if (_faded.Count == 0)
            return;
        foreach (ShaderMaterial copy in _copies.Values)
        {
            copy.SetShaderParameter("see_body", _body);
            copy.SetShaderParameter("see_radius", Mathf.Max(radius, 0.01f));
        }
        _live.RemoveAll(pair => !IsInstanceValid(pair.From)); // Scripts may throw theirs away.
        foreach (var (from, to, names) in _live)
            foreach (StringName name in names)
                to.SetShaderParameter(name, from.GetShaderParameter(name));
    }

    /// <summary>For the checks: everything it may fade.</summary>
    public string[] Names => _things.Where(thing => IsInstanceValid(thing.Node)).Select(thing => thing.Node.GetPath().ToString()).ToArray();

    public bool IsFading(Node node) => _faded.Keys.Any(thing => thing.Node == node);

    /// <summary>How solid a faded thing is drawn at this point: 0 clear, 1 as painted.</summary>
    public float AlphaAt(Vector3 point)
    {
        Vector3 at = point - _eye, body = _body - _eye;
        float radius = Mathf.Max(_arm.FadeRadius, 0.01f), far = Mathf.Max(body.Length(), 0.01f);
        float along = at.Dot(body) / far;
        float off = at.DistanceTo(body * Mathf.Clamp(along / far, 0f, 1f));
        float aside = Mathf.Max(Mathf.SmoothStep(radius * 0.55f, radius, off), Mathf.SmoothStep(far - 0.7f, far - 0.25f, along));
        return aside * Mathf.SmoothStep(LensClear, LensSolid, at.Length());
    }

    private bool Touches(Aabb box) => box.HasPoint(_eye) || box.HasPoint(_body) || box.IntersectsSegment(_eye, _body);

    // ---------------------------------------------------------------- what may fade

    private void Gather()
    {
        Node level = _player;
        while (level.GetParent() is { } parent && parent != GetTree().Root)
            level = parent;
        if (level == _player)
            return;
        using var ball = new SphereShape3D { Radius = SolidReach };
        using var near = new PhysicsShapeQueryParameters3D { Shape = ball, CollisionMask = _arm.CollisionMask, Exclude = [((CollisionObject3D)_player).GetRid()] };
        foreach (Node node in level.FindChildren("*", "GeometryInstance3D", true, false))
        {
            if (node is not (MeshInstance3D or CsgShape3D) || !node.IsInsideTree() || _player.IsAncestorOf(node) || BelongsToSolid(node))
                continue;
            var thing = (GeometryInstance3D)node;
            Aabb box = thing.GetAabb();
            Vector3 size = (thing.GlobalTransform * box).Size;
            float longest = Mathf.Max(size.X, Mathf.Max(size.Y, size.Z));
            if (longest is < Smallest or > Largest || size.Y < Thinnest || !Looks(thing).Any(CanCopy) || CoversSolid(thing, box, near))
                continue;
            _things.Add(new Thing(thing, box));
        }
        // Made now, so the first fade does not stop the game to build a shader.
        foreach (Thing thing in _things)
            foreach (Material look in Looks(thing.Node).Where(CanCopy))
                Copy(look);
    }

    private static bool BelongsToSolid(Node node)
    {
        if (node is CsgShape3D { UseCollision: true })
            return true;
        for (Node up = node.GetParent(); up != null; up = up.GetParent())
            if (up is CollisionObject3D and not Area3D or CsgShape3D { UseCollision: true })
                return true;
        return false;
    }

    // Boards, lids and the props' models lie on solid shapes. The camera already stops at those.
    private static bool CoversSolid(GeometryInstance3D thing, Aabb box, PhysicsShapeQueryParameters3D near)
    {
        var points = new List<Vector3>();
        if (thing is MeshInstance3D { Mesh: ArrayMesh mesh })
            for (int s = 0; s < mesh.GetSurfaceCount(); s++)
            {
                using Godot.Collections.Array arrays = mesh.SurfaceGetArrays(s);
                points.AddRange(arrays[(int)Mesh.ArrayType.Vertex].AsVector3Array());
            }
        else
            for (int i = 0; i < 27; i++)
                points.Add(box.Position + box.Size * new Vector3(i % 3, i / 3 % 3, i / 9) * 0.5f);
        PhysicsDirectSpaceState3D space = thing.GetWorld3D().DirectSpaceState;
        int step = Mathf.Max(1, points.Count / SolidSamples), asked = 0, solid = 0;
        for (int i = 0; i < points.Count; i += step, asked++)
        {
            near.Transform = new Transform3D(Basis.Identity, thing.GlobalTransform * points[i]);
            if (space.IntersectShape(near, 1).Count > 0)
                solid++;
        }
        return solid >= asked * DressingShare;
    }

    // ---------------------------------------------------------------- materials

    private static IEnumerable<Material> Looks(GeometryInstance3D thing)
    {
        if (thing.MaterialOverride != null)
            yield return thing.MaterialOverride;
        else if (thing is MeshInstance3D { Mesh: { } mesh } shape)
            for (int s = 0; s < mesh.GetSurfaceCount(); s++)
                yield return shape.GetActiveMaterial(s);
        else if (thing is CsgPrimitive3D)
            yield return thing.Get("material").As<Material>();
    }

    private static bool CanCopy(Material look) => look is ShaderMaterial { Shader: not null }
        or BaseMaterial3D { Transparency: BaseMaterial3D.TransparencyEnum.Disabled, AlbedoTexture: null, BillboardMode: BaseMaterial3D.BillboardModeEnum.Disabled };

    // Puts the copies on and returns how to take them off again.
    private System.Action Dress(GeometryInstance3D thing)
    {
        Material before = thing.MaterialOverride;
        if (before != null || thing is not MeshInstance3D { Mesh: { } mesh } shape)
        {
            Material look = Looks(thing).FirstOrDefault();
            if (!CanCopy(look))
                return () => { };
            ShaderMaterial copy = Copy(look);
            thing.MaterialOverride = copy;
            return () =>
            {
                if (IsInstanceValid(thing) && thing.MaterialOverride == copy)
                    thing.MaterialOverride = before;
            };
        }
        var worn = new List<(int Surface, Material Before, Material Copy)>();
        for (int s = 0; s < mesh.GetSurfaceCount(); s++)
            if (shape.GetActiveMaterial(s) is { } look && CanCopy(look))
            {
                worn.Add((s, shape.GetSurfaceOverrideMaterial(s), Copy(look)));
                shape.SetSurfaceOverrideMaterial(s, worn[^1].Copy);
            }
        return () =>
        {
            if (!IsInstanceValid(shape))
                return;
            foreach (var (s, old, copy) in worn)
                if (s < shape.GetSurfaceOverrideMaterialCount() && shape.GetSurfaceOverrideMaterial(s) == copy)
                    shape.SetSurfaceOverrideMaterial(s, old);
        };
    }

    private ShaderMaterial Copy(Material look)
    {
        if (_copies.TryGetValue(look, out ShaderMaterial copy))
            return copy;
        if (look is ShaderMaterial painted)
        {
            copy = (ShaderMaterial)painted.Duplicate();
            copy.Shader = Clear(painted.Shader.Code);
            // Scripts change materials made while playing, such as the squeezebox's bellows. Those copies follow along.
            if (string.IsNullOrEmpty(painted.ResourcePath))
                _live.Add((painted, copy, painted.Shader.GetShaderUniformList().Select(one => one.AsGodotDictionary()["name"].AsStringName()).ToArray()));
        }
        else
        {
            var plain = (BaseMaterial3D)look;
            copy = new ShaderMaterial { Shader = Clear(plain.CullMode == BaseMaterial3D.CullModeEnum.Disabled ? Plain.Replace("depth_draw_opaque", "depth_draw_opaque, cull_disabled") : Plain) };
            copy.SetShaderParameter("paint", plain.AlbedoColor);
            copy.SetShaderParameter("glow", plain.EmissionEnabled ? plain.Emission * plain.EmissionEnergyMultiplier : Colors.Black);
            copy.SetShaderParameter("rough", plain.Roughness);
            copy.SetShaderParameter("metal", plain.Metallic);
        }
        _copies[look] = copy;
        // After the water, or a half clear edge would show the sky where the sea should be.
        copy.RenderPriority = Mathf.Min(look.RenderPriority + 1, (int)Material.RenderPriorityMax);
        copy.NextPass = look.NextPass is { } next && CanCopy(next) ? Copy(next) : null;
        return copy;
    }

    private Shader Clear(string code)
    {
        if (_shaders.TryGetValue(code, out Shader shader))
            return shader;
        string made = code.Contains("depth_draw_opaque") ? code.Replace("depth_draw_opaque", "depth_draw_always")
            : code.Contains("render_mode ") ? code.Replace("render_mode ", "render_mode depth_draw_always, ")
            : code.Replace("shader_type spatial;", "shader_type spatial;\nrender_mode depth_draw_always;");
        int start = made.IndexOf("void fragment()");
        if (start < 0)
            made += "\nvoid fragment() {\n}\n";
        start = made.IndexOf("void fragment()");
        int body = made.IndexOf('{', start) + 1;
        string fade = Fade.Replace("LENS_CLEAR", $"{LensClear.ToString(System.Globalization.CultureInfo.InvariantCulture)}")
            .Replace("LENS_SOLID", $"{LensSolid.ToString(System.Globalization.CultureInfo.InvariantCulture)}");
        made = made[..start] + fade + made[start..body] + Use + made[body..];
        return _shaders[code] = new Shader { Code = made };
    }
}
