import bpy

guard = bpy.data.objects.get("Guard")
action = guard.animation_data.action
for layer in action.layers:
    print("Layer:", layer)
    for strip in layer.strips:
        for bag in strip.channelbags:
            for fcurve in bag.fcurves:
                pts = [kp for kp in fcurve.keyframe_points if 350 <= kp.co[0] <= 450]
                if pts:
                    print(f"  fcurve: {fcurve.data_path}[{fcurve.array_index}]")
                    for kp in pts:
                        print(f"    frame={kp.co[0]:.1f}, val={kp.co[1]:.4f}")
