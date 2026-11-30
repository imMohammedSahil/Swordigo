import bpy
import os

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
frames_dir = os.path.join(base_dir, "frames")
os.makedirs(frames_dir, exist_ok=True)

scene = bpy.context.scene
scene.render.filepath = os.path.join(frames_dir, "frame_")
scene.frame_start = 380
scene.frame_end = 400
scene.render.image_settings.file_format = 'PNG'

out_blend = os.path.join(base_dir, "render_tools", "Swordigo_Guard_Lookback_Fix.blend")
bpy.ops.wm.save_as_mainfile(filepath=out_blend)
print("Configured render path and frame range: 380 to 400")
