using Godot;

/// <summary>Temporary additive Godot pose: small upper-body lean, locomotion remains underneath.</summary>
public partial class AntennaAttackPose : SkeletonModifier3D
{
    public float LeanDegrees { get; set; } = 6;
    private int _spine = -1;
    public override void _ProcessModificationWithDelta(double delta)
    {
        var skeleton = GetSkeleton();
        if (skeleton == null) return;
        if (_spine < 0) _spine = skeleton.FindBone("mixamorig_Spine2");
        if (_spine < 0) return;
        Transform3D pose = skeleton.GetBoneGlobalPose(_spine);
        pose.Basis = new Basis(Vector3.Right, Mathf.DegToRad(LeanDegrees)) * pose.Basis;
        skeleton.SetBoneGlobalPose(_spine, pose);
    }
}
