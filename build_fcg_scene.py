"""
FCG Project: 3D Medieval Stealth Escape (Swordigo Inspired)
Builds the complete animated 3D scene in Blender using imported modular assets:
- Environment: Medieval buildings, cobblestone roads, crates, barrels, gates.
- Characters: Rogue (Hero) and Knight (Guard with spotlight detection cone).
- TPP Camera: Smooth third-person tracking behind the Hero.
- Keyframe Animation: Patrolling guard + stealth cover & escape sequence.
"""

import bpy
import math
import os

def clean_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    # Ensure a collection exists
    if "Collection" not in bpy.data.collections:
        col = bpy.data.collections.new("Collection")
        bpy.context.scene.collection.children.link(col)

def set_render_settings():
    scene = bpy.context.scene
    scene.render.fps = 24
    scene.frame_start = 1
    scene.frame_end = 360
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    
    # World setup - atmospheric dusk/night
    world = bpy.data.worlds.new("MedievalNight")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.02, 0.03, 0.08, 1.0)
        bg.inputs["Strength"].default_value = 0.6

def import_model(filepath, name, location=(0,0,0), rotation=(0,0,0), scale=(1,1,1)):
    abs_path = os.path.abspath(filepath)
    if not os.path.exists(abs_path):
        print(f"Warning: File not found: {abs_path}")
        return None
    
    initial_objects = set(bpy.data.objects)
    if abs_path.lower().endswith(('.glb', '.gltf')):
        bpy.ops.import_scene.gltf(filepath=abs_path)
    elif abs_path.lower().endswith('.fbx'):
        bpy.ops.import_scene.fbx(filepath=abs_path)
    elif abs_path.lower().endswith('.obj'):
        bpy.ops.wm.obj_import(filepath=abs_path)
    
    new_objects = list(set(bpy.data.objects) - initial_objects)
    if not new_objects:
        return None
    
    # Find root or main mesh
    root_obj = new_objects[0]
    for obj in new_objects:
        if obj.parent is None:
            root_obj = obj
            break
            
    root_obj.name = name
    root_obj.location = location
    root_obj.rotation_euler = rotation
    root_obj.scale = scale
    return root_obj

