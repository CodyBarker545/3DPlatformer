using Godot;
using System.Collections.Generic;

/// <summary>
/// The chin strap of his hat. With the hat on, the cord lies on his skin under the chin. As the hat flips back it slides
/// down to his throat and holds the hat there, with both ends still in the brim. Every point is tied to the skin it lies
/// on, so it follows his jaw, head and neck in any pose. Only the two loose ends swing.
/// It runs after the player's own tick, once head, jaw and hat are in place, and only draws.
/// </summary>
public partial class ChinStrap : Node
{
    // Along the cord from his left side of the brim to his right. The first and last few hang free between skin and brim.
    private const int Count = 21, Middle = 10, Hung = 5;
    /// <summary>Hat angle at which the strap has reached his throat.</summary>
    private const float ThrownAngle = 2f;
    private const float Damping = 5f, Stiffness = 3f, Gravity = 16f;
    /// <summary>How far down the loose ends always point, from 0 (level) to 1.</summary>
    private const float Steepest = 0.5f;

    // Where the front of the sweater is measured, in metres of the model.
    private const int FrontSteps = 12;
    private const float FrontBottom = 0.45f, FrontStep = 0.025f;

    // The way round his throat in the rest pose. Printed by hat_and_strap.py; change it there.
    private static readonly Vector3[] Throat =
    [
        new(0.2006f, 0.8898f, -0.2954f), new(0.1880f, 0.8678f, -0.2519f), new(0.1754f, 0.8459f, -0.2085f),
        new(0.1628f, 0.8239f, -0.1650f), new(0.1502f, 0.8019f, -0.1215f), new(0.1376f, 0.7800f, -0.0780f),
        new(0.1265f, 0.7573f, -0.0345f), new(0.1094f, 0.7364f, 0.0079f), new(0.0824f, 0.7189f, 0.0465f),
        new(0.0437f, 0.7064f, 0.0767f), new(-0.0034f, 0.6990f, 0.0913f), new(-0.0496f, 0.7151f, 0.0728f),
        new(-0.0909f, 0.7295f, 0.0481f), new(-0.1265f, 0.7479f, 0.0177f), new(-0.1520f, 0.7679f, -0.0224f),
        new(-0.1605f, 0.7963f, -0.0629f), new(-0.1700f, 0.8200f, -0.1062f), new(-0.1795f, 0.8437f, -0.1496f),
        new(-0.1890f, 0.8674f, -0.1930f), new(-0.1985f, 0.8911f, -0.2363f), new(-0.2080f, 0.9148f, -0.2797f),
    ];
    private static readonly Vector3 LeftTip = new(0.0268f, 0.5620f, 0.1625f), RightTip = new(-0.0242f, 0.5839f, 0.1499f);
    // Thrown back, the cord bends round the rolled edge of the brim: the inside and the outside of that bend, left then right.
    private static readonly Vector3[] Edge = [new(0.1978f, 0.9439f, -0.1280f), new(0.2145f, 0.9533f, -0.1482f), new(-0.2065f, 0.8732f, -0.1704f), new(-0.2244f, 0.8777f, -0.1912f)];
    private static readonly Vector3 HeadMiddle = new(0f, 0.87f, 0f), NeckMiddle = new(0f, 0.76f, -0.03f);

    /// <summary>A point that moves with the skin next to it.</summary>
    private readonly record struct Tied(Vector3 Rest, Vector3 Out, (int Bone, float Weight)[] To);

    private struct Loose
    {
        public int Upper, Lower;
        public Vector3 Root, Knee, Tip;  // In the rest pose.
        public Vector3 KneeAt, TipAt, KneeStep, TipStep, KneeRest, TipRest; // In the world.
    }

