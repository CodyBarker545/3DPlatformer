using Godot;

/// <summary>Places the frog's wrists at the lip over the existing airborne pose.</summary>
internal sealed class FrogLedgePose
{
    private sealed class Arm
    {
        public readonly int Upper;
        public readonly int Forearm;
        public readonly int Hand;
        public Quaternion UpperRotation;
        public Quaternion ForearmRotation;
        public Quaternion HandRotation;

        public Arm(Skeleton3D skeleton, string side)
        {
            Upper = skeleton.FindBone($"mixamorig_{side}Arm");
            Forearm = skeleton.FindBone($"mixamorig_{side}ForeArm");
            Hand = skeleton.FindBone($"mixamorig_{side}Hand");
        }

        public bool IsValid => Upper >= 0 && Forearm >= 0 && Hand >= 0;
    }

    private readonly Node3D _visual;
    private readonly Skeleton3D _skeleton;
    private readonly Arm _left;
    private readonly Arm _right;
    private Vector3 _visualPosition;
    private bool _applied;

    public FrogLedgePose(Node3D visual, Skeleton3D skeleton)
    {
        _visual = visual;
        _skeleton = skeleton;
        _left = new Arm(skeleton, "Left");
        _right = new Arm(skeleton, "Right");
    }

    public void Apply(Vector3 edge, Vector3 outward, float weight)
    {
        if (weight <= 0f || !_left.IsValid || !_right.IsValid)
            return;

        _applied = true;
        _visualPosition = _visual.Position;
        _visual.GlobalPosition -= outward * (0.155f * weight);

        Vector3 side = Vector3.Up.Cross(-outward);
        Vector3 wrists = edge + outward * 0.055f + Vector3.Up * 0.015f;
        Vector3 grip = _skeleton.GlobalBasis.Inverse() * (-outward - Vector3.Up * 0.3f);
        PoseArm(_left, wrists + side * 0.19f, grip, weight);
        PoseArm(_right, wrists - side * 0.19f, grip, weight);
    }

    // Restore the base pose before evaluating the tree so the reach never accumulates.
    public void Restore()
    {
        if (!_applied)
            return;

        _applied = false;
        _visual.Position = _visualPosition;
        RestoreArm(_left);
        RestoreArm(_right);
    }

    private void RestoreArm(Arm arm)
    {
        _skeleton.SetBonePoseRotation(arm.Upper, arm.UpperRotation);
        _skeleton.SetBonePoseRotation(arm.Forearm, arm.ForearmRotation);
        _skeleton.SetBonePoseRotation(arm.Hand, arm.HandRotation);
    }

    private void PoseArm(Arm arm, Vector3 worldWrist, Vector3 grip, float weight)
    {
        arm.UpperRotation = _skeleton.GetBonePoseRotation(arm.Upper);
        arm.ForearmRotation = _skeleton.GetBonePoseRotation(arm.Forearm);
        arm.HandRotation = _skeleton.GetBonePoseRotation(arm.Hand);
        Vector3 shoulder = _skeleton.GetBoneGlobalPose(arm.Upper).Origin;
        Vector3 elbow = _skeleton.GetBoneGlobalPose(arm.Forearm).Origin;
        Vector3 wrist = _skeleton.GetBoneGlobalPose(arm.Hand).Origin;
        float upperLength = shoulder.DistanceTo(elbow);
        float lowerLength = elbow.DistanceTo(wrist);

        Vector3 reach = wrist.Lerp(_skeleton.ToLocal(worldWrist), weight) - shoulder;
        if (reach.LengthSquared() < 0.000001f)
            return;

        Vector3 axis = reach.Normalized();
        Vector3 bend = (elbow - shoulder).Slide(axis).Normalized();
        if (bend == Vector3.Zero)
            bend = Vector3.Down.Slide(axis).Normalized();
        float distance = Mathf.Clamp(reach.Length(), Mathf.Abs(upperLength - lowerLength) + 0.001f,
            upperLength + lowerLength - 0.001f);
        float along = (upperLength * upperLength - lowerLength * lowerLength + distance * distance)
            / (2f * distance);
        Vector3 aimedElbow = shoulder + axis * along
            + bend * Mathf.Sqrt(Mathf.Max(0f, upperLength * upperLength - along * along));
        RotateBoneToward(arm.Upper, elbow - shoulder, aimedElbow - shoulder);

        elbow = _skeleton.GetBoneGlobalPose(arm.Forearm).Origin;
        wrist = _skeleton.GetBoneGlobalPose(arm.Hand).Origin;
        RotateBoneToward(arm.Forearm, wrist - elbow, shoulder + axis * distance - elbow);
        Vector3 handAxis = _skeleton.GetBoneGlobalPose(arm.Hand).Basis.Y;
        RotateBoneToward(arm.Hand, handAxis, handAxis.Normalized().Slerp(grip.Normalized(), weight));
    }

    private void RotateBoneToward(int bone, Vector3 from, Vector3 to)
    {
        Transform3D pose = _skeleton.GetBoneGlobalPose(bone);
        var rotation = new Quaternion(from.Normalized(), to.Normalized());
        _skeleton.SetBoneGlobalPose(bone, pose with { Basis = new Basis(rotation) * pose.Basis });
    }
}