def build_environment(base_dir):
    env_dir = os.path.join(base_dir, "assets", "medieval_env", "addons", "kaykit_medieval_hexagon_pack", "Assets", "fbx")
    
    # 1. Moonlight (Sun)
    sun_data = bpy.data.lights.new(name="Moonlight", type='SUN')
    sun_data.energy = 2.0
    sun_data.color = (0.5, 0.65, 1.0)
    sun_obj = bpy.data.objects.new("Moonlight", sun_data)
    sun_obj.rotation_euler = (math.radians(50), math.radians(25), math.radians(-45))
    bpy.context.collection.objects.link(sun_obj)
    
    # 2. Ground plane (Cobblestone / Town Square Base)
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 10, 0))
    ground = bpy.context.active_object
    ground.name = "TownSquare_Ground"
    ground_mat = bpy.data.materials.new("Cobblestone_Mat")
    ground_mat.use_nodes = True
    bsdf = ground_mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.08, 0.08, 0.09, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.8
    ground.data.materials.append(ground_mat)

    # 3. Flanking Buildings (Alley Street)
    b_home_a = os.path.join(env_dir, "buildings", "blue", "building_home_A_blue.fbx")
    b_home_b = os.path.join(env_dir, "buildings", "blue", "building_home_B_blue.fbx")
    b_tavern = os.path.join(env_dir, "buildings", "blue", "building_tavern_blue.fbx")
    b_barracks = os.path.join(env_dir, "buildings", "blue", "building_barracks_blue.fbx")
    b_tower_a = os.path.join(env_dir, "buildings", "blue", "building_tower_A_blue.fbx")
    b_tower_b = os.path.join(env_dir, "buildings", "blue", "building_tower_B_blue.fbx")
    
    # Left side buildings
    import_model(b_home_a, "House_Left_1", location=(-5.0, -2.0, 0), rotation=(0, 0, math.radians(90)), scale=(1.5, 1.5, 1.5))
    import_model(b_tower_a, "Tower_Left", location=(-5.2, 8.0, 0), rotation=(0, 0, math.radians(90)), scale=(1.5, 1.5, 1.5))
    import_model(b_tavern, "Tavern_Left", location=(-5.0, 18.0, 0), rotation=(0, 0, math.radians(90)), scale=(1.5, 1.5, 1.5))

    # Right side buildings
    import_model(b_home_b, "House_Right_1", location=(5.0, -1.0, 0), rotation=(0, 0, math.radians(-90)), scale=(1.5, 1.5, 1.5))
    import_model(b_barracks, "Barracks_Right", location=(5.0, 9.0, 0), rotation=(0, 0, math.radians(-90)), scale=(1.5, 1.5, 1.5))
    import_model(b_tower_b, "Tower_Right", location=(5.2, 19.0, 0), rotation=(0, 0, math.radians(-90)), scale=(1.5, 1.5, 1.5))

    # 4. Hiding Obstacles (Barrels & Crates)
    barrel_fbx = os.path.join(env_dir, "decoration", "props", "barrel.fbx")
    crate_fbx = os.path.join(env_dir, "decoration", "props", "crate_A_big.fbx")
    crate_sm = os.path.join(env_dir, "decoration", "props", "crate_B_small.fbx")

    # Cover 1 (Left near start: Y=3)
    import_model(barrel_fbx, "Cover1_Barrel1", location=(-1.8, 3.0, 0), scale=(1.3, 1.3, 1.3))
    import_model(barrel_fbx, "Cover1_Barrel2", location=(-2.4, 3.4, 0), scale=(1.2, 1.2, 1.2))
    import_model(crate_fbx, "Cover1_Crate", location=(-2.1, 2.3, 0), scale=(1.1, 1.1, 1.1))

    # Cover 2 (Right mid-way: Y=11)
    import_model(crate_fbx, "Cover2_CrateBig", location=(2.0, 11.0, 0), scale=(1.4, 1.4, 1.4))
    import_model(crate_sm, "Cover2_CrateSm", location=(2.2, 12.0, 0), scale=(1.2, 1.2, 1.2))
    import_model(barrel_fbx, "Cover2_Barrel", location=(1.5, 11.8, 0), scale=(1.2, 1.2, 1.2))

    # 5. Exit Town Gate (Escape Point: Y=24)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(-3, 23.5, 2.5), scale=(1.2, 1.2, 5.0))
    pillar_l = bpy.context.active_object
    pillar_l.name = "Gate_Pillar_L"
    bpy.ops.mesh.primitive_cube_add(size=1, location=(3, 23.5, 2.5), scale=(1.2, 1.2, 5.0))
    pillar_r = bpy.context.active_object
    pillar_r.name = "Gate_Pillar_R"
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 23.5, 5.2), scale=(7.0, 1.4, 0.8))
    arch = bpy.context.active_object
    arch.name = "Gate_Arch"
    
    # Warm lanterns on the gate pillars
    for x_pos in [-2.5, 2.5]:
        torch_data = bpy.data.lights.new(name=f"Torch_{x_pos}", type='POINT')
        torch_data.energy = 80.0
        torch_data.color = (1.0, 0.65, 0.25) # Warm torchlight
        torch_obj = bpy.data.objects.new(f"Torch_{x_pos}", torch_data)
        torch_obj.location = (x_pos, 23.0, 3.5)
        bpy.context.collection.objects.link(torch_obj)

def setup_characters(base_dir):
    char_dir = os.path.join(base_dir, "assets", "characters", "addons", "kaykit_character_pack_adventures", "Characters", "gltf")
    
    # 1. Hero (Rogue)
    hero_path = os.path.join(char_dir, "Rogue_Hooded.glb")
    hero = import_model(hero_path, "Hero_Rogue", location=(0, -4, 0), scale=(1, 1, 1))
    
    # 2. Guard (Knight)
    guard_path = os.path.join(char_dir, "Knight.glb")
    guard = import_model(guard_path, "Guard_Knight", location=(0, 7, 0), scale=(1.1, 1.1, 1.1))
    
    # 3. Guard Detection Spotlight (Visual Cone)
    spot_data = bpy.data.lights.new(name="Guard_Detection_Spot", type='SPOT')
    spot_data.energy = 250.0
    spot_data.color = (1.0, 0.9, 0.5) # Guard lantern cone
    spot_data.spot_size = math.radians(45)
    spot_data.spot_blend = 0.2
    
    spot_obj = bpy.data.objects.new("Guard_Spotlight", spot_data)
    spot_obj.location = (0, 0.4, 1.4)
    spot_obj.rotation_euler = (math.radians(-65), 0, 0)
    bpy.context.collection.objects.link(spot_obj)
    
    # Parent detection spotlight to guard
    if guard:
        spot_obj.parent = guard
        
    return hero, guard

def setup_tpp_camera(hero):
    cam_data = bpy.data.cameras.new("TPP_Camera")
    cam_data.lens = 35 # Cinematic wide angle
    cam_data.clip_start = 0.1
    cam_data.clip_end = 200
    
    cam_obj = bpy.data.objects.new("TPP_Camera", cam_data)
    cam_obj.location = (0, -7.5, 2.2) # Behind and slightly above hero
    cam_obj.rotation_euler = (math.radians(78), 0, 0)
    bpy.context.collection.objects.link(cam_obj)
    bpy.context.scene.camera = cam_obj
    
    return cam_obj

