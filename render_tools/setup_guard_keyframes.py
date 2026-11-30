import bpy, math

guard = bpy.data.objects['Guard']
action = guard.animation_data.action

target_fcurve = None
for layer in action.layers:
    for strip in layer.strips:
        for bag in strip.channelbags:
            for fcurve in bag.fcurves:
                if fcurve.data_path == 'rotation_euler' and fcurve.array_index == 2:
                    target_fcurve = fcurve
                    break

# Clean out keys between 365 and 415
for kp in list(target_fcurve.keyframe_points):
    if 365 <= kp.co[0] <= 415:
        target_fcurve.keyframe_points.remove(kp)

target_fcurve.keyframe_points.insert(376.0, math.radians(377.4))
target_fcurve.keyframe_points.insert(388.0, math.radians(377.4))
target_fcurve.keyframe_points.insert(400.0, 4.8208)
target_fcurve.keyframe_points.insert(410.0, 4.7124)

for kp in target_fcurve.keyframe_points:
    if 360 <= kp.co[0] <= 415:
        kp.interpolation = 'BEZIER'
        kp.handle_left_type = 'AUTO_CLAMPED'
        kp.handle_right_type = 'AUTO_CLAMPED'

target_fcurve.update()

bpy.ops.wm.save_as_mainfile(filepath=r"C:\Antigravity\Swordigo\render_tools\Swordigo_Guard_Lookback_Fix.blend")

# Verify frames
scene = bpy.context.scene
for f in range(375, 405, 5):
    scene.frame_set(f)
    print(f"Frame {f:3d}: rot_z = {math.degrees(guard.rotation_euler.z):.1f} deg | loc_x = {guard.location.x:.2f}")