    private readonly int[] _bones = new int[Count];
    private readonly Tied[] _on = new Tied[Count], _thrown = new Tied[Count];
    private readonly Vector3[] _at = new Vector3[Count], _out = new Vector3[Count];
    private readonly Basis[] _restFrame = new Basis[Count];
    private readonly Loose[] _loose = new Loose[2];
    private readonly float[] _front = new float[FrontSteps];
    private readonly Dictionary<int, Transform3D> _moved = [];
    private TongueBodyPose _pose;
    private Skeleton3D _skeleton;
    private MeshInstance3D _hat, _cord;
    private int _head, _jaw, _chest, _lock;
    private Vector3 _lockRest;
    private bool _settled;

    public override void _Ready()
    {
        ProcessPhysicsPriority = 10;
        _pose = GetNode<TongueBodyPose>("../TongueBodyPose");
        Node model = GetNode("../VisualRoot/FrogHero");
        _skeleton = (Skeleton3D)model.FindChildren("*", "Skeleton3D", true, false)[0];
        _hat = model.FindChild("NewfieHat", true, false) as MeshInstance3D;
        _cord = model.FindChild("NewfieStrap", true, false) as MeshInstance3D;
        _head = _skeleton.FindBone("mixamorig_Head");
        _jaw = _skeleton.FindBone("Jaw");
        _chest = _skeleton.FindBone("mixamorig_Spine2");
        _lock = _skeleton.FindBone("StrapLock");
        if (_hat == null || _cord == null || _lock < 0)
        {
            SetPhysicsProcess(false);
            return;
        }
        var skin = new Cloth(_skeleton, (MeshInstance3D)model.FindChild("NewfieBody", true, false));
        MeasureFront((MeshInstance3D)model.FindChild("NewfieSweater", true, false));
        for (int i = 0; i < Count; i++)
        {
            _bones[i] = _skeleton.FindBone($"Strap{i:00}");
            Vector3 at = _skeleton.GetBoneGlobalRest(_bones[i]).Origin;
            _on[i] = new Tied(at, (at - HeadMiddle).Normalized(), skin.Near(at));
            _thrown[i] = new Tied(Throat[i], (Throat[i] - NeckMiddle).Normalized(), skin.Near(Throat[i]));
        }
        for (int i = 0; i < Count; i++)
            _restFrame[i] = Frame(_on[Mathf.Min(i + 1, Count - 1)].Rest - _on[Mathf.Max(i - 1, 0)].Rest, _on[i].Out).Inverse();
        _lockRest = _skeleton.GetBoneGlobalRest(_lock).Origin;
        _loose[0] = Hang("L", LeftTip);
        _loose[1] = Hang("R", RightTip);

        Loose Hang(string side, Vector3 tip)
        {
            int upper = _skeleton.FindBone($"StrapEnd{side}1"), lower = _skeleton.FindBone($"StrapEnd{side}2");
            Vector3 root = _skeleton.GetBoneGlobalRest(upper).Origin, knee = _skeleton.GetBoneGlobalRest(lower).Origin;
            return new Loose { Upper = upper, Lower = lower, Root = root - _lockRest, Knee = knee, Tip = tip };
        }
    }

    public override void _PhysicsProcess(double delta)
    {
        // The hat's outline, and the flash when he is hit.
        _cord.MaterialOverlay = _hat.MaterialOverlay;
        Pose(_pose.HatAngle, (float)delta);
    }

    // How far forward the sweater reaches at each height, in the rest pose.
    private void MeasureFront(MeshInstance3D sweater)
    {
        for (int surface = 0; surface < sweater.Mesh.GetSurfaceCount(); surface++)
            foreach (Vector3 point in sweater.Mesh.SurfaceGetArrays(surface)[(int)Mesh.ArrayType.Vertex].AsVector3Array())
            {
                int step = Mathf.RoundToInt((point.Y - FrontBottom) / FrontStep);
                if (Mathf.Abs(point.X) < 0.05f && step >= 0 && step < FrontSteps)
                    _front[step] = Mathf.Max(_front[step], point.Z);
            }
        // Above the collar there is nothing to clear.
        for (int step = 1; step < FrontSteps; step++)
            if (_front[step] == 0f)
                _front[step] = Mathf.Max(_front[step - 1] - 0.06f, 0.0001f);
    }

