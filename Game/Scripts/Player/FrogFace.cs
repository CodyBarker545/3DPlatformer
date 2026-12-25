using Godot;
using System.Collections.Generic;

/// <summary>
/// Plays the frog's expressions on his face bones, over the finished body pose. FaceChoice decides which.
/// TongueView opens the jaw afterwards, so a shot always wins. Nothing here feeds back into gameplay.
/// </summary>
public partial class FrogFace : Node
{
    [Export] public AnimationLibrary Faces { get; set; }
    /// <summary>Zero leaves him with his resting smirk.</summary>
    [Export(PropertyHint.Range, "0,1,0.05")] public float Strength { get; set; } = 1f;
    [Export(PropertyHint.Range, "0.01,0.5,0.01")] public float FadeTime { get; set; } = 0.08f;
    /// <summary>Seconds of falling before he looks worried. An ordinary jump falls for about a third of a second.</summary>
    [Export(PropertyHint.Range, "0.1,5,0.05")] public float LongDrop { get; set; } = 0.6f;
    /// <summary>Seconds of standing still before he yawns, dozes and stops dancing. Zero turns it off.</summary>
    [Export(PropertyHint.Range, "0,120,1")] public float SleepyDelay { get; set; } = 30f;

    private sealed class Part
    {
        public int Bone;
        public Transform3D Rest;
        public Quaternion FromTurn, Turn;
        public Vector3 FromPlace, Place;
        public readonly Dictionary<FaceChoice.Face, (int Turn, int Place)> Tracks = [];
    }

    private readonly FaceChoice _choice = new();
    private readonly List<Part> _parts = [];
    private readonly Dictionary<FaceChoice.Face, Animation> _clips = [];
    private Skeleton3D _skeleton;
    private TongueBodyPose _body;
    private float _fade = 1f;

    public FaceChoice.Face Current => _choice.Current;
    public string CurrentName => _choice.Current.ToString();
    public bool Asleep => _choice.Asleep;

    public void Setup(Node3D model)
    {
        _skeleton = (Skeleton3D)model.FindChildren("*", "Skeleton3D", true, false)[0];
        _body = GetParent().GetNodeOrNull<TongueBodyPose>("TongueBodyPose");
        var parts = new Dictionary<int, Part>();
        foreach (FaceChoice.Face face in System.Enum.GetValues<FaceChoice.Face>())
        {
            if (face == FaceChoice.Face.Neutral)
                continue;
            Animation clip = _clips[face] = Faces.GetAnimation(face == FaceChoice.Face.Panic ? "Surprised" : face.ToString());
            for (int track = 0; track < clip.GetTrackCount(); track++)
            {
                if (clip.TrackGetType(track) != Animation.TrackType.Rotation3D)
                    continue;
                NodePath path = clip.TrackGetPath(track);
                int bone = _skeleton.FindBone(path.GetConcatenatedSubNames());
                if (!parts.TryGetValue(bone, out Part part))
                {
                    Transform3D rest = _skeleton.GetBoneRest(bone);
                    part = parts[bone] = new Part { Bone = bone, Rest = rest, Turn = rest.Basis.GetRotationQuaternion().Normalized(), Place = rest.Origin };
                    _parts.Add(part);
                }
                part.Tracks[face] = (track, clip.FindTrack(path, Animation.TrackType.Position3D));
            }
        }
    }

    public void Reset()
    {
        _choice.Reset();
        _fade = 1f;
    }

    /// <summary>Call once a tick after the body pose and before the tongue is drawn.</summary>
    public void Apply(FaceChoice.Situation now, float delta)
    {
        if (_body != null)
            now = _body.Describe(now);
        FaceChoice.Face before = _choice.Current;
        _choice.Advance(now, delta, new FaceChoice.Settings(LongDrop, SleepyDelay));
        FaceChoice.Face face = _choice.Current;
        bool changed = face != before;
        _fade = changed ? 0f : _fade;
        _fade = Mathf.Min(1f, _fade + delta / FadeTime);
        float weight = Mathf.SmoothStep(0f, 1f, _fade);
        _clips.TryGetValue(face, out Animation clip);

        foreach (Part part in _parts)
        {
            if (changed)
                (part.FromTurn, part.FromPlace) = (part.Turn, part.Place);
            Quaternion rest = part.Rest.Basis.GetRotationQuaternion().Normalized();
            Quaternion turn = rest;
            Vector3 place = part.Rest.Origin;
            if (clip != null && part.Tracks.TryGetValue(face, out var tracks))
            {
                turn = rest.Slerp(clip.RotationTrackInterpolate(tracks.Turn, _choice.Time).Normalized(), Strength).Normalized();
                place = place.Lerp(clip.PositionTrackInterpolate(tracks.Place, _choice.Time), Strength);
            }
            part.Turn = weight < 1f ? part.FromTurn.Slerp(turn, weight).Normalized() : turn;
            part.Place = weight < 1f ? part.FromPlace.Lerp(place, weight) : place;
            _skeleton.SetBonePoseRotation(part.Bone, part.Turn);
            _skeleton.SetBonePosePosition(part.Bone, part.Place);
        }
    }
}
