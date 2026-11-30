import bpy, math, os

blend_path = r"C:\Antigravity\Swordigo\render_tools\Swordigo_Close_Portal.blend"
out_blend = r"C:\Antigravity\Swordigo\render_tools\Swordigo_Guard_Lookback_Fix.blend"

guard = bpy.data.objects.get("Guard")
action = guard.animation_data.action

# Find fcurve rotation_euler[2]
target_fcurve = None
for layer in action.layers:
    for strip in layer.strips:
        for bag in strip.channelbags:
            for fcurve in bag.fcurves:
                if fcurve.data_path == "rotation_euler" and fcurve.array_index == 2:
                    target_fcurve = fcurve
                    break

print("Target fcurve:", target_fcurve)

# Remove keys at 375 and 390
to_remove = [kp for kp in target_fcurve.keyframe_points if kp.co[0] in (375.0, 390.0)]
for kp in to_remove:
    target_fcurve.keyframe_points.remove(kp)

# Angle to Crate 2: 377.4 deg = 6.5869 rad
target_rad = math.radians(377.4)

# Insert new keys:
# frame 375: reaches Crate 2 gaze
# frame 386: holds gaze fixed on Crate 2
# frame 398: turns to 300 deg
target_fcurve.keyframe_points.insert(375.0, target_rad)
target_fcurve.keyframe_points.insert(386.0, target_rad)
target_fcurve.keyframe_points.insert(398.0, math.radians(305.0))

# Ensure auto easing / bezier handles
for kp in target_fcurve.keyframe_points:
    if 360 <= kp.co[0] <= 410:
        kp.interpolation = 'BEZIER'
        kp.handle_left_type = 'AUTO_CLAMPED'
        kp.handle_right_type = 'AUTO_CLAMPED'

target_fcurve.update()

bpy.ops.wm.save_as_mainfile(filepath=out_blend)
print("Saved modified blend to:", out_blend)

# Render frame 380 to artifact preview
scene = bpy.context.scene
scene.frame_set(380)
preview_path = r"C:\Users\Mohammed sahil\.gemini\antigravity\brain\570ec483-7f66-46de-8ab2-8bd06ca10902\preview_guard_look_crate2_f380.png"
scene.render.filepath = preview_path
bpy.ops.render.render(write_still=True)
print("Rendered preview frame 380 to:", preview_path)
