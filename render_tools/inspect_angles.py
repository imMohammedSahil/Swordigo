import bpy, math
from mathutils import Vector

guard = bpy.data.objects.get("Guard")
crate2 = bpy.data.objects.get("Crate_2")
diff = (crate2.location - Vector((0, 15.5, 0))).normalized()
print("Vector to Crate 2:", diff)

for deg in range(0, 360, 15):
    rad = math.radians(deg)
    guard.rotation_euler.z = rad
    bpy.context.view_layer.update()
    fwd = (guard.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()
    dot = fwd.dot(diff)
    if dot > 0.9:
        print(f"Angle {deg} deg ({rad:.4f} rad): forward=({fwd.x:.3f}, {fwd.y:.3f}), dot={dot:.4f}")
