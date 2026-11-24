import bpy
import math
import os

base_dir = os.path.dirname(os.path.abspath(__file__))

def test_rotation_fix():
    scene = bpy.context.scene
    
    hero = bpy.data.objects.get("Hero")
    cam = bpy.data.objects.get("TPP_Cam")
    
    hero.rotation_mode = 'XYZ'
    hero.animation_data_clear()
    hero.location = (0.0, -3.0, 0.0)
    hero.rotation_euler = (0, 0, math.radians(180)) # Turn 180 to face down alley!
    hero.keyframe_insert("location", frame=1)
    hero.keyframe_insert("rotation_euler", frame=1)

    cam.rotation_mode = 'XYZ'
    cam.animation_data_clear()
    cam.constraints.clear()
    cam.location = (0.6, -6.5, 2.0)
    
    tt = cam.constraints.new(type='TRACK_TO')
    tt.target = hero
    tt.track_axis = 'TRACK_NEGATIVE_Z'
    tt.up_axis = 'UP_Y'
    
    scene.frame_set(1)
    scene.render.engine = 'BLENDER_WORKBENCH'
    scene.display.shading.light = 'STUDIO'
    scene.display.shading.color_type = 'TEXTURE'
    scene.display.shading.show_shadows = True
    
    test_img = os.path.join(base_dir, "test_tpp_view_frame1.png")
    scene.render.filepath = test_img
    bpy.ops.render.render(write_still=True)
    print("Rendered.")

if __name__ == "__main__":
    test_rotation_fix()
