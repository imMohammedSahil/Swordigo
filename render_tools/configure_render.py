import bpy

scene = bpy.context.scene
scene.render.filepath = r"C:\Antigravity\Compiler_Automata_Project\render_frames\frame_"
scene.frame_start = 380
scene.frame_end = 400
scene.render.image_settings.file_format = 'PNG'

bpy.ops.wm.save_as_mainfile(filepath=r"C:\Antigravity\Swordigo\render_tools\Swordigo_Guard_Lookback_Fix.blend")
print("Configured render path and frame range: 380 to 400")
