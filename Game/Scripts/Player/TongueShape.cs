using Godot;

/// <summary>
/// Shapes the drawn tongue: rolls it out, splats it on the target, pulls it tight and flings it home.
/// Fills one row of the arrays per bone of FrogTongue.glb, in world space relative to the mouth.
/// Drawing only. Independent of scene nodes, and nothing is allocated after construction.
/// </summary>
public sealed class TongueShape
{
    /// <summary>What the grapple is doing.</summary>
    public enum Phase { Idle, Extending, Attached, Retracting }

    /// <summary>What the tongue looks like. Swallow follows the grapple becoming ready again.</summary>
    public enum Stage { Hidden, Out, Stuck, Back, Swallow }

    /// <param name="StrapMinimumWidth">Thinnest the strap gets, as a share of its modeled width.</param>
    /// <param name="MaximumWidth">Fattest any part gets when short.</param>
    /// <param name="FarPadSize">Size of the sticky pad at full range, as a multiple of its modeled size.</param>
    /// <param name="Roll">Radians the tip is rolled over itself as it leaves the mouth.</param>
    /// <param name="RollAtReach">Radians still rolled at full range, before it flips onto the target.</param>
    /// <param name="Arc">Height of the overhead arc, as a share of the length.</param>
    /// <param name="MaximumArc">Metres the arc may reach.</param>
    /// <param name="FlipTime">Seconds for the tip to flip over and flatten once it sticks.</param>
    /// <param name="Splat">How much the tip spreads on the surface.</param>
    /// <param name="WobbleTime">Seconds for the wobble after sticking to die down.</param>
    /// <param name="WobbleRate">Wobbles per second.</param>
    /// <param name="Tremble">Metres the taut strap shakes during the pull.</param>
    /// <param name="Hook">Radians the tip folds back on the way home.</param>
    /// <param name="Slack">Height of the loose waves on the way home, as a share of the length.</param>
    /// <param name="SwallowTime">Seconds for the last of the tongue to pop into the mouth.</param>
    /// <param name="MouthCloseTime">Seconds for the mouth to shut after that.</param>
    public readonly record struct Tuning(float StrapMinimumWidth, float MaximumWidth, float FarPadSize, float Roll, float RollAtReach,
        float Arc, float MaximumArc, float FlipTime, float Splat, float WobbleTime, float WobbleRate, float Tremble,
        float Hook, float Slack, float SwallowTime, float MouthCloseTime);

    public const int Bones = 22;
    public const int Tip = Bones - 1;
    private const int PadStart = 12;
    private const int LipBone = 2;
    private const float RestLength = 1.2f;
    private const float PadRest = 0.35f;
    private const float RootRest = 0.23f;
    private const float StrapRest = 0.85f;
    private const float StuckDepth = 0.12f;

    // Distance of each bone from the root in the model.
    private static readonly float[] Rest = BuildRest();

    public readonly Vector3[] Position = new Vector3[Bones];
    public readonly Vector3[] Tangent = new Vector3[Bones];
    public readonly Vector3[] Up = new Vector3[Bones];
    /// <summary>Scale across, scale through, and stretch along the tongue.</summary>
    public readonly Vector3[] Scale = new Vector3[Bones];

    public Stage Current { get; private set; }
    public float Time { get; private set; }
    /// <summary>Zero is shut, one is wide open. It overshoots a little.</summary>
    public float MouthOpen { get; private set; }
    public bool TongueVisible => Current != Stage.Hidden && !(Current == Stage.Swallow && _swallowed >= 1f);

    private float _swallowed;

    public void Clear()
    {
        Current = Stage.Hidden;
        Time = MouthOpen = _swallowed = 0f;
    }

    /// <summary>Advance one tick. Returns false once there is nothing to draw.</summary>
    public bool Advance(Phase phase, float delta, in Tuning tuning)
    {
        Stage next = phase switch
        {
            Phase.Extending => Stage.Out,
            Phase.Attached => Stage.Stuck,
            Phase.Retracting => Stage.Back,
            _ => Current is Stage.Hidden ? Stage.Hidden : Stage.Swallow
        };
        Time = next == Current ? Time + delta : delta;
        Current = next;

        if (Current == Stage.Hidden)
            return false;
        if (Current != Stage.Swallow)
        {
            // Pops past wide open within two ticks, then settles.
            _swallowed = 0f;
            MouthOpen = Current == Stage.Out ? 1f + 0.18f * Mathf.Exp(-Time * 18f) : Mathf.MoveToward(MouthOpen, 1f, delta * 4f);
            return true;
        }

        _swallowed = Mathf.Clamp(Time / Mathf.Max(tuning.SwallowTime, 0.001f), 0f, 1f);
        float closing = Mathf.Clamp((Time - tuning.SwallowTime * 0.6f) / Mathf.Max(tuning.MouthCloseTime, 0.001f), 0f, 1f);
        MouthOpen = 1f - closing * closing;
        if (closing < 1f || _swallowed < 1f)
            return true;
        Clear();
        return false;
    }