    // Moves a point out in front of the sweater when his chin or his pose would push it into the wool.
    private Vector3 Clear(Vector3 at, float gap)
    {
        Transform3D chest = Moved(_chest);
        Vector3 rest = chest.AffineInverse() * at;
        float step = Mathf.Clamp((rest.Y - FrontBottom) / FrontStep, 0f, FrontSteps - 1.001f), aside = Mathf.Abs(rest.X);
        if (aside > 0.13f || rest.Y > FrontBottom + FrontStep * (FrontSteps - 1))
            return at;
        float wool = Mathf.Lerp(_front[(int)step], _front[(int)step + 1], step % 1f) - aside * aside * 3f + gap;
        // Far inside means he is folded up, and nothing is in front of anything.
        if (rest.Z >= wool || rest.Z < wool - 0.16f)
            return at;
        rest.Z = wool;
        return chest * rest;
    }

    // Wool in the way of his chin may push the cord forward, but never up over his jaw toward his mouth.
    // height is how high it lies in the rest pose.
    private Vector3 UnderChin(Vector3 at, float height)
    {
        Transform3D jaw = Moved(_jaw);
        Vector3 rest = jaw.AffineInverse() * at;
        if (rest.Z > 0.1f)
            rest.Y = Mathf.Min(rest.Y, height + 0.06f);
        return jaw * rest;
    }

    /// <param name="hatAngle">Radians the hat is flipped back.</param>
    public void Pose(float hatAngle, float delta)
    {
        _moved.Clear();
        float slid = Mathf.SmoothStep(0f, ThrownAngle, hatAngle);
        for (int i = 0; i < Count; i++)
        {
            // On the way down it bows outward, round the corner of his jaw.
            _out[i] = Turn(_on[i]).Lerp(Turn(_thrown[i]), slid).Normalized();
            _at[i] = Move(_on[i]).Lerp(Move(_thrown[i]), slid) + _out[i] * (0.09f * slid * (1f - slid));
        }
        if (_hat.Transform != Transform3D.Identity || !_pose.HatAtRest)
        {
            Tie(0, 1, hatAngle);
            Tie(Count - 1, -1, hatAngle);
        }
        for (int i = Hung; i < Count - Hung; i++)
            _at[i] = UnderChin(Clear(_at[i], 0.008f), _on[i].Rest.Y);

        Transform3D toHead = _skeleton.GetBoneGlobalPose(_head).AffineInverse();
        for (int i = 0; i < Count; i++)
        {
            Basis turn = FrameAt(i) * _restFrame[i];
            Place(_bones[i], toHead, turn, _at[i]);
        }
        Basis middle = FrameAt(Middle) * _restFrame[Middle];
        Vector3 held = UnderChin(Clear(_at[Middle] + middle * (_lockRest - _on[Middle].Rest), 0.016f), _lockRest.Y);
        Place(_lock, toHead, middle, held);
        for (int i = 0; i < _loose.Length; i++)
            Swing(ref _loose[i], held, middle, toHead, delta);
        _settled = true;
    }

    // The free part runs straight from the hat to where the cord first touches him.
    private void Tie(int end, int step, float hatAngle)
    {
        Vector3 brim = _hat.Transform * Moved(_head) * _pose.BendHat(_on[end].Rest), touch = _at[end + step * Hung], was = Move(_on[end + step * Hung]), from = Move(_on[end]);
        float loose = 1f - Mathf.SmoothStep(0f, 1f, Mathf.Min(1f, brim.DistanceTo(from) / Mathf.Lerp(0.4f, 0.12f, Mathf.Min(1f, hatAngle * 2f))));
        for (int k = 0; k < Hung; k++)
        {
            float along = k / (float)Hung;
            Vector3 bend = Move(_on[end + step * k]) - from.Lerp(was, along);
            _at[end + step * k] = brim.Lerp(touch, along) + bend * loose;
        }
        float over = Mathf.SmoothStep(ThrownAngle * 0.8f, ThrownAngle * 1.1f, hatAngle);
        if (over <= 0f)
            return;
        int side = step > 0 ? 0 : 2;
        Transform3D hat = _hat.Transform * Moved(_head);
        Vector3 inside = hat * _pose.BendHat(Edge[side]), outside = hat * _pose.BendHat(Edge[side + 1]);
        for (int k = 1; k < Hung; k++)
        {
            Vector3 way = k == 1 ? inside : outside.Lerp(touch, (k - 2) / (Hung - 2f));
            _at[end + step * k] = _at[end + step * k].Lerp(way, over);
        }
    }

