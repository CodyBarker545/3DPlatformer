using System.Collections.Generic;
using Godot;

/// <summary>
/// Predicts how far each move carries the frog over open space, by running the real movement rules.
/// Distances assume full forward input and a landing at the launch height.
/// </summary>
public static class MovementReach
{
    public enum Launch { Jump, LongJump, WallKick }

    public readonly record struct WallKick(float Vertical, float Horizontal, float ControlLock);
    public readonly record struct Arc(float Height, float Distance, IReadOnlyList<Vector2> Path)
    {
        /// <summary>Forward travel and height at a moment after launch.</summary>
        public Vector2 At(float seconds) => Path[Mathf.Clamp(Mathf.RoundToInt(seconds / Step), 0, Path.Count - 1)];
    }

    // The mouth sits about this far ahead of the body's center while airborne.
    public const float MouthForward = 0.35f;
    private const float Step = 1f / 60f;
    private const int MaximumSteps = 300;

    public static Arc Predict(Launch launch, PlayerMovement.Settings settings, WallKick kick,
        float maximumFallSpeed, float dashAt = -1f)
    {
        var movement = new PlayerMovement();
        Vector3 forward = Vector3.Forward;
        Vector3 velocity = forward * settings.MoveSpeed;
        float controlRemaining = 0f;
        if (launch == Launch.WallKick)
        {
            velocity = forward * kick.Horizontal + Vector3.Up * kick.Vertical;
            controlRemaining = kick.ControlLock * 2f;
        }
        else
        {
            if (launch == Launch.LongJump)
                velocity = movement.Step(velocity, forward, true, true, false, Step, settings);
            velocity = movement.Step(velocity, forward, true, launch == Launch.LongJump, true, Step, settings);
        }

        var path = new List<Vector2> { Vector2.Zero };
        Vector2 position = Vector2.Zero;
        float height = 0f, distance = 0f;
        for (int i = 0; i < MaximumSteps; i++)
        {
            Vector2 previous = position;
            position += new Vector2(-velocity.Z, velocity.Y) * Step;
            path.Add(position);
            height = Mathf.Max(height, position.Y);
            if (position.Y < 0f)
            {
                distance = Mathf.Lerp(previous.X, position.X, previous.Y / (previous.Y - position.Y));
                break;
            }
            distance = position.X;

            float control = 1f;
            if (controlRemaining > 0f && kick.ControlLock > 0f)
            {
                control = Mathf.Clamp(1f - controlRemaining / kick.ControlLock, 0f, 1f);
                controlRemaining = Mathf.Max(0f, controlRemaining - Step);
            }
            bool dash = dashAt >= 0f && i == Mathf.RoundToInt(dashAt / Step);
            if (dash)
                controlRemaining = 0f;
            velocity = movement.Step(velocity, forward, false, false, false, Step, settings, control,
                dash ? forward : Vector3.Zero);
            velocity.Y = Mathf.Max(velocity.Y, -Mathf.Max(0.1f, maximumFallSpeed));
        }
        return new Arc(height, distance, path);
    }

    /// <summary>The farthest the same launch goes with one air dash at the best moment.</summary>
    public static float BestDashDistance(Launch launch, PlayerMovement.Settings settings, WallKick kick,
        float maximumFallSpeed)
    {
        float best = 0f;
        int count = Predict(launch, settings, kick, maximumFallSpeed).Path.Count;
        for (int i = 0; i < count; i += 2)
            best = Mathf.Max(best, Predict(launch, settings, kick, maximumFallSpeed, i * Step).Distance);
        return best;
    }

    /// <summary>The farthest wall a level shot can hit when fired this long after launch.</summary>
    public static float TongueReach(Arc arc, float seconds, float range) => arc.At(seconds).X + MouthForward + range;
}