    /// <summary>Place every bone for the current stage.</summary>
    /// <param name="tip">Grapple tip, relative to the mouth.</param>
    /// <param name="mouthForward">Unit direction out of the mouth.</param>
    /// <param name="mouthUp">Unit direction the top of the head points.</param>
    /// <param name="normal">Unit surface normal where the tongue is stuck.</param>
    /// <param name="lips">A point between the open lips. The tongue leaves through it, then bends to the target.</param>
    public void Build(Vector3 tip, Vector3 mouthForward, Vector3 mouthUp, Vector3 normal, float reach, in Tuning tuning, Vector3 lips = default)
    {
        if (Current == Stage.Swallow)
            tip = mouthForward * Mathf.Lerp(0.34f, 0.02f, _swallowed * _swallowed);
        float length = tip.Length();
        Vector3 along = length > 0.001f ? tip / length : mouthForward;
        Vector3 up = mouthUp - along * mouthUp.Dot(along);
        if (up.LengthSquared() < 0.01f)
            up = -mouthForward + along * mouthForward.Dot(along);
        up = up.LengthSquared() < 0.0001f ? Perpendicular(along) : up.Normalized();
        Vector3 side = up.Cross(along);

        // Constant volume: twice as long is about 0.7 times as wide.
        float natural = 1f / Mathf.Sqrt(Mathf.Max(length, 0.1f) / RestLength);
        float strapWidth = Mathf.Clamp(natural, tuning.StrapMinimumWidth, tuning.MaximumWidth);
        float rootWidth = Mathf.Clamp(natural, 0.8f, 1.15f);
        // The pad is drawn bigger the further out it is, so it still reads from behind the frog.
        float padSize = Mathf.Clamp(length / 0.7f, 0.25f, 1f)
            * Mathf.Lerp(1f, tuning.FarPadSize, Mathf.Sqrt(Mathf.Clamp(length / Mathf.Max(reach, 0.1f), 0f, 1f)));
        Vector2 padWidth = Vector2.One * padSize;

        float stuck = 0f;
        float roll;
        switch (Current)
        {
            case Stage.Out:
                roll = Mathf.Lerp(tuning.Roll, tuning.RollAtReach, Mathf.Clamp(length / Mathf.Max(reach, 0.1f), 0f, 1f));
                break;
            case Stage.Stuck:
                stuck = Mathf.SmoothStep(0f, 1f, Mathf.Clamp(Time / Mathf.Max(tuning.FlipTime, 0.001f), 0f, 1f));
                roll = tuning.RollAtReach * (1f - stuck);
                float spread = 1f + (tuning.Splat - 1f) * stuck
                    * (1f + 0.45f * Mathf.Exp(-Time / 0.06f) * Mathf.Cos(Time * 55f));
                // The model is wide and flat. Rounding it out makes a pad pressed on the surface.
                padWidth = new Vector2(padWidth.X * spread, padWidth.Y * Mathf.Lerp(1f, 2.3f, stuck) * spread);
                break;
            case Stage.Back:
                roll = -tuning.Hook * Mathf.SmoothStep(0f, 1f, Mathf.Clamp(Time / 0.05f, 0f, 1f));
                break;
            default:
                roll = -tuning.Hook * (1f - _swallowed);
                break;
        }

        PlacePad(tip, along, up, roll, PadRest * padSize);
        if (stuck > 0f)
            PressPad(tip, normal, Mathf.Min(StuckDepth, length * 0.4f), stuck);
        PlaceStrap(length, up, side, lips, tuning);
        OrientBones(along, side);

        for (int bone = 0; bone < Bones; bone++)
        {
            Vector2 width = Vector2.One * Mathf.Lerp(rootWidth, strapWidth, Mathf.Clamp(Rest[bone] / 0.35f, 0f, 1f));
            float pad = Mathf.SmoothStep(0f, 1f, Mathf.Clamp((bone - PadStart + 1) / 3f, 0f, 1f));
            width = width.Lerp(padWidth, pad);
            if (Current == Stage.Swallow)
                width *= 1f - 0.5f * _swallowed;
            Scale[bone] = new Vector3(width.X, width.Y, Scale[bone].Z);
        }
    }

    // The pad follows part of a circle: over the top when rolled out, underneath when it hooks.
    private void PlacePad(Vector3 tip, Vector3 along, Vector3 up, float roll, float padLength)
    {
        const int joints = Tip - PadStart;
        float step = padLength / joints;
        float x = 0f, y = 0f, furthest = 0f, heightThere = 0f;
        for (int joint = 1; joint <= joints; joint++)
        {
            float angle = roll * (joint - 0.5f) / joints;
            x += Mathf.Cos(angle) * step;
            y += Mathf.Sin(angle) * step;
            Position[PadStart + joint] = along * x + up * y;
            if (x > furthest)
                (furthest, heightThere) = (x, y);
        }
        // Out: the front of the roll leads, exactly at the grapple tip. Home: the strap leads and the pad lags.
        Vector3 start = Current == Stage.Back
            ? tip - along * Mathf.Min(tip.Length(), 0.1f)
            : tip - along * furthest - up * heightThere;
        Position[PadStart] = start;
        for (int bone = PadStart + 1; bone < Bones; bone++)
            Position[bone] += start;
    }