    // Two weights on a string, pulled down, kept in front of the wool and never let up toward his mouth.
    private void Swing(ref Loose end, Vector3 held, Basis turn, Transform3D toHead, float delta)
    {
        Transform3D world = _skeleton.GlobalTransform, home = world.AffineInverse(), chest = world * Moved(_chest);
        float scale = world.Basis.X.Length(), first = (end.Knee - _lockRest - end.Root).Length() * scale, second = (end.Tip - end.Knee).Length() * scale;
        Vector3 down = (chest.Basis * Vector3.Down).Normalized();
        // At rest each end hangs its own way, so they never lie on top of each other.
        Vector3 root = world * (held + turn * end.Root);
        Vector3 knee = root + (chest.Basis * (end.Knee - _lockRest - end.Root)).Normalized() * first;
        Vector3 tip = knee + (chest.Basis * (end.Tip - end.Knee)).Normalized() * second;
        if (!_settled || root.DistanceSquaredTo(end.KneeAt) > 1f)
            (end.KneeAt, end.TipAt, end.KneeStep, end.TipStep) = (knee, tip, Vector3.Zero, Vector3.Zero);
        else if (delta > 0f)
        {
            // Drag works against his chest, not the air, so a run or a long fall doesn't blow the ends into his face.
            float drag = 1f - Mathf.Exp(-Damping * delta), settle = 1f - Mathf.Exp(-Stiffness * delta);
            Vector3 fall = Vector3.Down * (Gravity * delta * delta);
            (Vector3 kneeWas, Vector3 tipWas) = (end.KneeAt, end.TipAt);
            end.KneeAt += end.KneeStep.Lerp(knee - end.KneeRest, drag) + fall;
            end.TipAt += end.TipStep.Lerp(tip - end.TipRest, drag) + fall;
            end.KneeAt = end.KneeAt.Lerp(knee, settle);
            end.TipAt = end.TipAt.Lerp(tip, settle);
            for (int pass = 0; pass < 4; pass++)
            {
                end.KneeAt = root + Hanging(world * Clear(home * end.KneeAt, 0.008f) - root, down) * first;
                end.TipAt = end.KneeAt + Hanging(world * Clear(home * end.TipAt, 0.008f) - end.KneeAt, (down + end.KneeAt - root).Normalized()) * second;
            }
            (end.KneeStep, end.TipStep) = (end.KneeAt - kneeWas, end.TipAt - tipWas);
        }
        (end.KneeRest, end.TipRest) = (knee, tip);
        Vector3 at = held + turn * end.Root, bend = home * end.KneeAt, last = home * end.TipAt;
        Place(end.Upper, toHead, Point(turn, end.Knee - _lockRest - end.Root, bend - at), at);
        Place(end.Lower, toHead, Point(turn, end.Tip - end.Knee, last - bend), bend);
    }

    private static Vector3 Hanging(Vector3 way, Vector3 down)
    {
        way = way.Normalized();
        float drop = way.Dot(down);
        if (drop >= Steepest)
            return way;
        Vector3 side = way - down * drop;
        return side.LengthSquared() < 0.0001f ? down : down * Steepest + side.Normalized() * Mathf.Sqrt(1f - Steepest * Steepest);
    }

    private static Basis Point(Basis turn, Vector3 rest, Vector3 now) =>
        new Basis(new Quaternion((turn * rest).Normalized(), now.Normalized())) * turn;

    private Basis FrameAt(int i) => Frame(_at[Mathf.Min(i + 1, Count - 1)] - _at[Mathf.Max(i - 1, 0)], _out[i]);

