import bpy
import math
import os

base_dir = os.path.dirname(os.path.abspath(__file__))

def test_true_rigs():
    # Clean everything
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if "Collection" not in bpy.data.collections:
        col = bpy.data.collections.new("Collection")
        bpy.context.scene.collection.children.link(col)
        
    char_dir = os.path.join(base_dir, "assets", "characters", "addons", "kaykit_character_pack_adventures", "Characters", "gltf")
    
    def import_char(filepath, name, loc, rot_z_deg):
        old_objs = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=filepath)
        new_objs = list(set(bpy.data.objects) - old_objs)
        
        arm = next((o for o in new_objs if o.type == 'ARMATURE'), None)
        if not arm:
            arm = next((o for o in new_objs if o.parent is None), new_objs[0])
            
        arm.name = name
        arm.rotation_mode = 'XYZ'
        arm.location = loc
        arm.rotation_euler = (0, 0, math.radians(rot_z_deg))
        
        # Parent any orphans
        for o in new_objs:
            if o != arm and o.parent is None:
                o.parent = arm
                
        # Hide extra weapons if any
        for o in new_objs:
            if any(w in o.name.lower() for w in ['crossbow', 'throwable', 'offhand']):
                o.hide_render = True
                o.hide_viewport = True
                
        return arm

    hero = import_char(os.path.join(char_dir, "Rogue_Hooded.glb"), "Hero", (0, -4, 0), 180)
    guard = import_char(os.path.join(char_dir, "Knight.glb"), "Guard", (0, 10, 0), 0)

    # Add ground
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 6, 0))

    # Add Moonlight
    sun = bpy.data.lights.new("Sun", 'SUN')
    sun.energy = 2.0
    sun_obj = bpy.data.objects.new("Sun", sun)
    sun_obj.rotation_euler = (math.radians(50), 0, math.radians(-45))
    bpy.context.collection.objects.link(sun_obj)

    # TPP Camera behind Hero
    cam_data = bpy.data.cameras.new("Cam")
    cam = bpy.data.objects.new("Cam", cam_data)
    cam.location = (0.5, -8.0, 2.5) # Behind hero at Y = -4
    cam.rotation_mode = 'XYZ'
    bpy.context.collection.objects.link(cam)
    bpy.context.scene.camera = cam

    # Target empty at hero's upper chest / alley ahead
    target = bpy.data.objects.new("LookTarget", None)
    target.location = (0, 2.0, 1.3)
    target.parent = hero
    bpy.context.collection.objects.link(target)

    tt = cam.constraints.new('TRACK_TO')
    tt.target = target
    tt.track_axis = 'TRACK_NEGATIVE_Z'
    tt.up_axis = 'UP_Y'

    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_WORKBENCH'
    scene.display.shading.light = 'STUDIO'
    scene.display.shading.color_type = 'TEXTURE'
    scene.display.shading.show_shadows = True

    test_img = os.path.join(base_dir, "test_true_tpp.png")
    scene.render.filepath = test_img
    bpy.ops.render.render(write_still=True)
    print("Test render done.")

if __name__ == "__main__":
    test_true_rigs()