    // Flatten the pad on the surface. The last bone is on the contact point from the first tick.
    private void PressPad(Vector3 tip, Vector3 normal, float depth, float stuck)
    {
        Vector3 miss = tip - Position[Tip];
        for (int bone = PadStart; bone < Bones; bone++)
        {
            float share = (bone - PadStart) / (float)(Tip - PadStart);
            float away = 1f - share;
            Vector3 pressed = tip + normal * (depth * away * away);
            Position[bone] = (Position[bone] + miss * (share * share)).Lerp(pressed, stuck);
        }
        Position[Tip] = tip;
    }

    private void PlaceStrap(float length, Vector3 up, Vector3 side, Vector3 lips, in Tuning tuning)
    {
        Vector3 end = Position[PadStart];
        float span = end.Length();
        // The fleshy root stretches less than the strap, with a smooth change between them.
        float root = span <= StrapRest ? RootRest / StrapRest
            : RootRest * Mathf.Min(span / StrapRest, 2.5f) / span;
        float easing = Mathf.Log(root) / Mathf.Log(RootRest / StrapRest);
        float arc = Mathf.Min(length * tuning.Arc, tuning.MaximumArc);
        // Bones up to LipBone line the mouth. A tongue almost home pulls that bend in with it.
        bool throughLips = lips.LengthSquared() > 0f;
        if (throughLips)
            lips *= Mathf.Min(1f, span * 0.6f / lips.Length());
        float inside = Mathf.Pow(Rest[LipBone] / StrapRest, easing);
        for (int bone = 0; bone < PadStart; bone++)
        {
            if (throughLips && bone <= LipBone)
            {
                Position[bone] = lips * (bone / (float)LipBone);
                continue;
            }
            float share = Mathf.Pow(Rest[bone] / StrapRest, easing);
            if (throughLips)
                share = (share - inside) / (1f - inside);
            float hump = Mathf.Sin(share * Mathf.Pi);
            float bend = Mathf.Sin(share * Mathf.Tau);
            float lift = 0f, sway = 0f;
            if (Current == Stage.Out)
            {
                lift = arc * (hump + 0.45f * bend);
            }
            else if (Current == Stage.Stuck)
            {
                float wobble = Mathf.Exp(-Time / Mathf.Max(tuning.WobbleTime, 0.001f));
                lift = arc * wobble * Mathf.Cos(Time * Mathf.Tau * tuning.WobbleRate) * (hump + 0.45f * bend);
                sway = tuning.Tremble * (1f - wobble) * Mathf.Sin(Time * 83f) * Mathf.Sin(share * Mathf.Pi * 3f);
            }
            else if (Current == Stage.Back)
            {
                float loose = Mathf.Min(length * tuning.Slack, 0.7f) * Mathf.Clamp(Time / 0.03f, 0f, 1f);
                lift = loose * (0.7f * hump + bend * Mathf.Cos(Time * 24f));
                sway = loose * 0.5f * hump * Mathf.Sin(Time * 31f + share * 5f);
            }
            // It leaves in line with the mouth. Waves only build up further along.
            float free = throughLips ? Mathf.SmoothStep(0f, 0.35f, share) : 1f;
            Position[bone] = lips.Lerp(end, share) + (up * lift + side * sway) * free;
        }
    }

    private void OrientBones(Vector3 along, Vector3 side)
    {
        Vector3 tangent = along;
        for (int bone = 0; bone < Bones; bone++)
        {
            int before = Mathf.Max(bone - 1, 0), after = Mathf.Min(bone + 1, Tip);
            Vector3 span = Position[after] - Position[before];
            float length = span.Length();
            if (length > 0.0001f)
                tangent = span / length;
            Vector3 up = tangent.Cross(side);
            Up[bone] = up.LengthSquared() > 0.0001f ? up.Normalized() : Perpendicular(tangent);
            Tangent[bone] = tangent;
            Scale[bone].Z = Mathf.Clamp(length / (Rest[after] - Rest[before]), 0.05f, 60f);
        }
    }

    private static Vector3 Perpendicular(Vector3 direction) =>
        (Mathf.Abs(direction.Y) > 0.9f ? Vector3.Forward : Vector3.Up).Cross(direction).Normalized();

    private static float[] BuildRest()
    {
        var rest = new float[Bones];
        float[] root = [0f, 0.05f, 0.10f, 0.16f, RootRest];
        for (int bone = 0; bone < Bones; bone++)
            rest[bone] = bone < 5 ? root[bone]
                : bone <= PadStart ? RootRest + (StrapRest - RootRest) * (bone - 4) / (PadStart - 4)
                : StrapRest + PadRest * (bone - PadStart) / (Tip - PadStart);
        return rest;
    }
}