    private static Basis Frame(Vector3 along, Vector3 outward)
    {
        Vector3 x = along.Normalized(), z = (outward - x * outward.Dot(x)).Normalized();
        return new Basis(x, z.Cross(x), z);
    }

    // The strap's bones have no turn of their own in the rest pose.
    private void Place(int bone, Transform3D toHead, Basis turn, Vector3 at)
    {
        Transform3D pose = toHead * new Transform3D(turn * _skeleton.GetBoneGlobalRest(bone).Basis, at);
        _skeleton.SetBonePosePosition(bone, pose.Origin);
        _skeleton.SetBonePoseRotation(bone, pose.Basis.GetRotationQuaternion());
    }

    private Transform3D Moved(int bone)
    {
        if (!_moved.TryGetValue(bone, out Transform3D moved))
            _moved[bone] = moved = _skeleton.GetBoneGlobalPose(bone) * _skeleton.GetBoneGlobalRest(bone).AffineInverse();
        return moved;
    }

    private Vector3 Move(in Tied point)
    {
        Vector3 sum = Vector3.Zero;
        foreach ((int bone, float weight) in point.To)
            sum += Moved(bone) * point.Rest * weight;
        return sum;
    }

    private Vector3 Turn(in Tied point)
    {
        Vector3 sum = Vector3.Zero;
        foreach ((int bone, float weight) in point.To)
            sum += Moved(bone).Basis * point.Out * weight;
        return sum.Normalized();
    }

    /// <summary>Which bones move the skin or wool around a point, read from the mesh as it was built.</summary>
    private sealed class Cloth
    {
        private readonly List<Vector3> _points = [];
        private readonly List<(int Bone, float Weight)[]> _weights = [];

        public Cloth(Skeleton3D skeleton, MeshInstance3D mesh)
        {
            for (int surface = 0; surface < mesh.Mesh.GetSurfaceCount(); surface++)
            {
                Godot.Collections.Array data = mesh.Mesh.SurfaceGetArrays(surface);
                Vector3[] points = data[(int)Mesh.ArrayType.Vertex].AsVector3Array();
                int[] bones = data[(int)Mesh.ArrayType.Bones].AsInt32Array();
                float[] weights = data[(int)Mesh.ArrayType.Weights].AsFloat32Array();
                int per = bones.Length / points.Length;
                for (int i = 0; i < points.Length; i++)
                {
                    var to = new List<(int, float)>();
                    for (int k = i * per; k < (i + 1) * per; k++)
                        if (weights[k] > 0f)
                            to.Add((BoneOf(bones[k]), weights[k]));
                    _points.Add(points[i]);
                    _weights.Add([.. to]);
                }
            }

            int BoneOf(int bind)
            {
                string name = mesh.Skin.GetBindName(bind);
                return name != "" ? skeleton.FindBone(name) : mesh.Skin.GetBindBone(bind);
            }
        }

        // The six nearest points, so the cord doesn't kink where the skin changes from one bone to the next.
        public (int Bone, float Weight)[] Near(Vector3 at)
        {
            var nearest = new List<(float Far, int Index)>();
            for (int i = 0; i < _points.Count; i++)
            {
                float far = _points[i].DistanceSquaredTo(at);
                if (nearest.Count == 6 && far >= nearest[5].Far)
                    continue;
                nearest.Add((far, i));
                nearest.Sort();
                if (nearest.Count > 6)
                    nearest.RemoveAt(6);
            }
            var sum = new Dictionary<int, float>();
            float total = 0f;
            foreach ((float far, int index) in nearest)
            {
                float near = 1f / (0.01f + Mathf.Sqrt(far));
                foreach ((int bone, float weight) in _weights[index])
                {
                    sum[bone] = sum.GetValueOrDefault(bone) + weight * near;
                    total += weight * near;
                }
            }
            var result = new List<(int, float)>();
            foreach ((int bone, float weight) in sum)
                result.Add((bone, weight / total));
            return [.. result];
        }
    }
}
