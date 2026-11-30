import bpy, math
from mathutils import Vector

guard = bpy.data.objects.get("Guard")
crate2 = bpy.data.objects.get("Crate_2")
diff = (crate2.location - Vector((0, 15.5, 0))).normalized()

# Test new keyframes for rotation_euler[2]:
# 360: 3.1416 (180 deg)
# 375: 6.5869 (377.4 deg = +17.4 deg, looking at Crate 2)
# 385: 6.5869 (holding gaze at Crate 2)
# 395: 5.40   (309 deg, turning left towards alley)
# 410: 4.7124 (270 deg, aligned with alley)

action = guard.animation_data.action
for layer in action.layers:
    for strip in layer.strips:
        for bag in strip.channelbags:
            for fcurve in bag.fcurves:
                if fcurve.data_path == "rotation_euler" and fcurve.array_index == 2:
                    print("Found rotation_euler[2] fcurve!")
                    # Check existing keyframes
                    for kp in fcurve.keyframe_points:
                        if 350 <= kp.co[0] <= 420:
                            print(f"  Old Key: frame={kp.co[0]}, val={kp.co[1]:.4f} ({math.degrees(kp.co[1]):.1f} deg)")
