"""
Inspect and verify camera, hero, guard, and alley layout.
Renders frame 1 directly to check TPP view.
"""
import bpy
import math
import os

base_dir = os.path.dirname(os.path.abspath(__file__))

def fix_and_align():
    scene = bpy.context.scene
    
    # Hero: At (0, -4, 0), facing DOWN the alley towards +Y (Gate is at +Y)
    # If model naturally faces -Y, rotating Z by 180 deg makes it face +Y!
    hero = bpy.data.objects.get("Hero")
    if hero:
        hero.location = (0, -4, 0)
        hero.rotation_euler = (0, 0, math.radians(180)) # Turn back to camera!
        
    # Guard: Far down the alley at Y = 10
    guard = bpy.data.objects.get("Guard")
    if guard:
        guard.location = (0, 10, 0)
        guard.rotation_euler = (0, 0, 0) # Facing hero / alley
        
    # TPP Camera: Positioned behind Hero at Y = -7.5, Z = 2.5, looking towards +Y
    cam = bpy.data.objects.get("TPP_Cam")
    if cam:
        cam.location = (0.0, -7.5, 2.5)
        # Blender camera looks down -Z locally. Tilted 80 deg around X looks along +Y slightly down
        cam.rotation_euler = (math.radians(80), 0, 0)

    # Save and test render frame 1
    bpy.context.scene.frame_set(1)
    test_img = os.path.join(base_dir, "test_tpp_view_frame1.png")
    scene.render.filepath = test_img
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.engine = 'BLENDER_WORKBENCH'
    scene.display.shading.light = 'STUDIO'
    scene.display.shading.color_type = 'TEXTURE'
    scene.display.shading.show_shadows = True
    bpy.ops.render.render(write_still=True)
    print(f"Test render saved: {test_img}")

if __name__ == "__main__":
    fix_and_align()