def animate_scene(hero, guard, camera):
    """
    Keyframe the entire sneak and escape sequence (360 frames / 15 seconds)
    """
    # ================= GUARD PATROL ANIMATION =================
    # Patrol route: Walks Y=6 -> Y=14 -> pauses and scans -> returns to Y=6
    guard_keyframes = [
        # Frame, Location (x, y, z), Rotation_Z (degrees)
        (1,   (0.0, 6.0, 0), 0),       # Facing forward (Y+)
        (70,  (0.0, 14.0, 0), 0),      # Reached upper post
        (90,  (0.0, 14.0, 0), -60),    # Turns to scan right
        (130, (0.0, 14.0, 0), 60),     # Turns to scan left (towards barrels!)
        (160, (0.0, 14.0, 0), 180),    # Turns around to walk back
        (230, (0.0, 6.0, 0), 180),     # Walks back to Y=6
        (260, (0.0, 6.0, 0), 0),       # Turns forward again
        (360, (0.0, 12.0, 0), 0),      # Patrolling
    ]
    for frame, loc, rot_z in guard_keyframes:
        guard.location = loc
        guard.rotation_euler = (0, 0, math.radians(rot_z))
        guard.keyframe_insert(data_path="location", frame=frame)
        guard.keyframe_insert(data_path="rotation_euler", frame=frame)

    # ================= HERO SNEAK & ESCAPE ANIMATION =================
    hero_keyframes = [
        # Frame, Location (x, y, z), Rotation_Z (degrees)
        (1,   (0.0, -4.0, 0), 0),      # Ready at entrance
        (45,  (-2.1, 1.8, 0), -15),    # SNEAK: Dashes behind Cover 1 (barrels)
        (140, (-2.1, 1.8, 0), 0),      # HIDING: Freezes behind barrels as guard scans
        (170, (1.8, 9.8, 0), 20),      # SPRINT TO COVER 2: Crosses street behind crates
        (220, (1.8, 9.8, 0), 0),       # HIDING: Behind crates as guard walks down
        (250, (0.0, 15.0, 0), 0),      # ESCAPE SPRINT: Guard's back is turned, hero dashes!
        (300, (0.0, 23.0, 0), 0),      # REACHES GATE: Passes through the arches!
        (360, (0.0, 28.0, 0), 0),      # ESCAPED: Continues into freedom
    ]
    for frame, loc, rot_z in hero_keyframes:
        hero.location = loc
        hero.rotation_euler = (0, 0, math.radians(rot_z))
        hero.keyframe_insert(data_path="location", frame=frame)
        hero.keyframe_insert(data_path="rotation_euler", frame=frame)

    # ================= TPP DYNAMIC CAMERA ANIMATION =================
    # Follows behind player, smoothly elevating at the gate for the escape shot
    cam_keyframes = [
        (1,   (0.0, -7.5, 2.2), (math.radians(78), 0, 0)),
        (45,  (-2.0, -1.8, 2.0), (math.radians(76), 0, math.radians(5))),
        (140, (-2.0, -1.8, 2.0), (math.radians(76), 0, math.radians(5))),
        (170, (1.5, 6.2, 2.2), (math.radians(76), 0, math.radians(-5))),
        (220, (1.5, 6.2, 2.2), (math.radians(76), 0, math.radians(-5))),
        (250, (0.0, 11.5, 2.5), (math.radians(78), 0, 0)),
        (300, (0.0, 18.5, 3.2), (math.radians(70), 0, 0)),
        (360, (0.0, 21.0, 4.5), (math.radians(55), 0, 0)), # Hero escapes, camera rises
    ]
    for frame, loc, rot in cam_keyframes:
        camera.location = loc
        camera.rotation_euler = rot
        camera.keyframe_insert(data_path="location", frame=frame)
        camera.keyframe_insert(data_path="rotation_euler", frame=frame)

def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    clean_scene()
    set_render_settings()
    build_environment(base_dir)
    hero, guard = setup_characters(base_dir)
    camera = setup_tpp_camera(hero)
    animate_scene(hero, guard, camera)
    
    output_blend = os.path.join(base_dir, "Swordigo_Stealth_Escape.blend")
    bpy.ops.wm.save_as_mainfile(filepath=output_blend)
    print(f"SUCCESS: Scene built and saved to {output_blend}")

if __name__ == "__main__":
    main()
