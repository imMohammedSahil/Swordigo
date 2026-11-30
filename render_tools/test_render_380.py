import bpy
import os

scene = bpy.context.scene
scene.frame_set(380)
scene.render.filepath = r"C:\Antigravity\Swordigo\render_tools\test_frame_0380.png"
bpy.ops.render.render(write_still=True)
print("Rendered test frame 380 successfully!")
