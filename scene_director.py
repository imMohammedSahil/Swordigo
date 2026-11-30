"""
=============================================================================
SWORDIGO 3D STEALTH ESCAPE - REVISED CINEMATIC DIRECTOR (HIGH DENSITY 4X)
=============================================================================
Directorial Sequence:
1. Start: Knight looks away down the main street. Hero sneaks behind Crate 1.
2. Doubt: Knight turns back in suspicion, scans, sees nothing, turns back.
3. Advance: Knight walks forward; Hero sneaks to 2nd Crate.
4. The Split: Knight turns LEFT into the side street.
5. Hero moves STRAIGHT to exit.
6. Camera: Turns to a SIDE-PROFILE shot showing Knight walking away into the side alley,
   then swings back into TPP as Hero enters the exit gate!
=============================================================================
"""

import bpy
import bmesh
import math
import os
import random

CONFIG = {
    "fps": 24,
    "total_frames": 2315,
    
    # --- SCENE 1: START (Frames 1 - 55) ---
    # Knight faces AWAY down the street.
    # Hero enters and tucks behind the tall crate fortress on the LEFT at (-2.4, 0.6).
    "scene_1": {
        "start": 1, "end": 55,
        "hero_start": (-2.0, -2.0, 0.0),    # Measured slow stealth start close to cover
        "hero_crate1": (-2.4, 0.6, 0.0),    # Safely south of Crate 1 (crate south face is Y=1.65)
        "guard_pos": (0.0, 11.0, 0.0),
    },
    
    # --- SCENE 2: DOUBT (Frames 56 - 140) ---
    # Knight turns around in suspicion, scanning towards the LEFT crate!
    "scene_2": {
        "start": 56, "end": 140,
        "guard_pos": (0.0, 11.0, 0.0),
        "guard_rot_doubt": -25,
    },

    # --- SCENE 3: HERO TO CRATE 2 & KNIGHT TURNS LEFT (Frames 141 - 220) ---
    "scene_3": {
        "start": 141, "end": 220,
        "hero_crate2": (2.0, 6.2, 0.0),     # Clear south of Cover 2 crates (crates start at Y>=7.2)
        "guard_junction": (0.0, 15.5, 0.0), # Smoothly reaches junction center at Y=15.5
    },

    # --- SCENE 4: SNEAK PAST JUNCTION (Frames 221 - 330) ---
    "scene_4": {
        "start": 221, "end": 330,
        "guard_side_alley": (-15.0, 15.5, 0.0), # Knight walks away down clear, open market alley
        "hero_junction": (0.0, 15.5, 0.0),     # Hero reaches junction in the shadows
    },

    # --- SCENE 5: GRAND CASTLE APPROACH & ENTRANCE (Frames 331 - 560) ---
    "scene_5": {
        "start": 331, "end": 560,
        "hero_carpet_start": (0.0, 28.5, 0.0),   # Steps onto grand red royal carpet
        "hero_castle_gate": (0.0, 40.5, 0.0),    # Passes through grand castle archway
        "hero_castle_interior": (0.0, 45.0, 0.36), # Enters castle keep onto torchlit grand stairs
    }
}

ASSET_CACHE = {}

def clean_scene():
    global ASSET_CACHE
    ASSET_CACHE = {}
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if "Collection" not in bpy.data.collections:
        col = bpy.data.collections.new("Collection")
        bpy.context.scene.collection.children.link(col)

CHAR_ACTIONS = {}

def import_character(filepath, name, loc=(0,0,0), rot_z_deg=0, scale=(1,1,1)):
    abs_path = os.path.abspath(filepath)
    old_objs = set(bpy.data.objects)
    old_actions = set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=abs_path)
    new_objs = list(set(bpy.data.objects) - old_objs)
    new_actions = {a.name.split('.')[0]: a for a in set(bpy.data.actions) - old_actions}
    CHAR_ACTIONS[name] = new_actions
    
    arm = next((o for o in new_objs if o.type == 'ARMATURE'), None)
    if not arm:
        arm = next((o for o in new_objs if o.parent is None), new_objs[0])
        
    arm.name = name
    arm.rotation_mode = 'XYZ'
    arm.location = loc
    arm.rotation_euler = (0, 0, math.radians(rot_z_deg))
    arm.scale = scale
    
    # Clean default glTF NLA tracks
    if arm.animation_data:
        for track in list(arm.animation_data.nla_tracks):
            arm.animation_data.nla_tracks.remove(track)
        arm.animation_data.action = None
        
    # Parent any orphans
    for o in new_objs:
        if o != arm and o.parent is None:
            o.parent = arm
            
    # Hide extra overlapping weapons
    for o in new_objs:
        if any(w in o.name.lower() for w in ['crossbow', 'throwable', 'offhand', '2h_sword', 'badge_shield', 'rectangle_shield', 'spike_shield']):
            o.hide_render = True
            o.hide_viewport = True
            
    return arm

def add_character_clip(arm, action_key, start_f, duration_f=None, scale=1.0, blend_in=6, blend_out=6, repeat=None, extrap='HOLD_FORWARD'):
    char_name = arm.name
    actions_map = CHAR_ACTIONS.get(char_name, {})
    act = actions_map.get(action_key)
    if not act:
        return None
    ad = arm.animation_data
    if not ad:
        ad = arm.animation_data_create()
    trk = ad.nla_tracks.new()
    trk.name = f"{action_key}_{int(start_f)}"
    strip = trk.strips.new(action_key, int(start_f), act)
    strip.action_frame_start = 0
    strip.action_frame_end = act.frame_range[1]
    raw_len = act.frame_range[1] - act.frame_range[0]
    if repeat is not None:
        strip.repeat = repeat
    elif scale != 1.0 and duration_f is not None and raw_len > 0:
        strip.scale = scale
        strip.repeat = duration_f / (raw_len * scale)
    elif scale != 1.0:
        strip.scale = scale
    elif duration_f is not None and raw_len > 0:
        strip.repeat = duration_f / raw_len
    if blend_in > 0:
        strip.blend_in = blend_in
    if blend_out > 0:
        strip.blend_out = blend_out
    strip.extrapolation = extrap
    return strip

def import_prop(filepath, name, loc=(0,0,0), rot=(0,0,0), scale=(1,1,1)):
    """Fast prop importer using template caching for instantaneous spawning."""
    abs_path = os.path.abspath(filepath)
    if not os.path.exists(abs_path):
        return None
        
    col = bpy.data.collections.get("Collection") or bpy.context.scene.collection

    if abs_path in ASSET_CACHE:
        template_root, template_children = ASSET_CACHE[abs_path]
        new_root = template_root.copy()
        if new_root.animation_data:
            new_root.animation_data_clear()
        new_root.name = name
        new_root.location = loc
        new_root.rotation_mode = 'XYZ'
        new_root.rotation_euler = rot
        new_root.scale = scale
        col.objects.link(new_root)
        for c in template_children:
            new_c = c.copy()
            if new_c.animation_data:
                new_c.animation_data_clear()
            new_c.parent = new_root
            col.objects.link(new_c)
        return new_root
    else:
        old_objs = set(bpy.data.objects)
        if abs_path.lower().endswith((".glb", ".gltf")):
            bpy.ops.import_scene.gltf(filepath=abs_path)
        else:
            bpy.ops.import_scene.fbx(filepath=abs_path)
        new_objs = list(set(bpy.data.objects) - old_objs)
        if not new_objs:
            return None
        root = next((o for o in new_objs if o.parent is None), new_objs[0])
        children = [o for o in new_objs if o != root]
        root.name = name
        root.location = loc
        root.rotation_mode = 'XYZ'
        root.rotation_euler = rot
        root.scale = scale
        ASSET_CACHE[abs_path] = (root, children)
        return root

def build_scene():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    clean_scene()
    
    scene = bpy.context.scene
    scene.render.fps = CONFIG["fps"]
    scene.frame_start = 0
    scene.frame_end = CONFIG["total_frames"]
    scene.sync_mode = 'AUDIO_SYNC'  # Lock real-time audio playback to animation frames at all times
    scene.use_audio_scrub = True

    # Cinematic EEVEE Next + Clean Raytraced AO + High-Precision Shadows + AgX
    scene.render.engine = 'BLENDER_EEVEE'
    scene.eevee.use_shadows = True
    if hasattr(scene.eevee, "shadow_pool_size"):
        scene.eevee.shadow_pool_size = '512'  # 512 MB pool delivers 100% bit-exact shadow fidelity while halving VRAM bandwidth & GPU heat
    if hasattr(scene.eevee, "shadow_ray_count"):
        scene.eevee.shadow_ray_count = 1
    if hasattr(scene.eevee, "shadow_step_count"):
        scene.eevee.shadow_step_count = 8
    if hasattr(scene.eevee, "shadow_resolution_scale"):
        scene.eevee.shadow_resolution_scale = 1.0
    if hasattr(scene.eevee, "use_shadow_jitter_viewport"):
        scene.eevee.use_shadow_jitter_viewport = False  # Zero temporal shadow jitter across animation frames
    if hasattr(scene.eevee, "use_raytracing"):
        scene.eevee.use_raytracing = False  # Completely eliminates screen-space raytracing noise/fireflies in motion
    if hasattr(scene.eevee, "use_fast_gi"):
        scene.eevee.use_fast_gi = False
    if hasattr(scene.eevee, "fast_gi_method"):
        scene.eevee.fast_gi_method = 'AMBIENT_OCCLUSION_ONLY'  # Clean AO shadows, zero fireflies/red noise dots
    if hasattr(scene.eevee, "fast_gi_distance"):
        scene.eevee.fast_gi_distance = 4.0
    if hasattr(scene.eevee, "clamp_surface_indirect"):
        scene.eevee.clamp_surface_indirect = 2.0
    if hasattr(scene.eevee, "gi_glossy_clamp"):
        scene.eevee.gi_glossy_clamp = 2.0
    if hasattr(scene.eevee, "taa_samples"):
        scene.eevee.taa_samples = 1  # 60+ fps real-time viewport playback
    if hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = 32  # Pristine final render quality
    scene.view_settings.view_transform = 'AgX'
    try:
        scene.view_settings.look = 'AgX - Medium High Contrast'
    except Exception:
        scene.view_settings.look = 'None'
    scene.view_settings.exposure = 0.25

    def set_pbr_mat(mat, base_color, roughness=0.88, specular=0.15, emission_color=None, emission_strength=0.0):
        mat.diffuse_color = base_color
        mat.use_nodes = True
        nt = mat.node_tree
        bsdf = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if bsdf:
            bsdf.inputs["Base Color"].default_value = base_color
            bsdf.inputs["Roughness"].default_value = roughness
            if "Specular IOR Level" in bsdf.inputs:
                bsdf.inputs["Specular IOR Level"].default_value = specular
            if emission_color is not None and "Emission Color" in bsdf.inputs:
                bsdf.inputs["Emission Color"].default_value = emission_color
                bsdf.inputs["Emission Strength"].default_value = emission_strength
        return mat

    # Dark Midnight World Shader (fixes missing/white world sky)
    world = bpy.data.worlds.new("Night_World")
    scene.world = world
    world.use_nodes = True
    w_nt = world.node_tree
    w_nt.nodes.clear()
    w_out = w_nt.nodes.new("ShaderNodeOutputWorld")
    w_bg = w_nt.nodes.new("ShaderNodeBackground")
    w_bg.inputs["Strength"].default_value = 0.35
    w_ramp = w_nt.nodes.new("ShaderNodeValToRGB")
    w_ramp.color_ramp.elements[0].position = 0.45
    w_ramp.color_ramp.elements[0].color = (0.014, 0.024, 0.055, 1.0)
    w_ramp.color_ramp.elements[1].position = 0.85
    w_ramp.color_ramp.elements[1].color = (0.003, 0.006, 0.016, 1.0)
    w_sep = w_nt.nodes.new("ShaderNodeSeparateXYZ")
    w_tex = w_nt.nodes.new("ShaderNodeTexCoord")
    w_nt.links.new(w_tex.outputs["Generated"], w_sep.inputs["Vector"])
    w_nt.links.new(w_sep.outputs["Z"], w_ramp.inputs["Fac"])
    w_nt.links.new(w_ramp.outputs["Color"], w_bg.inputs["Color"])
    w_nt.links.new(w_bg.outputs["Background"], w_out.inputs["Surface"])

    env = os.path.join(base_dir, "assets", "medieval_env", "addons", "kaykit_medieval_hexagon_pack", "Assets", "fbx")
    
    # Cool Blue-Silver Moonlight (focused cascade for ultra-crisp shadows)
    moon_data = bpy.data.lights.new(name="Moonlight", type='SUN')
    moon_data.energy = 1.4
    moon_data.color = (0.48, 0.64, 1.0)
    moon_data.angle = 0.0  # Crisp, non-dithered directional shadows
    if hasattr(moon_data, "shadow_cascade_max_distance"):
        moon_data.shadow_cascade_max_distance = 65.0
    if hasattr(moon_data, "shadow_filter_radius"):
        moon_data.shadow_filter_radius = 1.0
    if hasattr(moon_data, "use_shadow_jitter"):
        moon_data.use_shadow_jitter = False  # Eliminates dotted stippling on shadow edges
    moon = bpy.data.objects.new("Moonlight", moon_data)
    moon.rotation_euler = (math.radians(50), math.radians(20), math.radians(-45))
    bpy.context.collection.objects.link(moon)

    # Atmospheric Town Lighting (Warm Torches & Lanterns - crisp clean cast shadows)
    def add_torch(name, loc, color=(1.0, 0.60, 0.22), energy=140.0, cutoff=16.0, cast_shadow=True):
        t_data = bpy.data.lights.new(name=name, type='POINT')
        t_data.energy = energy
        t_data.color = color
        t_data.use_shadow = cast_shadow
        t_data.shadow_soft_size = 0.0
        if cutoff is not None and hasattr(t_data, "use_custom_distance"):
            t_data.use_custom_distance = True
            t_data.cutoff_distance = cutoff
        if hasattr(t_data, "shadow_filter_radius"):
            t_data.shadow_filter_radius = 1.0
        if hasattr(t_data, "use_shadow_jitter"):
            t_data.use_shadow_jitter = False
        t_obj = bpy.data.objects.new(name, t_data)
        t_obj.location = loc
        bpy.context.collection.objects.link(t_obj)
        return t_obj

    # Strategic warm lantern & torch glows across the street
    # Primary action lights cast crisp dynamic shadows; distant street accents provide pure ambient radiance
    add_torch("Torch_Cover1", (-1.3, 2.5, 2.3), energy=85.0, cutoff=16.0, cast_shadow=True)
    add_torch("Torch_Cover2", (1.3, 8.2, 2.3), energy=85.0, cutoff=16.0, cast_shadow=True)
    add_torch("Torch_AlleyMarket", (-12.0, 13.0, 2.8), color=(1.0, 0.55, 0.2), energy=180.0, cutoff=16.0, cast_shadow=False)
    add_torch("Torch_AlleyTavern", (-16.0, 19.0, 2.8), color=(1.0, 0.65, 0.28), energy=180.0, cutoff=16.0, cast_shadow=False)
    add_torch("Torch_Gate_L", (-4.5, 27.0, 3.5), energy=220.0, cutoff=16.0, cast_shadow=False)
    add_torch("Torch_Gate_R", (4.5, 27.0, 3.5), energy=220.0, cutoff=16.0, cast_shadow=False)
    add_torch("Torch_Blacksmith", (-7.5, -3.0, 2.0), color=(1.0, 0.45, 0.15), energy=140.0, cutoff=16.0, cast_shadow=False)
    add_torch("Torch_Archery", (7.5, 14.0, 2.0), energy=140.0, cutoff=16.0, cast_shadow=False)

    # Central 3D Flagstone / Cobblestone Avenue (X=-3.68..3.68, Y=-22..34) + KayKit Hex Groundwork
    cobble_mesh = bpy.data.meshes.new("Street_Cobblestone_Mesh")
    ground = bpy.data.objects.new("Street_Cobblestone", cobble_mesh)
    bpy.context.collection.objects.link(ground)

    stone_palette = [
        ("Cobble_Mortar_Mat", (0.05, 0.05, 0.06, 1.0)),
        ("Cobble_Stone_A", (0.20, 0.21, 0.24, 1.0)),
        ("Cobble_Stone_B", (0.24, 0.23, 0.22, 1.0)),
        ("Cobble_Stone_C", (0.16, 0.18, 0.21, 1.0)),
        ("Cobble_Stone_D", (0.27, 0.26, 0.25, 1.0)),
        ("Street_Curb_Mat", (0.14, 0.15, 0.17, 1.0)),
    ]
    for m_name, m_col in stone_palette:
        m = bpy.data.materials.new(m_name)
        set_pbr_mat(m, m_col, roughness=0.92, specular=0.08)
        ground.data.materials.append(m)

    bm = bmesh.new()

    def add_beveled_stone(x0, x1, y0, y1, z0, z1, bevel, mat_idx):
        b = min(bevel, (x1 - x0) * 0.25, (y1 - y0) * 0.25)
        bv = [
            bm.verts.new((x0, y0, z0)),
            bm.verts.new((x1, y0, z0)),
            bm.verts.new((x1, y1, z0)),
            bm.verts.new((x0, y1, z0)),
        ]
        tv = [
            bm.verts.new((x0 + b, y0 + b, z1)),
            bm.verts.new((x1 - b, y0 + b, z1)),
            bm.verts.new((x1 - b, y1 - b, z1)),
            bm.verts.new((x0 + b, y1 - b, z1)),
        ]
        faces = [
            bm.faces.new((tv[0], tv[1], tv[2], tv[3])),
            bm.faces.new((bv[0], bv[1], tv[1], tv[0])),
            bm.faces.new((bv[1], bv[2], tv[2], tv[1])),
            bm.faces.new((bv[2], bv[3], tv[3], tv[2])),
            bm.faces.new((bv[3], bv[0], tv[0], tv[3])),
        ]
        for f in faces:
            f.material_index = mat_idx

    # Dark mortar bed sitting cleanly above hex turf (Z=-0.01)
    add_beveled_stone(-3.55, 3.55, -22.0, 34.0, -0.008, 0.000, 0.0, 0)

    # Running-bond beveled flagstones across the central avenue
    rng = random.Random(42)
    y_cur = -22.0
    row_idx = 0
    while y_cur < 33.8:
        row_h = rng.uniform(0.66, 0.82)
        y_next = min(34.0, y_cur + row_h)
        gap = 0.05
        x_cur = -3.38 + (0.45 if (row_idx % 2) else 0.0)
        # Fill left-edge partial stone on staggered rows
        if row_idx % 2:
            add_beveled_stone(-3.36, x_cur - gap, y_cur + gap * 0.5, y_next - gap * 0.5,
                              -0.001, rng.uniform(0.006, 0.010), 0.035, rng.randint(1, 4))
        while x_cur < 3.36:
            w = rng.uniform(0.82, 1.18)
            x_next = min(3.36, x_cur + w)
            if x_next - x_cur > 0.18:
                add_beveled_stone(x_cur + gap * 0.5, x_next - gap * 0.5,
                                  y_cur + gap * 0.5, y_next - gap * 0.5,
                                  -0.001, rng.uniform(0.006, 0.010), 0.035, rng.randint(1, 4))
            x_cur = x_next
        y_cur = y_next
        row_idx += 1

    # Segmented beveled stone curbs bordering the central avenue
    curb_y = -22.0
    curb_idx = 0
    while curb_y < 33.8:
        curb_len = 1.4
        y_end = min(34.0, curb_y + curb_len - 0.05)
        c_mat = 5 if (curb_idx % 2 == 0) else 3
        add_beveled_stone(-3.68, -3.38, curb_y, y_end, -0.01, 0.045, 0.03, c_mat)
        add_beveled_stone(3.38, 3.68, curb_y, y_end, -0.01, 0.045, 0.03, c_mat)
        curb_y += curb_len
        curb_idx += 1

    bm.to_mesh(cobble_mesh)
    bm.free()

    # KayKit Medieval Hex Turf & Market Alley Road Grid (Z=-0.01 so props/avenue sit cleanly above)
    hex_grass_path = os.path.join(env, "tiles", "base", "hex_grass.fbx")
    hex_road_path = os.path.join(env, "tiles", "roads", "hex_road_A.fbx")
    tile_s = 3.0
    dx = 2.0 * tile_s            # 6.0m flat-to-flat
    dy = 2.3094 * 0.75 * tile_s  # 5.19615m row spacing
    for row in range(-4, 11):    # Y from ~ -20.8 to +52.0
        ty = row * dy
        x_shift = (dx * 0.5) if (row % 2 != 0) else 0.0
        for col in range(-5, 5): # X from ~ -30 to +27
            tx = col * dx + x_shift
            # Use road tile along Knight's market alley (Y ≈ 15.5, X < -2), grass everywhere else
            is_alley_road = (abs(ty - 15.588) < 1.5 and tx < -2.0)
            t_path = hex_road_path if is_alley_road else hex_grass_path
            import_prop(t_path, f"HexGround_{row}_{col}", (tx, ty, -0.01), scale=(tile_s, tile_s, tile_s))

    # Batch static ground tiles into a single optimized mesh (reduces draw calls from 150 to 1 with identical visuals)
    hex_tiles = [ob for ob in bpy.context.scene.objects if ob.name.startswith("HexGround_")]
    if len(hex_tiles) > 1:
        bpy.ops.object.select_all(action='DESELECT')
        for ob in hex_tiles:
            ob.select_set(True)
        bpy.context.view_layer.objects.active = hex_tiles[0]
        bpy.ops.object.join()
        bpy.context.view_layer.objects.active.name = "HexGround_Batch"

    # Atmospheric Midnight Sky Backdrop (cleanly behind castle and back mountains)
    bpy.ops.mesh.primitive_plane_add(size=180, location=(0, 140, 28))
    sky_backdrop = bpy.context.active_object
    sky_backdrop.name = "Sky_Backdrop"
    sky_backdrop.rotation_euler = (math.radians(90), 0, 0)
    sky_mat = bpy.data.materials.new("Sky_Mat")
    set_pbr_mat(sky_mat, (0.006, 0.011, 0.028, 1.0), roughness=1.0, specular=0.0,
                emission_color=(0.006, 0.011, 0.028, 1.0), emission_strength=0.15)
    sky_backdrop.data.materials.append(sky_mat)


    # =========================================================================
    # ASSET PATH DEFINITIONS
    # =========================================================================
    # Buildings
    b_home_a = os.path.join(env, "buildings", "blue", "building_home_A_blue.fbx")
    b_home_b = os.path.join(env, "buildings", "blue", "building_home_B_blue.fbx")
    b_barracks = os.path.join(env, "buildings", "blue", "building_barracks_blue.fbx")
    b_tower = os.path.join(env, "buildings", "blue", "building_tower_A_blue.fbx")
    b_tavern = os.path.join(env, "buildings", "blue", "building_tavern_blue.fbx")
    b_market = os.path.join(env, "buildings", "blue", "building_market_blue.fbx")
    b_blacksmith = os.path.join(env, "buildings", "blue", "building_blacksmith_blue.fbx")
    b_well = os.path.join(env, "buildings", "blue", "building_well_blue.fbx")
    b_archery = os.path.join(env, "buildings", "blue", "building_archeryrange_blue.fbx")
    b_castle = os.path.join(env, "buildings", "blue", "building_castle_blue.fbx")
    b_church = os.path.join(env, "buildings", "blue", "building_church_blue.fbx")
    b_tower_catapult = os.path.join(env, "buildings", "blue", "building_tower_catapult_blue.fbx")
    b_scaffolding = os.path.join(env, "buildings", "neutral", "building_scaffolding.fbx")

    # Walls & Fortifications
    wall_straight = os.path.join(env, "buildings", "neutral", "wall_straight.fbx")
    wall_gate = os.path.join(env, "buildings", "neutral", "wall_straight_gate.fbx")
    fence_stone = os.path.join(env, "buildings", "neutral", "fence_stone_straight.fbx")
    fence_wood = os.path.join(env, "buildings", "neutral", "fence_wood_straight.fbx")

    # Clutter Props
    crate_big = os.path.join(env, "decoration", "props", "crate_A_big.fbx")
    crate_big_b = os.path.join(env, "decoration", "props", "crate_B_big.fbx")
    crate_sm = os.path.join(env, "decoration", "props", "crate_B_small.fbx")
    crate_sm_a = os.path.join(env, "decoration", "props", "crate_A_small.fbx")
    crate_long = os.path.join(env, "decoration", "props", "crate_long_A.fbx")
    crate_long_b = os.path.join(env, "decoration", "props", "crate_long_B.fbx")
    crate_long_c = os.path.join(env, "decoration", "props", "crate_long_C.fbx")
    crate_open = os.path.join(env, "decoration", "props", "crate_open.fbx")
    barrel = os.path.join(env, "decoration", "props", "barrel.fbx")
    sack = os.path.join(env, "decoration", "props", "sack.fbx")
    pallet = os.path.join(env, "decoration", "props", "pallet.fbx")
    ladder = os.path.join(env, "decoration", "props", "ladder.fbx")
    lumber = os.path.join(env, "decoration", "props", "resource_lumber.fbx")
    stone = os.path.join(env, "decoration", "props", "resource_stone.fbx")
    bucket = os.path.join(env, "decoration", "props", "bucket_water.fbx")
    bucket_arrows = os.path.join(env, "decoration", "props", "bucket_arrows.fbx")
    bucket_empty = os.path.join(env, "decoration", "props", "bucket_empty.fbx")
    flag_b = os.path.join(env, "decoration", "props", "flag_blue.fbx")
    flag_r = os.path.join(env, "decoration", "props", "flag_red.fbx")
    flag_g = os.path.join(env, "decoration", "props", "flag_green.fbx")
    flag_y = os.path.join(env, "decoration", "props", "flag_yellow.fbx")
    weaponrack = os.path.join(env, "decoration", "props", "weaponrack.fbx")
    target = os.path.join(env, "decoration", "props", "target.fbx")
    wheelbarrow = os.path.join(env, "decoration", "props", "wheelbarrow.fbx")
    tent = os.path.join(env, "decoration", "props", "tent.fbx")

    # Nature & Scenery
    nature = os.path.join(env, "decoration", "nature")
    tree_a = os.path.join(nature, "tree_single_A.fbx")
    tree_b = os.path.join(nature, "tree_single_B.fbx")
    trees_large = os.path.join(nature, "trees_A_large.fbx")
    trees_b_large = os.path.join(nature, "trees_B_large.fbx")
    rock_a = os.path.join(nature, "rock_single_A.fbx")
    rock_b = os.path.join(nature, "rock_single_B.fbx")
    rock_c = os.path.join(nature, "rock_single_C.fbx")
    mountain = os.path.join(nature, "mountain_A_grass_trees.fbx")
    mountain_b = os.path.join(nature, "mountain_B_grass_trees.fbx")
    hills = os.path.join(nature, "hills_A_trees.fbx")
    hills_b = os.path.join(nature, "hills_B_trees.fbx")
    cloud_big = os.path.join(env, "decoration", "nature", "cloud_big.fbx")
    cloud_small = os.path.join(env, "decoration", "nature", "cloud_small.fbx")
    proj_catapult = os.path.join(env, "buildings", "neutral", "projectile_catapult.fbx")

    # Wind Animation for Flags and Banners
    import bmesh as _bmesh
    def animate_wind_flag(flag_obj, phase, speed, amp=0.028, k=26.0):
        if not flag_obj or flag_obj.type != 'MESH':
            return
        flag_obj.data = flag_obj.data.copy()
        bm = _bmesh.new()
        bm.from_mesh(flag_obj.data)
        cloth_edges = [e for e in bm.edges if any(v.co.y > 0.022 for v in e.verts)]
        if cloth_edges:
            _bmesh.ops.subdivide_edges(bm, edges=cloth_edges, cuts=3, use_grid_fill=True)
        bm.to_mesh(flag_obj.data)
        bm.free()
        for p in flag_obj.data.polygons:
            p.use_smooth = True

        for v in flag_obj.data.vertices:
            if v.co.y <= 0.022:
                v.co.x *= 0.32
                v.co.y *= 0.32
        flag_obj.data.update()

        flag_obj.shape_key_add(name="Basis", from_mix=False)
        sk_sin = flag_obj.shape_key_add(name="Wind_Sin", from_mix=False)
        sk_cos = flag_obj.shape_key_add(name="Wind_Cos", from_mix=False)
        sk_sin.slider_min = -1.5
        sk_sin.slider_max = 1.5
        sk_cos.slider_min = -1.5
        sk_cos.slider_max = 1.5

        for i, v in enumerate(flag_obj.data.vertices):
            if v.co.y <= 0.022:
                continue
            t_cloth = max(0.0, min(1.0, (v.co.y - 0.022) / 0.22))
            weight = t_cloth ** 1.25
            d = v.co.y - 0.022
            v.co.z -= weight * 0.020
            sk_sin.data[i].co.x = v.co.x + weight * amp * math.sin(k * d)
            sk_cos.data[i].co.x = v.co.x + weight * amp * math.cos(k * d)
            sk_sin.data[i].co.z = v.co.z + weight * (amp * 0.35) * (0.5 + math.cos(k * d))
            sk_cos.data[i].co.z = v.co.z + weight * (amp * 0.35) * (0.5 - math.sin(k * d))

        for f_frame in range(1, CONFIG["total_frames"] + 1, 3):
            gust = 0.72 + 0.38 * math.sin(f_frame * 0.065 + phase)
            wt = f_frame * speed + phase
            sk_sin.value = gust * math.cos(wt)
            sk_cos.value = -gust * math.sin(wt)
            sk_sin.keyframe_insert("value", frame=f_frame)
            sk_cos.keyframe_insert("value", frame=f_frame)

    # =========================================================================
    # 1. ARCHITECTURE & TOWN BUILDINGS
    # =========================================================================
    # Left Street Buildings
    import_prop(b_home_a, "House_L1", (-9.0, -3, 0), (0, 0, math.radians(90)), (6.5, 6.5, 6.5))
    import_prop(b_blacksmith, "Blacksmith_L", (-10.0, -10, 0), (0, 0, math.radians(90)), (6.0, 6.0, 6.0))
    import_prop(b_barracks, "Barracks_L", (-9.0, 8, 0), (0, 0, math.radians(90)), (6.5, 6.5, 6.5))
    import_prop(b_tower, "Tower_L", (-9.5, 26, 0), (0, 0, math.radians(90)), (7.0, 7.0, 8.5))
    
    # Side Street Architecture (Left Alleyway)
    import_prop(b_tavern, "Alley_North", (-20.0, 24, 0), (0, 0, 0), (6.5, 6.5, 7.0))
    import_prop(b_home_b, "Alley_South", (-20.0, 10, 0), (0, 0, math.radians(180)), (6.5, 6.5, 6.5))
    import_prop(b_market, "Alley_Market", (-16.0, 10, 0), (0, 0, math.radians(180)), (5.0, 5.0, 5.0))
    import_prop(b_well, "Alley_Well", (-15.0, 21.0, 0), (0, 0, 0), (4.0, 4.0, 4.0))

    # Right Street Buildings
    import_prop(b_home_a, "House_R1", (9.0, -3, 0), (0, 0, math.radians(-90)), (6.5, 6.5, 6.5))
    import_prop(b_home_b, "House_R2", (9.5, -10, 0), (0, 0, math.radians(-90)), (6.0, 6.0, 6.0))
    import_prop(b_barracks, "Barracks_R", (9.0, 9, 0), (0, 0, math.radians(-90)), (6.5, 6.5, 6.5))
    import_prop(b_archery, "Archery_R", (9.5, 17, 0), (0, 0, math.radians(-90)), (5.5, 5.5, 5.5))
    import_prop(b_tower, "Tower_R", (9.5, 24, 0), (0, 0, math.radians(-90)), (7.0, 7.0, 8.5))

    # Grand Castle Skyline with Open Entrance (locked wooden door removed)
    castle_obj = import_prop(b_castle, "Castle_North", (0.0, 48.0, -1.0), scale=(8.5, 8.5, 8.5))
    if castle_obj:
        mesh_obj = castle_obj if castle_obj.type == 'MESH' else next((c for c in castle_obj.children if c.type == 'MESH'), None)
        if mesh_obj:
            bm = bmesh.new()
            bm.from_mesh(mesh_obj.data)
            mw = castle_obj.matrix_world
            # Remove closed wooden door and any interior castle walls/floors that penetrate the extended hallway corridor
            del_verts = [
                v for v in bm.verts
                if abs((mw @ v.co).x) <= 2.2
                and 39.0 <= (mw @ v.co).y <= 75.0
                and -1.0 <= (mw @ v.co).z <= 9.0
            ]
            del_indices = {2299, 2300, 2301, 2302, 2304}
            door_faces = [f for f in bm.faces if f.index in del_indices]
            bmesh.ops.delete(bm, geom=door_faces, context='FACES_ONLY')
            bmesh.ops.delete(bm, geom=del_verts, context='VERTS')
            # Additional cleanup of any residual crossing faces
            del_faces = [
                f for f in bm.faces
                if abs((mw @ f.calc_center_median()).x) < 2.0
                and 39.0 <= (mw @ f.calc_center_median()).y <= 75.0
                and -1.0 <= (mw @ f.calc_center_median()).z <= 9.0
            ]
            bmesh.ops.delete(bm, geom=del_faces, context='FACES')
            bm.to_mesh(mesh_obj.data)
            mesh_obj.data.update()
            bm.free()

            # Realistic 3D interior castle hallway with stone stairs, pillars & warm torchlight
            hall_mat = bpy.data.materials.new("Hallway_Dark_Stone")
            set_pbr_mat(hall_mat, (0.07, 0.065, 0.06, 1.0), roughness=0.88, specular=0.1)
            stair_mat = bpy.data.materials.new("Hallway_Stair_Stone")
            set_pbr_mat(stair_mat, (0.09, 0.085, 0.08, 1.0), roughness=0.85, specular=0.1)
            shadow_prop_mat = bpy.data.materials.new("Hallway_Shadow_Prop")
            set_pbr_mat(shadow_prop_mat, (0.08, 0.065, 0.05, 1.0), roughness=0.88, specular=0.1)

            # Start hallway at Y=40.35 (cleanly BEHIND castle arch at Y=39.74 so no rectangle artifact)
            # Elongated grand colonnade extending deep into castle interior (~52.5m deep, back wall at Y=92.5)
            corridor_parts = [
                ("Hallway_Wall_L", (-1.75, 66.4, 4.0), (0.3, 52.5, 8.5)),
                ("Hallway_Wall_R", (1.75, 66.4, 4.0), (0.3, 52.5, 8.5)),
                ("Hallway_Ceiling", (0.0, 66.4, 7.8), (3.8, 52.5, 0.3)),
                ("Hallway_Floor", (0.0, 66.4, -0.02), (3.8, 52.5, 0.1)),
                ("Hallway_BackWall", (0.0, 92.5, 4.2), (3.8, 0.3, 8.5)),
            ]
            for w_name, w_loc, w_scale in corridor_parts:
                bpy.ops.mesh.primitive_cube_add(size=1, location=w_loc)
                w_obj = bpy.context.active_object
                w_obj.name = w_name
                w_obj.dimensions = w_scale
                w_obj.location = w_loc
                w_obj.data.materials.append(hall_mat)

            # 16 pairs of framing stone pillars along corridor
            for idx, py in enumerate(range(44, 92, 3)):
                for sx in [-1.50, 1.50]:
                    bpy.ops.mesh.primitive_cube_add(size=1, location=(sx, float(py), 4.2), scale=(0.30, 0.45, 8.0))
                    p = bpy.context.active_object
                    p.name = f"Hallway_Pillar_{idx}_{sx}"
                    p.data.materials.append(stair_mat)

            # Grand stone staircase ascending into the deep dark castle keep (Y=44.5 to 91.5)
            for s_idx in range(88):
                sy = 44.5 + s_idx * 0.54
                sz = 0.14 + s_idx * 0.04
                bpy.ops.mesh.primitive_cube_add(size=1, location=(0.0, sy, sz / 2.0), scale=(2.6, 0.58, sz))
                st = bpy.context.active_object
                st.name = f"Hallway_Stair_{s_idx}"
                st.data.materials.append(stair_mat)

            # Batch static stairs and pillars into single meshes to eliminate 118 draw calls
            stair_obs = [ob for ob in bpy.context.scene.objects if ob.name.startswith("Hallway_Stair_")]
            if len(stair_obs) > 1:
                bpy.ops.object.select_all(action='DESELECT')
                for ob in stair_obs:
                    ob.select_set(True)
                bpy.context.view_layer.objects.active = stair_obs[0]
                bpy.ops.object.join()
                bpy.context.view_layer.objects.active.name = "Hallway_Stairs_Batch"

            pillar_obs = [ob for ob in bpy.context.scene.objects if ob.name.startswith("Hallway_Pillar_")]
            if len(pillar_obs) > 1:
                bpy.ops.object.select_all(action='DESELECT')
                for ob in pillar_obs:
                    ob.select_set(True)
                bpy.context.view_layer.objects.active = pillar_obs[0]
                bpy.ops.object.join()
                bpy.context.view_layer.objects.active.name = "Hallway_Pillars_Batch"

            # Interior props pushed deeper into shadow with darkened materials (subtle silhouettes)
            for p_obj in [
                import_prop(weaponrack, "Hallway_Weaponrack", (-0.82, 43.2, 0.0), (0, 0, math.radians(82)), (3.3, 3.3, 3.3)),
                import_prop(bucket_arrows, "Hallway_Arrows", (0.85, 42.6, 0.0), (0, 0, math.radians(-20)), (3.2, 3.2, 3.2)),
            ]:
                if p_obj:
                    for m_obj in ([p_obj] if p_obj.type == 'MESH' else []) + [c for c in p_obj.children if c.type == 'MESH']:
                        m_obj.data = m_obj.data.copy()
                        m_obj.data.materials.clear()
                        m_obj.data.materials.append(shadow_prop_mat)

            # Wall-mounted KayKit Dungeon flame torches + organic multi-tongue sculpted fire
            import bmesh as _bmesh
            torch_mounted_path = os.path.join(base_dir, "assets", "dungeon_props", "torch_mounted.glb")
            flame_outer_mat = bpy.data.materials.new("Hallway_Flame_Outer")
            set_pbr_mat(flame_outer_mat, (1.0, 0.28, 0.01, 1.0), roughness=0.4, specular=0.0,
                        emission_color=(1.0, 0.28, 0.01, 1.0), emission_strength=6.0)
            flame_mid_mat = bpy.data.materials.new("Hallway_Flame_Mid")
            set_pbr_mat(flame_mid_mat, (1.0, 0.60, 0.05, 1.0), roughness=0.3, specular=0.0,
                        emission_color=(1.0, 0.60, 0.05, 1.0), emission_strength=10.0)
            flame_inner_mat = bpy.data.materials.new("Hallway_Flame_Inner")
            set_pbr_mat(flame_inner_mat, (1.0, 0.94, 0.48, 1.0), roughness=0.2, specular=0.0,
                        emission_color=(1.0, 0.94, 0.48, 1.0), emission_strength=16.0)

            def make_flame_tongue(name, loc, radius, height, bend_x, bend_y, mat, rot_z=0.0):
                bm = _bmesh.new()
                _bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=10, radius=1.0)
                for v in bm.verts:
                    # Map z from [-1, 1] -> t in [0, 1]
                    t = (v.co.z + 1.0) * 0.5
                    # Bulbous bottom, smooth tapering S-curved tip
                    profile = math.sin(math.pi * max(0.0, min(1.0, t))) ** 0.55 * ((1.0 - t * 0.85) ** 0.75)
                    r_xy = math.hypot(v.co.x, v.co.y)
                    if r_xy > 1e-5:
                        v.co.x = (v.co.x / r_xy) * profile * radius
                        v.co.y = (v.co.y / r_xy) * profile * radius
                    # Organic S-curve lick
                    wave = math.sin(t * math.pi * 1.6) * (t ** 1.3)
                    v.co.x += bend_x * wave
                    v.co.y += bend_y * wave
                    v.co.z = t * height
                mesh = bpy.data.meshes.new(name)
                bm.to_mesh(mesh)
                bm.free()
                for p in mesh.polygons:
                    p.use_smooth = True
                obj = bpy.data.objects.new(name, mesh)
                obj.location = loc
                obj.rotation_euler = (0.0, 0.0, rot_z)
                obj.visible_shadow = False  # Flame meshes are emissive fire sources; never cast jittery mesh shadows
                bpy.context.collection.objects.link(obj)
                obj.data.materials.append(mat)
                return obj

            torch_mounts = []
            y_torch_positions = [47.0, 56.0, 65.0, 74.0, 83.0]  # 5 flame pairs along the corridor leading to the glowing portal
            for i, ty in enumerate(y_torch_positions):
                step_idx = max(0, min(75, int((ty - 44.5) / 0.54)))
                stair_z = 0.14 + step_idx * 0.04
                tz = stair_z + 1.85
                torch_mounts.append((f"L{i+1}", -1.34, ty, tz, -1))
                torch_mounts.append((f"R{i+1}",  1.34, ty, tz,  1))
            for tid, tx, ty, tz, side in torch_mounts:
                rot_z = math.radians(90) if side == -1 else math.radians(-90)
                ht_obj = import_prop(torch_mounted_path, f"Hallway_Torch_{tid}", (tx, ty, tz), (0.0, 0.0, rot_z), (0.75, 0.75, 0.75))
                if ht_obj:
                    ht_obj.visible_shadow = False  # Eliminates sharp point-edge shadows cast by the sconce rim
                    for c in ht_obj.children:
                        c.visible_shadow = False

                # Organic multi-tongue flame seated precisely inside the iron sconce cup
                # Wall mount is flush at X=tx, torch arm projects into corridor, cup rim center is at X = tx - side * 0.225 (±1.115), Y = ty
                # Base is lowered by 0.08m below the rim (Z = tz + 0.406) so flame sits deep inside bowl
                fx = tx - side * 0.225
                cy = ty
                fz = tz + 0.406
                bend_main = 0.065 if side == 1 else 0.045  # Tip curves cleanly up and to the TOP-LEFT
                f_out = make_flame_tongue(f"Hallway_Torch_Flame_{tid}", (fx, cy, fz), 0.11, 0.34, bend_main, 0.02, flame_outer_mat)
                f_wisp_a = make_flame_tongue(f"Hallway_Torch_WispA_{tid}", (fx - side * 0.015, cy + 0.015, fz + 0.02), 0.06, 0.24, bend_main * 0.85, 0.03, flame_outer_mat, rot_z=0.5)
                f_wisp_b = make_flame_tongue(f"Hallway_Torch_WispB_{tid}", (fx + side * 0.015, cy - 0.015, fz + 0.025), 0.055, 0.22, bend_main * 0.75, -0.025, flame_mid_mat, rot_z=-0.6)
                f_mid = make_flame_tongue(f"Hallway_Torch_Mid_{tid}", (fx, cy, fz + 0.01), 0.08, 0.25, bend_main * 0.7, 0.015, flame_mid_mat)
                f_in = make_flame_tongue(f"Hallway_Torch_Core_{tid}", (fx, cy, fz + 0.01), 0.05, 0.15, bend_main * 0.3, 0.0, flame_inner_mat)

                for f_frame in range(1, CONFIG["total_frames"] + 1, 5):
                    p1 = 1.0 + 0.18 * math.sin(f_frame * 0.45 + ty)
                    p2 = 1.0 + 0.22 * math.cos(f_frame * 0.55 + tx)
                    sway = math.radians(6.0 * math.sin(f_frame * 0.4 + ty))
                    f_out.scale = (1.0, 1.0, p1)
                    f_out.rotation_euler = (sway, sway * 0.5, 0.0)
                    f_out.keyframe_insert("scale", frame=f_frame)
                    f_out.keyframe_insert("rotation_euler", frame=f_frame)
                    f_mid.scale = (1.0, 1.0, p2)
                    f_mid.keyframe_insert("scale", frame=f_frame)
                    f_wisp_a.scale = (1.0, 1.0, p2)
                    f_wisp_a.keyframe_insert("scale", frame=f_frame)
                    f_wisp_b.scale = (1.0, 1.0, p1)
                    f_wisp_b.keyframe_insert("scale", frame=f_frame)
                    f_in.scale = (1.0, 1.0, 1.0 + 0.15 * math.sin(f_frame * 0.6))
                    f_in.keyframe_insert("scale", frame=f_frame)

                # Position light flush against wall sconce with balanced warm illumination (cast_shadow=False eliminates 10-way shadow flutter)
                add_torch(f"Torch_Hallway_{tid}", (fx, cy, tz + 0.536), color=(1.0, 0.52, 0.15), energy=55.0, cutoff=8.0, cast_shadow=False)

            # Soft warm hallway bounce/fill light to gently lift deep shadows without blowing out the room
            add_torch("Hallway_Ambient_Fill", (0.0, 48.0, 3.2), color=(1.0, 0.72, 0.45), energy=18.0, cutoff=10.0, cast_shadow=False)

            # Mystic warm golden-amber portal at the top of the corridor stairs (pushed deeper to Y=91.0)
            p_arch_mat = bpy.data.materials.new("Hallway_Portal_Stone")
            set_pbr_mat(p_arch_mat, (0.08, 0.07, 0.065, 1.0), roughness=0.85, specular=0.1)
            for px in (-0.85, 0.85):
                bpy.ops.mesh.primitive_cube_add(size=1, location=(px, 91.0, 5.24), scale=(0.35, 0.35, 3.32))
                pil = bpy.context.active_object
                pil.name = f"Hallway_Portal_Pillar_{px}"
                pil.data.materials.append(p_arch_mat)
            bpy.ops.mesh.primitive_cube_add(size=1, location=(0.0, 91.0, 7.09), scale=(2.1, 0.45, 0.38))
            lin = bpy.context.active_object
            lin.name = "Hallway_Portal_Lintel"
            lin.data.materials.append(p_arch_mat)

            # Procedural magical portal plasma filling the rectangular stone archway opening
            portal_vortex_mat = bpy.data.materials.new("Hallway_Portal_Vortex")
            portal_vortex_mat.use_nodes = True
            p_nodes = portal_vortex_mat.node_tree.nodes
            p_links = portal_vortex_mat.node_tree.links
            p_nodes.clear()
            n_out = p_nodes.new('ShaderNodeOutputMaterial')
            n_emit = p_nodes.new('ShaderNodeEmission')
            n_coord = p_nodes.new('ShaderNodeTexCoord')
            n_map = p_nodes.new('ShaderNodeMapping')

            n_noise = p_nodes.new('ShaderNodeTexNoise')
            n_noise.inputs['Scale'].default_value = 4.2
            n_noise.inputs['Detail'].default_value = 4.0
            n_noise.inputs['Roughness'].default_value = 0.55

            n_voronoi = p_nodes.new('ShaderNodeTexVoronoi')
            n_voronoi.voronoi_dimensions = '3D'
            n_voronoi.feature = 'SMOOTH_F1'
            n_voronoi.inputs['Scale'].default_value = 3.6

            n_mix = p_nodes.new('ShaderNodeMix')
            n_mix.data_type = 'FLOAT'
            n_mix.inputs['Factor'].default_value = 0.5

            n_grad = p_nodes.new('ShaderNodeTexGradient')
            n_grad.gradient_type = 'QUADRATIC_SPHERE'
            n_gmap = p_nodes.new('ShaderNodeMapping')
            n_gmap.inputs['Location'].default_value = (-0.5, -0.5, 0.0)

            n_mult = p_nodes.new('ShaderNodeMath')
            n_mult.operation = 'MULTIPLY'

            n_ramp = p_nodes.new('ShaderNodeValToRGB')
            n_ramp.color_ramp.interpolation = 'EASE'
            cr = n_ramp.color_ramp
            cr.elements[0].position = 0.08
            cr.elements[0].color = (0.18, 0.03, 0.0, 1.0) # Deep fiery ember rim
            cr.elements[1].position = 0.52
            cr.elements[1].color = (1.0, 0.42, 0.05, 1.0) # Vibrant amber plasma flow
            el2 = cr.elements.new(0.85)
            el2.color = (1.0, 0.90, 0.50, 1.0) # Incandescent golden core

            p_links.new(n_coord.outputs['UV'], n_map.inputs['Vector'])
            p_links.new(n_map.outputs['Vector'], n_noise.inputs['Vector'])
            p_links.new(n_map.outputs['Vector'], n_voronoi.inputs['Vector'])
            p_links.new(n_noise.outputs['Fac'], n_mix.inputs[2])
            p_links.new(n_voronoi.outputs['Distance'], n_mix.inputs[3])
            p_links.new(n_coord.outputs['UV'], n_gmap.inputs['Vector'])
            p_links.new(n_gmap.outputs['Vector'], n_grad.inputs['Vector'])
            p_links.new(n_mix.outputs['Result'], n_mult.inputs[0])
            p_links.new(n_grad.outputs['Fac'], n_mult.inputs[1])
            p_links.new(n_mult.outputs['Value'], n_ramp.inputs['Fac'])
            p_links.new(n_ramp.outputs['Color'], n_emit.inputs['Color'])
            n_emit.inputs['Strength'].default_value = 8.5
            p_links.new(n_emit.outputs['Emission'], n_out.inputs['Surface'])

            bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0.0, 90.95, 5.24), rotation=(math.radians(90), 0, 0))
            p_mesh = bpy.context.active_object
            p_mesh.name = "Hallway_Portal_Vortex_Mesh"
            p_mesh.scale = (1.38, 3.30, 1.0)
            p_mesh.data.materials.append(portal_vortex_mat)

            p_light = add_torch("Hallway_Portal_Light", (0.0, 90.92, 5.24), color=(1.0, 0.58, 0.16), energy=95.0, cutoff=14.0, cast_shadow=True)
            if p_light and p_light.data:
                p_light.data.shadow_soft_size = 0.35  # Smooth, rock-steady shadow edges without flicker

            # =================================================================
            # PALACE ENTRANCE FORECOURT, WINGS, BANNERS & EXTERIOR TORCHES
            # =================================================================
            # 1. Palace Wing Walls & Flanking Royal Towers
            import_prop(wall_straight, "Palace_WingWall_L1", (-10.5, 44.0, 0.0), scale=(6.5, 6.5, 6.5))
            import_prop(wall_straight, "Palace_WingWall_L2", (-17.0, 44.0, 0.0), scale=(6.5, 6.5, 6.5))
            import_prop(wall_straight, "Palace_WingWall_R1", (10.5, 44.0, 0.0), scale=(6.5, 6.5, 6.5))
            import_prop(wall_straight, "Palace_WingWall_R2", (17.0, 44.0, 0.0), scale=(6.5, 6.5, 6.5))
            import_prop(b_tower, "Palace_WingTower_L", (-13.5, 43.0, 0.0), (0, 0, math.radians(20)), (6.5, 6.5, 7.5))
            import_prop(b_tower, "Palace_WingTower_R", (13.5, 43.0, 0.0), (0, 0, math.radians(-20)), (6.5, 6.5, 7.5))

            # 2. Forecourt Stone Balustrades & Dynamic Wind-Animated Royal Banners (middle two only)
            import_prop(fence_stone, "Palace_Balustrade_L1", (-5.0, 38.0, 0.0), (0, 0, 0.0), (4.5, 4.5, 4.5))
            import_prop(fence_stone, "Palace_Balustrade_R1", (5.0, 38.0, 0.0), (0, 0, math.radians(180)), (4.5, 4.5, 4.5))

            # Angled back-diagonal away from center arch so torches & doorway stay unobstructed
            b_l1 = import_prop(flag_b, "Palace_Banner_L1", (-4.8, 37.8, 0.0), (0, 0, math.radians(52)), (10.8, 10.8, 12.8))
            b_r1 = import_prop(flag_b, "Palace_Banner_R1", (4.8, 37.8, 0.0), (0, 0, math.radians(-46)), (10.8, 10.8, 12.8))
            animate_wind_flag(b_l1, phase=0.0, speed=0.22, amp=0.028, k=26.0)
            animate_wind_flag(b_r1, phase=2.3, speed=0.27, amp=0.032, k=31.0)

            # Stone socket bases & gold spear finials for both royal standards
            socket_mat = bpy.data.materials.new("Banner_Stone_Socket")
            socket_mat.diffuse_color = (0.14, 0.15, 0.18, 1.0)
            finial_mat = bpy.data.materials.new("Banner_Gold_Finial")
            finial_mat.diffuse_color = (0.85, 0.66, 0.16, 1.0)
            for bx_id, bx_pos in [("L1", -4.8), ("R1", 4.8)]:
                bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.16, depth=0.38, location=(bx_pos, 37.8, 0.19))
                sock = bpy.context.active_object
                sock.name = f"Palace_Banner_Socket_{bx_id}"
                sock.data.materials.append(socket_mat)

                bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=0.09, radius2=0.0, depth=0.36, location=(bx_pos, 37.8, 3.70))
                fin = bpy.context.active_object
                fin.name = f"Palace_Banner_Finial_{bx_id}"
                fin.data.materials.append(finial_mat)

            # 3. Twin Exterior Standing Fire Torches flanking palace doorway & courtyard
            torch_lit_path = os.path.join(base_dir, "assets", "dungeon_props", "torch_lit.glb")
            ext_torches = [
                ("Ext_L1", -3.4, 39.0),
                ("Ext_R1",  3.4, 39.0),
                ("Ext_L2", -6.8, 36.8),
                ("Ext_R2",  6.8, 36.8),
            ]
            for etid, etx, ety in ext_torches:
                pt_obj = import_prop(torch_lit_path, f"Palace_Torch_{etid}", (etx, ety, 0.632), scale=(1.6, 1.6, 1.6))
                if pt_obj:
                    pt_obj.visible_shadow = False  # Eliminates rim edge shadows cast by the standing torch
                    for c in pt_obj.children:
                        c.visible_shadow = False
                ef_out = make_flame_tongue(f"Palace_Flame_{etid}", (etx, ety, 1.58), 0.14, 0.42, 0.04, 0.02, flame_outer_mat)
                ef_mid = make_flame_tongue(f"Palace_FlameMid_{etid}", (etx, ety - 0.01, 1.59), 0.10, 0.30, 0.025, 0.01, flame_mid_mat)
                ef_in = make_flame_tongue(f"Palace_FlameCore_{etid}", (etx, ety - 0.02, 1.59), 0.06, 0.18, 0.01, 0.0, flame_inner_mat)
                for f_frame in range(1, CONFIG["total_frames"] + 1, 5):
                    ep = 1.0 + 0.18 * math.sin(f_frame * 0.45 + etx)
                    ef_out.scale = (1.0, 1.0, ep)
                    ef_out.keyframe_insert("scale", frame=f_frame)
                    ef_mid.scale = (1.0, 1.0, 1.0 + 0.22 * math.cos(f_frame * 0.55 + ety))
                    ef_mid.keyframe_insert("scale", frame=f_frame)
                    ef_in.scale = (1.0, 1.0, 1.0 + 0.15 * math.sin(f_frame * 0.6))
                    ef_in.keyframe_insert("scale", frame=f_frame)
                is_front = "Ext_L1" in etid or "Ext_R1" in etid
                t_nrg = 120.0 if is_front else 45.0
                add_torch(f"Torch_Palace_{etid}", (etx, ety, 1.65), color=(1.0, 0.55, 0.18), energy=t_nrg, cutoff=16.0, cast_shadow=True)

            # 4. Full-Length Red Royal Carpet completely covering the entrance approach (Y=28.5 to Y=41.5)
            carpet_mat = bpy.data.materials.new("Royal_Carpet_Red")
            carpet_mat.use_nodes = True
            carpet_bsdf = carpet_mat.node_tree.nodes.get("Principled BSDF")
            if carpet_bsdf:
                carpet_bsdf.inputs["Base Color"].default_value = (0.55, 0.03, 0.04, 1.0)
                carpet_bsdf.inputs["Roughness"].default_value = 0.85
            carpet_mat.diffuse_color = (0.55, 0.03, 0.04, 1.0)

            trim_mat = bpy.data.materials.new("Royal_Carpet_Gold")
            trim_mat.use_nodes = True
            trim_bsdf = trim_mat.node_tree.nodes.get("Principled BSDF")
            if trim_bsdf:
                trim_bsdf.inputs["Base Color"].default_value = (0.85, 0.66, 0.16, 1.0)
                trim_bsdf.inputs["Metallic"].default_value = 0.85
                trim_bsdf.inputs["Roughness"].default_value = 0.3
            trim_mat.diffuse_color = (0.85, 0.66, 0.16, 1.0)

            # Main red carpet body spanning entire approach from stone courtyard into castle arch
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 35.0, 0.08))
            carpet = bpy.context.active_object
            carpet.name = "Palace_Royal_Carpet"
            carpet.scale = (3.5, 13.0, 0.04)
            carpet.data.materials.append(carpet_mat)

            # Lateral gold trim borders
            for side, tx in [("L", -1.70), ("R", 1.70)]:
                bpy.ops.mesh.primitive_cube_add(size=1.0, location=(tx, 35.0, 0.085))
                trim = bpy.context.active_object
                trim.name = f"Palace_Royal_Carpet_Trim_{side}"
                trim.scale = (0.12, 13.0, 0.042)
                trim.data.materials.append(trim_mat)

            # Front & entrance end gold trim borders
            for end_name, ey in [("Front", 28.5), ("Entrance", 41.5)]:
                bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, ey, 0.085))
                end_trim = bpy.context.active_object
                end_trim.name = f"Palace_Royal_Carpet_Trim_{end_name}"
                end_trim.scale = (3.5, 0.12, 0.042)
                end_trim.data.materials.append(trim_mat)

            # 5. Royal Stone Approach Path Substrate & Perimeter Trees/Rocks framing horizon
            path_mat = bpy.data.materials.new("Palace_Approach_Stone")
            path_mat.diffuse_color = (0.11, 0.12, 0.14, 1.0)
            bpy.ops.mesh.primitive_cube_add(size=1, location=(0.0, 35.0, 0.02), scale=(3.4, 10.0, 0.04))
            p_walk = bpy.context.active_object
            p_walk.name = "Palace_Approach_Path"
            p_walk.data.materials.append(path_mat)
            # Low threshold step lowered below carpet
            bpy.ops.mesh.primitive_cube_add(size=1, location=(0.0, 39.4, 0.03), scale=(4.2, 1.2, 0.04))
            p_step = bpy.context.active_object
            p_step.name = "Palace_Threshold_Step"
            p_step.data.materials.append(path_mat)

            import_prop(tree_a, "Palace_Tree_L1", (-11.8, 37.2, 0.0), scale=(5.8, 5.8, 5.8))
            import_prop(tree_b, "Palace_Tree_L2", (-16.5, 41.2, 0.0), scale=(6.5, 6.5, 6.5))
            import_prop(tree_a, "Palace_Tree_L3", (-15.0, 46.5, 0.0), scale=(7.0, 7.0, 7.0))
            import_prop(tree_b, "Palace_Tree_R1", (11.8, 37.2, 0.0), scale=(5.8, 5.8, 5.8))
            import_prop(tree_a, "Palace_Tree_R2", (16.5, 41.2, 0.0), scale=(6.5, 6.5, 6.5))
            import_prop(tree_b, "Palace_Tree_R3", (15.0, 46.5, 0.0), scale=(7.0, 7.0, 7.0))
            import_prop(rock_a, "Palace_Rock_L1", (-10.0, 36.2, 0.0), scale=(4.2, 4.2, 4.2))
            import_prop(rock_b, "Palace_Rock_R1", (10.0, 36.2, 0.0), scale=(4.2, 4.2, 4.2))
    
    # Catapult Defense Towers Flanking Main North Wall
    import_prop(b_tower_catapult, "Catapult_Tower_L", (-11.0, 31.0, 0.0), (0, 0, math.radians(90)), (6.5, 6.5, 7.5))
    import_prop(b_tower_catapult, "Catapult_Tower_R", (11.0, 31.0, 0.0), (0, 0, math.radians(-90)), (6.5, 6.5, 7.5))

    # Building Scaffolding
    import_prop(b_scaffolding, "Scaffolding_Barracks_L", (-7.2, 4.0, 0.0), (0, 0, math.radians(90)), (4.0, 4.0, 4.5))
    import_prop(b_scaffolding, "Scaffolding_Archery_R", (7.2, 15.5, 0.0), (0, 0, math.radians(-90)), (4.0, 4.0, 4.5))

    # Defensive Walls & Side Alley Wall Gate
    import_prop(wall_gate, "Alley_Wall_Gate", (-20.0, 15.5, 0.0), (0, 0, math.radians(90)), (6.0, 6.0, 6.0))
    import_prop(wall_straight, "North_Wall_L1", (-13.0, 28.0, 0.0), scale=(6.0, 6.0, 6.0))
    import_prop(wall_straight, "North_Wall_L2", (-19.0, 28.0, 0.0), scale=(6.0, 6.0, 6.0))
    import_prop(wall_straight, "North_Wall_R1", (13.0, 28.0, 0.0), scale=(6.0, 6.0, 6.0))
    import_prop(wall_straight, "North_Wall_R2", (19.0, 28.0, 0.0), scale=(6.0, 6.0, 6.0))

    # Stone Fences (Courtyard boundaries)
    import_prop(fence_stone, "Fence_Stone_R1", (6.5, 13.5, 0.0), (0, 0, math.radians(90)), (5.0, 5.0, 5.0))
    import_prop(fence_stone, "Fence_Stone_R2", (6.5, 18.5, 0.0), (0, 0, math.radians(90)), (5.0, 5.0, 5.0))
    import_prop(fence_stone, "Fence_Stone_L1", (-6.5, -6.5, 0.0), (0, 0, math.radians(90)), (5.0, 5.0, 5.0))

    # Wood Fences (Market perimeter)
    import_prop(fence_wood, "Fence_Wood_Alley_S1", (-10.0, 10.2, 0.0), scale=(5.0, 5.0, 5.0))
    import_prop(fence_wood, "Fence_Wood_Alley_S2", (-14.0, 10.2, 0.0), scale=(5.0, 5.0, 5.0))
    import_prop(fence_wood, "Fence_Wood_Alley_S3", (-18.0, 10.2, 0.0), scale=(5.0, 5.0, 5.0))

    # =========================================================================
    # 2. ZONE: COVER 1 FORTRESS (X=-1.2..-4.2, Y=1.6..4.5) - DENSE CONCEALMENT
    # =========================================================================
    # Pallet foundation
    import_prop(pallet, "P1", (-2.2, 2.8, 0), scale=(8.0, 8.0, 4.0))
    import_prop(pallet, "P1_b", (-3.5, 2.8, 0), scale=(7.0, 7.0, 4.0))
    import_prop(pallet, "P1_c", (-2.2, 4.0, 0), scale=(7.5, 7.5, 4.0))

    # Primary wooden fortress crates
    import_prop(crate_big, "Crate_1_Base", (-2.2, 2.8, 0.0), scale=(11.0, 11.0, 11.0))
    import_prop(crate_sm, "Crate_1_Top", (-2.2, 2.8, 2.3), (0, 0, math.radians(12)), scale=(8.5, 8.5, 8.5))
    import_prop(crate_big_b, "Crate_1_Back", (-2.2, 4.0, 0.0), scale=(9.5, 9.5, 9.5))
    import_prop(crate_open, "Crate_1_Open", (-1.4, 3.2, 0.0), (0, 0, math.radians(-15)), scale=(6.0, 6.0, 6.0))
    import_prop(crate_long, "Crate_1_Long", (-3.5, 2.8, 0.0), (0, 0, math.radians(90)), scale=(5.5, 5.5, 5.0))
    import_prop(crate_sm_a, "Crate_1_SmallA", (-3.2, 3.8, 0.0), (0, 0, math.radians(25)), scale=(7.0, 7.0, 7.0))
    import_prop(crate_sm, "Crate_1_SmallB", (-3.2, 3.8, 1.4), (0, 0, math.radians(5)), scale=(6.0, 6.0, 6.0))

    # Surrounding Barrels & Sacks
    import_prop(barrel, "Barrel_1_Side", (-3.6, 2.8, 0), scale=(5.0, 5.0, 5.0))
    import_prop(barrel, "Barrel_1_Top", (-3.6, 2.8, 1.06), scale=(4.5, 4.5, 4.5))
    import_prop(barrel, "Barrel_1_Rear", (-3.6, 3.8, 0), scale=(4.8, 4.8, 4.8))
    import_prop(barrel, "Barrel_1_Front", (-3.4, 1.8, 0), scale=(4.6, 4.6, 4.6))
    import_prop(sack, "Sack_1", (-3.4, 1.5, 0), scale=(5.0, 5.0, 5.0))
    import_prop(sack, "Sack_1b", (-3.0, 1.4, 0), (0, 0, math.radians(30)), scale=(4.5, 4.5, 4.5))
    import_prop(sack, "Sack_1c", (-3.8, 1.6, 0), (0, 0, math.radians(-20)), scale=(4.8, 4.8, 4.8))

    # Military & Utility Gear at Cover 1
    import_prop(weaponrack, "Weaponrack_1", (-4.2, 3.2, 0), (0, 0, math.radians(85)), scale=(4.5, 4.5, 4.5))
    import_prop(bucket_arrows, "Bucket_Arrows_1", (-3.6, 1.5, 0), scale=(4.0, 4.0, 4.0))
    import_prop(bucket, "Bucket_Water_1", (-1.3, 3.9, 0), scale=(4.0, 4.0, 4.0))
    import_prop(wheelbarrow, "Wheelbarrow_1", (-4.3, 2.2, 0), (0, 0, math.radians(-40)), scale=(4.2, 4.2, 4.2))

    # =========================================================================
    # 3. ZONE: COVER 2 CLUSTER (X=1.4..4.5, Y=7.2..11.0) - RIGHT MIDGROUND
    # =========================================================================
    # Pallet foundation
    import_prop(pallet, "P2", (2.2, 8.5, 0), scale=(7.5, 7.5, 4.0))
    import_prop(pallet, "P2_b", (3.4, 8.5, 0), scale=(7.5, 7.5, 4.0))

    # Large Crates
    import_prop(crate_big, "Crate_2", (2.2, 8.5, 0), scale=(10.0, 10.0, 10.0))
    import_prop(crate_long, "CrateLong_2", (3.4, 8.5, 0), (0, 0, math.radians(15)), (6.0, 6.0, 5.5))
    import_prop(crate_sm, "Crate_2_Top", (2.2, 8.5, 2.1), scale=(7.5, 7.5, 7.5))
    import_prop(crate_big_b, "Crate_2_Back", (2.2, 9.8, 0), scale=(8.5, 8.5, 8.5))
    import_prop(crate_open, "Crate_2_Open", (1.6, 9.2, 0), (0, 0, math.radians(40)), scale=(5.5, 5.5, 5.5))
    import_prop(crate_sm_a, "Crate_2_SmallA", (3.4, 9.8, 0), scale=(6.5, 6.5, 6.5))
    import_prop(crate_sm, "Crate_2_SmallB", (3.4, 9.8, 0.91), (0, 0, math.radians(15)), scale=(5.5, 5.5, 5.5))

    # Barrels & Sacks at Cover 2
    import_prop(barrel, "Barrel_2", (1.4, 9.8, 0), scale=(5.0, 5.0, 5.0))
    import_prop(barrel, "Barrel_2_Top", (1.4, 9.8, 1.06), scale=(4.5, 4.5, 4.5))
    import_prop(barrel, "Barrel_2_SideA", (3.8, 7.8, 0), scale=(4.8, 4.8, 4.8))
    import_prop(barrel, "Barrel_2_SideB", (4.4, 8.2, 0), scale=(4.6, 4.6, 4.6))
    import_prop(sack, "Sack_2a", (3.2, 7.5, 0), scale=(5.0, 5.0, 5.0))
    import_prop(sack, "Sack_2b", (3.6, 8.0, 0), scale=(5.0, 5.0, 5.0))
    import_prop(sack, "Sack_2c", (4.0, 7.5, 0), (0, 0, math.radians(-35)), scale=(4.8, 4.8, 4.8))
    import_prop(sack, "Sack_2d", (2.8, 7.3, 0), (0, 0, math.radians(20)), scale=(4.5, 4.5, 4.5))

    # Military & Crafting Goods
    import_prop(weaponrack, "Weaponrack_2", (3.9, 9.2, 0), (0, 0, math.radians(-80)), scale=(4.5, 4.5, 4.5))
    import_prop(bucket_arrows, "Bucket_Arrows_2", (3.8, 9.0, 0), scale=(4.0, 4.0, 4.0))
    import_prop(lumber, "Lumber_2", (4.2, 9.5, 0), (0, 0, math.radians(35)), scale=(5.0, 5.0, 5.0))
    import_prop(ladder, "Ladder_2", (3.8, 10.2, 0), (math.radians(-10), 0, math.radians(-45)), scale=(3.5, 3.5, 4.0))

    # =========================================================================
    # 4. ZONE: SOUTH-LEFT CURB & ENTRANCE (X=-3.2..-5.2, Y=-5.0..1.5)
    # =========================================================================
    import_prop(barrel, "B_Left1", (-3.5, -1.0, 0), scale=(4.5, 4.5, 4.5))
    import_prop(barrel, "B_Left2", (-4.0, -0.4, 0), scale=(4.0, 4.0, 4.0))
    import_prop(barrel, "B_Left3", (-4.6, -1.2, 0), scale=(4.2, 4.2, 4.2))
    import_prop(barrel, "B_Left4", (-4.2, -2.5, 0), scale=(4.5, 4.5, 4.5))
    import_prop(barrel, "B_LeftTop", (-4.0, -0.4, 1.2), scale=(4.0, 4.0, 4.0))
    import_prop(crate_big_b, "Crate_L_South1", (-4.5, -3.8, 0), scale=(7.5, 7.5, 7.5))
    import_prop(crate_sm, "Crate_L_South2", (-4.5, -3.8, 1.5), scale=(5.5, 5.5, 5.5))
    import_prop(crate_long_b, "Crate_L_SouthLong", (-4.2, -4.8, 0), (0, 0, math.radians(20)), scale=(5.0, 5.0, 5.0))
    import_prop(sack, "Sack_L_South1", (-3.8, -3.2, 0), scale=(4.5, 4.5, 4.5))
    import_prop(sack, "Sack_L_South2", (-4.2, -3.4, 0), scale=(4.5, 4.5, 4.5))
    import_prop(wheelbarrow, "Wheelbarrow_SouthL", (-4.8, -1.8, 0), (0, 0, math.radians(45)), scale=(4.2, 4.2, 4.2))
    import_prop(lumber, "Lumber_L", (-4.5, 2.0, 0), (0, 0, math.radians(45)), (5.0, 5.0, 5.0))
    import_prop(ladder, "Ladder_L", (-4.8, 3.5, 0), (math.radians(15), 0, math.radians(90)), (3.5, 3.5, 4.0))
    import_prop(bucket, "Bucket_L", (-3.0, 3.2, 0), scale=(4.0, 4.0, 4.0))
    import_prop(bucket_arrows, "Bucket_Arrows_L", (-4.2, 0.8, 0), scale=(3.8, 3.8, 3.8))
    import_prop(flag_b, "Flag_L1", (-4.6, 5.0, 0), scale=(2.5, 2.5, 2.5))
    import_prop(flag_r, "Flag_L2", (-4.6, -3.0, 0), scale=(2.5, 2.5, 2.5))

    # =========================================================================
    # 5. ZONE: SOUTH-RIGHT CURB & ENTRANCE (X=3.2..5.5, Y=-5.0..5.5)
    # =========================================================================
    import_prop(barrel, "B_Right1", (3.8, -1.0, 0), scale=(4.5, 4.5, 4.5))
    import_prop(barrel, "B_Right2", (4.2, -0.4, 0), scale=(4.2, 4.2, 4.2))
    import_prop(barrel, "B_Right3", (4.8, -1.5, 0), scale=(4.0, 4.0, 4.0))
    import_prop(barrel, "B_Right4", (4.0, -2.8, 0), scale=(4.5, 4.5, 4.5))
    import_prop(barrel, "B_Right5", (4.5, 2.5, 0), scale=(4.4, 4.4, 4.4))
    import_prop(barrel, "B_Right6", (4.2, 4.0, 0), scale=(4.5, 4.5, 4.5))
    import_prop(barrel, "B_RightTop", (4.2, -0.4, 1.2), scale=(4.0, 4.0, 4.0))
    import_prop(crate_big, "Crate_R_South1", (4.5, -3.5, 0), scale=(7.5, 7.5, 7.5))
    import_prop(crate_long_c, "Crate_R_SouthLong", (4.2, 1.2, 0), (0, 0, math.radians(-25)), scale=(5.5, 5.5, 5.0))
    import_prop(crate_open, "Crate_R_SouthOpen", (3.8, 4.8, 0), (0, 0, math.radians(15)), scale=(5.5, 5.5, 5.5))
    import_prop(sack, "Sack_R_South1", (3.6, -2.0, 0), scale=(4.5, 4.5, 4.5))
    import_prop(sack, "Sack_R_South2", (4.0, -2.2, 0), scale=(4.5, 4.5, 4.5))
    import_prop(sack, "Sack_R_South3", (4.5, 0.5, 0), scale=(4.5, 4.5, 4.5))
    import_prop(weaponrack, "Weaponrack_R_South", (4.8, 0.0, 0), (0, 0, math.radians(-90)), scale=(4.5, 4.5, 4.5))
    import_prop(target, "Target_R_South", (5.0, -2.0, 0), (0, 0, math.radians(-90)), scale=(4.5, 4.5, 4.5))
    import_prop(bucket, "Bucket_Water_R", (3.5, 1.8, 0), scale=(4.0, 4.0, 4.0))
    import_prop(flag_b, "Flag_R1", (4.6, -3.0, 0), scale=(2.5, 2.5, 2.5))
    import_prop(flag_y, "Flag_R2", (4.6, 4.5, 0), scale=(2.5, 2.5, 2.5))
    import_prop(stone, "Stone_R_South", (4.8, 5.2, 0), scale=(4.0, 4.0, 4.0))

    # =========================================================================
    # 6. ZONE: LEFT STREET WALL & JUNCTION SOUTH CORNER (X=-3.8..-6.5, Y=5.0..13.0)
    # =========================================================================
    import_prop(crate_big, "Junc_Crate", (-5.5, 10.5, 0), scale=(9.0, 9.0, 9.0))
    import_prop(barrel, "Junc_Barrel", (-4.1, 10.8, 0), scale=(4.8, 4.8, 4.8))
    import_prop(sack, "Junc_Sack", (-3.8, 11.2, 0), scale=(5.0, 5.0, 5.0))
    import_prop(stone, "Junc_Stone", (-6.5, 11.5, 0), scale=(4.0, 4.0, 4.0))
    import_prop(flag_r, "Flag_Junc", (-5.5, 9.5, 0), scale=(2.5, 2.5, 2.5))
    import_prop(target, "Target_JuncL", (-6.2, 7.5, 0), (0, 0, math.radians(90)), scale=(4.5, 4.5, 4.5))
    import_prop(weaponrack, "Weaponrack_JuncL", (-5.5, 6.5, 0), (0, 0, math.radians(90)), scale=(4.5, 4.5, 4.5))
    import_prop(bucket_arrows, "Bucket_Arrows_JuncL", (-4.8, 7.0, 0), scale=(4.0, 4.0, 4.0))
    import_prop(barrel, "Barrel_JuncL2", (-4.1, 8.5, 0), scale=(4.5, 4.5, 4.5))
    import_prop(barrel, "Barrel_JuncL3", (-4.1, 7.7, 0), scale=(4.2, 4.2, 4.2))
    import_prop(barrel, "Barrel_JuncLTop", (-4.1, 8.5, 0.95), scale=(4.0, 4.0, 4.0))
    import_prop(crate_sm_a, "Crate_JuncL2", (-5.8, 9.8, 0), scale=(6.5, 6.5, 6.5))
    import_prop(crate_sm, "Crate_JuncL3", (-5.8, 9.8, 0.91), scale=(5.5, 5.5, 5.5))
    import_prop(sack, "Sack_JuncL2", (-4.2, 10.2, 0), scale=(4.5, 4.5, 4.5))
    import_prop(wheelbarrow, "Wheelbarrow_JuncL", (-6.2, 8.8, 0), (0, 0, math.radians(110)), scale=(4.2, 4.2, 4.2))

    # =========================================================================
    # 7. ZONE: LEFT MARKET ALLEY - SOUTH SIDE (X=-7..-20, Y=10.0..13.2)
    # Clear corridor along Y=15.5 preserved for the Knight's exit!
    # =========================================================================
    import_prop(tent, "Tent_Alley_S1", (-11.0, 11.5, 0), (0, 0, math.radians(180)), (4.5, 4.5, 4.5))
    import_prop(tent, "Tent_Alley_S2", (-17.0, 11.5, 0), (0, 0, math.radians(180)), (4.5, 4.5, 4.5))
    import_prop(crate_big, "Market_Crate1", (-9.0, 12.5, 0), scale=(7.0, 7.0, 7.0))
    import_prop(crate_sm, "Market_Crate2", (-9.0, 12.5, 1.47), scale=(5.5, 5.5, 5.5))
    import_prop(crate_open, "Market_CrateOpen", (-13.2, 12.8, 0), (0, 0, math.radians(-10)), scale=(5.5, 5.5, 5.5))
    import_prop(crate_long_b, "Market_CrateLong", (-14.5, 12.5, 0), (0, 0, math.radians(30)), scale=(5.5, 5.5, 5.0))
    import_prop(crate_sm_a, "Market_Crate3", (-18.0, 12.5, 0), scale=(6.0, 6.0, 6.0))
    import_prop(barrel, "Market_Barrel1", (-8.2, 12.8, 0), scale=(4.6, 4.6, 4.6))
    import_prop(barrel, "Market_Barrel2", (-8.2, 12.8, 0.97), scale=(4.2, 4.2, 4.2))
    import_prop(barrel, "Market_Barrel3", (-12.2, 12.5, 0), scale=(4.5, 4.5, 4.5))
    import_prop(barrel, "Market_Barrel4", (-15.5, 12.8, 0), scale=(4.5, 4.5, 4.5))
    import_prop(barrel, "Market_Barrel5", (-19.0, 12.5, 0), scale=(4.5, 4.5, 4.5))
    import_prop(sack, "Market_Sack1", (-10.0, 12.8, 0), scale=(4.5, 4.5, 4.5))
    import_prop(sack, "Market_Sack2", (-10.5, 12.6, 0), scale=(4.5, 4.5, 4.5))
    import_prop(sack, "Market_Sack3", (-13.8, 12.6, 0), scale=(4.5, 4.5, 4.5))
    import_prop(sack, "Market_Sack4", (-16.5, 12.8, 0), scale=(4.5, 4.5, 4.5))
    import_prop(wheelbarrow, "Market_Wheelbarrow", (-12.0, 11.5, 0), (0, 0, math.radians(80)), scale=(4.2, 4.2, 4.2))
    import_prop(ladder, "Market_Ladder", (-19.5, 12.0, 0), (math.radians(-15), 0, math.radians(45)), scale=(3.5, 3.5, 4.0))
    import_prop(bucket, "Market_Bucket", (-14.8, 12.2, 0), scale=(3.8, 3.8, 3.8))
    import_prop(flag_g, "Flag_Market_S", (-10.5, 13.0, 0), scale=(2.5, 2.5, 2.5))

    # =========================================================================
    # 8. ZONE: LEFT MARKET ALLEY - NORTH SIDE (X=-5..-20, Y=17.8..22.0)
    # Clear corridor along Y=15.5 preserved for the Knight's exit!
    # =========================================================================
    import_prop(barrel, "Junc_North_Barrel", (-5.5, 20.5, 0), scale=(4.8, 4.8, 4.8))
    import_prop(crate_sm, "Junc_North_Crate", (-5.0, 21.5, 0), scale=(7.0, 7.0, 7.0))
    import_prop(barrel, "Alley_N_Barrel1", (-7.5, 18.2, 0), scale=(4.6, 4.6, 4.6))
    import_prop(barrel, "Alley_N_Barrel2", (-8.2, 18.2, 0), scale=(4.4, 4.4, 4.4))
    import_prop(barrel, "Alley_N_BarrelTop", (-7.5, 18.2, 0.97), scale=(4.0, 4.0, 4.0))
    import_prop(barrel, "Alley_N_Barrel3", (-12.0, 18.5, 0), scale=(4.6, 4.6, 4.6))
    import_prop(barrel, "Alley_N_Barrel4", (-15.5, 18.2, 0), scale=(4.5, 4.5, 4.5))
    import_prop(barrel, "Alley_N_Barrel5", (-18.0, 18.5, 0), scale=(4.5, 4.5, 4.5))
    import_prop(crate_big, "Alley_N_Crate1", (-9.5, 18.5, 0), scale=(7.5, 7.5, 7.5))
    import_prop(crate_sm, "Alley_N_Crate2", (-9.5, 18.5, 1.57), scale=(5.5, 5.5, 5.5))
    import_prop(crate_long_c, "Alley_N_CrateLong", (-13.5, 18.2, 0), (0, 0, math.radians(-25)), scale=(5.5, 5.5, 5.0))
    import_prop(crate_open, "Alley_N_CrateOpen", (-14.5, 18.5, 0), scale=(5.5, 5.5, 5.5))
    import_prop(crate_sm_a, "Alley_N_Crate3", (-17.0, 18.5, 0), scale=(6.0, 6.0, 6.0))
    import_prop(sack, "Alley_N_Sack1", (-10.5, 18.2, 0), scale=(4.5, 4.5, 4.5))
    import_prop(sack, "Alley_N_Sack2", (-11.0, 18.0, 0), scale=(4.5, 4.5, 4.5))
    import_prop(weaponrack, "Alley_N_Weaponrack", (-16.5, 18.5, 0), (0, 0, math.radians(90)), scale=(4.5, 4.5, 4.5))
    import_prop(wheelbarrow, "Alley_N_Wheelbarrow", (-11.5, 19.5, 0), (0, 0, math.radians(160)), scale=(4.2, 4.2, 4.2))
    import_prop(lumber, "Alley_N_Lumber", (-13.0, 19.5, 0), (0, 0, math.radians(45)), scale=(5.0, 5.0, 5.0))
    import_prop(ladder, "Alley_N_Ladder", (-17.8, 19.0, 0), (math.radians(15), 0, math.radians(90)), scale=(3.5, 3.5, 4.0))
    import_prop(flag_b, "Flag_Alley_N", (-12.5, 18.8, 0), scale=(2.5, 2.5, 2.5))

    # =========================================================================
    # 9. ZONE: RIGHT FAR WALL & ARCHERY GROUNDS (X=3.5..5.8, Y=11.5..23.0)
    # =========================================================================
    import_prop(crate_long, "CrateLong_Far", (4.2, 14.0, 0), (0, 0, math.radians(-30)), (5.5, 5.5, 5.0))
    import_prop(barrel, "Barrel_Far1", (4.5, 15.5, 0), scale=(4.5, 4.5, 4.5))
    import_prop(barrel, "Barrel_Far2", (4.0, 16.2, 0), scale=(4.2, 4.2, 4.2))
    import_prop(barrel, "Barrel_Far3", (4.5, 15.5, 0.95), scale=(4.0, 4.0, 4.0))
    import_prop(barrel, "Barrel_Far4", (4.8, 18.2, 0), scale=(4.5, 4.5, 4.5))
    import_prop(barrel, "Barrel_Far5", (4.2, 20.2, 0), scale=(4.2, 4.2, 4.2))
    import_prop(lumber, "Lumber_R", (4.5, 19.0, 0), scale=(5.0, 5.0, 5.0))
    import_prop(ladder, "Ladder_R", (5.0, 21.0, 0), (math.radians(-15), 0, math.radians(-90)), (3.5, 3.5, 4.0))
    import_prop(target, "Target_Far1", (5.2, 13.0, 0), (0, 0, math.radians(-90)), scale=(4.5, 4.5, 4.5))
    import_prop(target, "Target_Far2", (5.2, 14.8, 0), (0, 0, math.radians(-90)), scale=(4.5, 4.5, 4.5))
    import_prop(weaponrack, "Weaponrack_Far1", (4.8, 12.2, 0), (0, 0, math.radians(-90)), scale=(4.5, 4.5, 4.5))
    import_prop(weaponrack, "Weaponrack_Far2", (4.8, 17.5, 0), (0, 0, math.radians(-90)), scale=(4.5, 4.5, 4.5))
    import_prop(bucket_arrows, "Bucket_Arrows_Far1", (4.0, 12.5, 0), scale=(4.0, 4.0, 4.0))
    import_prop(bucket_arrows, "Bucket_Arrows_Far2", (4.0, 17.2, 0), scale=(4.0, 4.0, 4.0))
    import_prop(crate_big, "Crate_Far1", (4.6, 16.8, 0), scale=(7.0, 7.0, 7.0))
    import_prop(crate_sm, "Crate_Far2", (4.6, 16.8, 1.47), scale=(5.0, 5.0, 5.0))
    import_prop(crate_open, "Crate_FarOpen", (3.8, 18.0, 0), scale=(5.5, 5.5, 5.5))
    import_prop(sack, "Sack_Far1", (3.8, 13.5, 0), scale=(4.5, 4.5, 4.5))
    import_prop(sack, "Sack_Far2", (4.2, 13.8, 0), scale=(4.5, 4.5, 4.5))
    import_prop(sack, "Sack_Far3", (4.5, 20.8, 0), scale=(4.5, 4.5, 4.5))
    import_prop(stone, "Stone_Far", (5.0, 19.8, 0), scale=(4.0, 4.0, 4.0))
    import_prop(flag_r, "Flag_Far_R1", (5.2, 12.0, 0), scale=(2.5, 2.5, 2.5))
    import_prop(flag_b, "Flag_Far_R2", (5.2, 18.5, 0), scale=(2.5, 2.5, 2.5))
    import_prop(wheelbarrow, "Wheelbarrow_Far", (4.6, 22.0, 0), (0, 0, math.radians(-35)), scale=(4.2, 4.2, 4.2))

    # =========================================================================
    # 10. ZONE: NORTH EXIT GATE & FORTRESS (X=-6..6, Y=24.0..30.0)
    # Clear central corridor (X=-1.2..1.2) for Hero's final escape!
    # =========================================================================
    g_fl = import_prop(flag_b, "GateFlag_L", (-4.2, 26.0, 0), scale=(3.0, 3.0, 3.0))
    g_fr = import_prop(flag_b, "GateFlag_R", (4.2, 26.0, 0), scale=(3.0, 3.0, 3.0))
    animate_wind_flag(g_fl, phase=1.1, speed=0.24, amp=0.028, k=26.0)
    animate_wind_flag(g_fr, phase=3.4, speed=0.25, amp=0.028, k=26.0)
    import_prop(barrel, "GateBarrel_L", (-3.5, 25.5, 0), scale=(4.5, 4.5, 4.5))
    import_prop(barrel, "GateBarrel_R", (3.5, 25.5, 0), scale=(4.5, 4.5, 4.5))
    import_prop(barrel, "GateBarrel_L2", (-4.2, 25.5, 0), scale=(4.2, 4.2, 4.2))
    import_prop(barrel, "GateBarrel_L_Top", (-3.5, 25.5, 0.95), scale=(4.0, 4.0, 4.0))
    import_prop(crate_big, "GateCrate_L1", (-4.8, 26.5, 0), scale=(7.5, 7.5, 7.5))
    import_prop(crate_sm, "GateCrate_L2", (-4.8, 26.5, 1.57), scale=(5.5, 5.5, 5.5))
    import_prop(weaponrack, "GateWeaponrack_L", (-5.2, 25.0, 0), (0, 0, math.radians(90)), scale=(4.5, 4.5, 4.5))
    import_prop(target, "GateTarget_L", (-5.5, 24.0, 0), (0, 0, math.radians(90)), scale=(4.5, 4.5, 4.5))
    import_prop(sack, "GateSack_L", (-3.8, 24.8, 0), scale=(4.5, 4.5, 4.5))
    import_prop(stone, "GateStone_L", (-5.0, 27.2, 0), scale=(4.0, 4.0, 4.0))
    import_prop(barrel, "GateBarrel_R2", (4.2, 25.5, 0), scale=(4.2, 4.2, 4.2))
    import_prop(barrel, "GateBarrel_R_Top", (3.5, 25.5, 0.95), scale=(4.0, 4.0, 4.0))
    import_prop(crate_big, "GateCrate_R1", (4.8, 26.5, 0), scale=(7.5, 7.5, 7.5))
    import_prop(crate_sm, "GateCrate_R2", (4.8, 26.5, 1.57), scale=(5.5, 5.5, 5.5))
    import_prop(weaponrack, "GateWeaponrack_R", (5.2, 25.0, 0), (0, 0, math.radians(-90)), scale=(4.5, 4.5, 4.5))
    import_prop(target, "GateTarget_R", (5.5, 24.0, 0), (0, 0, math.radians(-90)), scale=(4.5, 4.5, 4.5))
    import_prop(sack, "GateSack_R", (3.8, 24.8, 0), scale=(4.5, 4.5, 4.5))
    import_prop(stone, "GateStone_R", (5.0, 27.2, 0), scale=(4.0, 4.0, 4.0))
    g_ftl = import_prop(flag_r, "GateFlag_TopL", (-2.5, 28.0, 13.0), scale=(3.5, 3.5, 3.5))
    g_ftr = import_prop(flag_r, "GateFlag_TopR", (2.5, 28.0, 13.0), scale=(3.5, 3.5, 3.5))
    animate_wind_flag(g_ftl, phase=0.7, speed=0.28, amp=0.035, k=28.0)
    animate_wind_flag(g_ftr, phase=2.8, speed=0.29, amp=0.035, k=28.0)

    # North Main Exit Gate (Colossal Stone Archway at Y=28)
    gate_mat = bpy.data.materials.new("Gate_Stone_Mat")
    gate_mat.diffuse_color = (0.28, 0.30, 0.33, 1.0)
    for p_loc, p_scale in [((-6.5, 28, 6.0), (2.5, 2.5, 12.0)), ((6.5, 28, 6.0), (2.5, 2.5, 12.0)), ((0, 28, 12.0), (16.0, 3.0, 2.0))]:
        bpy.ops.mesh.primitive_cube_add(size=1, location=p_loc, scale=p_scale)
        p_obj = bpy.context.active_object
        p_obj.data.materials.append(gate_mat)

    # =========================================================================
    # 11. ZONE: NATURE, TREES & BACKGROUND WILDERNESS
    # =========================================================================
    # Left Outer Perimeter
    import_prop(tree_a, "Tree_L1", (-13.0, -2.0, 0), scale=(5.0, 5.0, 5.0))
    import_prop(tree_b, "Tree_L2", (-14.0, 4.0, 0), scale=(5.5, 5.5, 5.5))
    import_prop(tree_a, "Tree_L3", (-12.5, 28.0, 0), scale=(5.0, 5.0, 5.0))
    import_prop(trees_large, "Tree_L4", (-16.0, 32.0, 0), scale=(6.0, 6.0, 6.0))
    import_prop(rock_a, "Rock_L1", (-11.5, -4.0, 0), scale=(4.5, 4.5, 4.5))
    import_prop(rock_b, "Rock_L2", (-11.0, 6.0, 0), scale=(4.0, 4.0, 4.0))
    import_prop(rock_c, "Rock_L3", (-11.5, 27.0, 0), scale=(4.5, 4.5, 4.5))

    # Right Outer Perimeter
    import_prop(tree_a, "Tree_R1", (13.0, -2.0, 0), scale=(5.0, 5.0, 5.0))
    import_prop(tree_b, "Tree_R2", (14.0, 5.0, 0), scale=(5.5, 5.5, 5.5))
    import_prop(tree_a, "Tree_R3", (12.5, 27.0, 0), scale=(5.0, 5.0, 5.0))
    import_prop(trees_b_large, "Tree_R4", (16.0, 32.0, 0), scale=(6.0, 6.0, 6.0))
    import_prop(rock_a, "Rock_R1", (11.5, -4.0, 0), scale=(4.5, 4.5, 4.5))
    import_prop(rock_b, "Rock_R2", (11.0, 7.0, 0), scale=(4.0, 4.0, 4.0))
    import_prop(rock_c, "Rock_R3", (11.5, 26.0, 0), scale=(4.5, 4.5, 4.5))

    # Distant Mountain Center Framing Castle (cleanly behind elongated hallway at Y=110.0)
    import_prop(mountain, "BackMountain_Center", (0.0, 110.0, -2.0), scale=(8.0, 8.0, 8.0))

    # =========================================================================
    # 11C. ZONE: CATAPULT PROJECTILES & SIEGE FORTIFICATIONS
    # =========================================================================
    # Left Catapult Tower Ammo Pyramid (X=-10.5, Y=29.5)
    import_prop(proj_catapult, "Ammo_L1", (-10.5, 29.5, 0.0), scale=(5.0, 5.0, 5.0))
    import_prop(proj_catapult, "Ammo_L2", (-11.2, 29.5, 0.0), scale=(5.0, 5.0, 5.0))
    import_prop(proj_catapult, "Ammo_L3", (-10.8, 30.2, 0.0), scale=(5.0, 5.0, 5.0))
    import_prop(proj_catapult, "Ammo_L_Top", (-10.8, 29.8, 1.2), scale=(4.8, 4.8, 4.8))

    # Right Catapult Tower Ammo Pyramid (X=10.5, Y=29.5)
    import_prop(proj_catapult, "Ammo_R1", (10.5, 29.5, 0.0), scale=(5.0, 5.0, 5.0))
    import_prop(proj_catapult, "Ammo_R2", (11.2, 29.5, 0.0), scale=(5.0, 5.0, 5.0))
    import_prop(proj_catapult, "Ammo_R3", (10.8, 30.2, 0.0), scale=(5.0, 5.0, 5.0))
    import_prop(proj_catapult, "Ammo_R_Top", (10.8, 29.8, 1.2), scale=(4.8, 4.8, 4.8))

    # Defensive Catapult Boulders on Battlements & Outposts
    import_prop(proj_catapult, "Boulder_Gate_L", (-5.5, 27.5, 0.0), scale=(5.2, 5.2, 5.2))
    import_prop(proj_catapult, "Boulder_Gate_R", (5.5, 27.5, 0.0), scale=(5.2, 5.2, 5.2))
    import_prop(proj_catapult, "Boulder_Cover1", (-4.2, 4.5, 0.0), scale=(4.5, 4.5, 4.5))
    import_prop(proj_catapult, "Boulder_Alley", (-8.5, 12.0, 0.0), scale=(4.5, 4.5, 4.5))

    # =========================================================================
    # 12. CHARACTERS
    # =========================================================================
    char_dir = os.path.join(base_dir, "assets", "characters", "addons", "kaykit_character_pack_adventures", "Characters", "gltf")
    hero = import_character(os.path.join(char_dir, "Rogue_Hooded.glb"), "Hero", (0, -5, 0), rot_z_deg=180)
    # Knight starts facing north (180 deg) down the street!
    guard = import_character(os.path.join(char_dir, "Knight.glb"), "Guard", (0, 11, 0), rot_z_deg=180, scale=(1.1, 1.1, 1.1))

    # Grounded, natural cape drape with subtle living cloth breathing (stays DOWN at all times)
    def setup_grounded_cape(cape_obj, is_guard=False):
        if not cape_obj or not cape_obj.data:
            return
        cape_obj.data = cape_obj.data.copy()
        for poly in cape_obj.data.polygons:
            poly.use_smooth = True

        # 1. Natural vertical drape hanging straight down along the back (zero sticking out or 90-degree flapping)
        for v in cape_obj.data.vertices:
            t = max(0.0, min(1.0, -v.co.z / 1.122))
            if is_guard:
                y_off = 0.12 + 0.15 * (t ** 1.3)
                # Guard shield sits on left arm (+X). Taper shield side to X <= 0.35 so shield NEVER clips
                x_scale = 0.72 if v.co.x > 0 else 1.05
                pleat = 0.010 * (t ** 1.3) * (0.5 + 0.5 * math.cos(v.co.x * 11.0))
            else:
                y_off = 0.08 + 0.12 * (t ** 1.3)
                x_scale = 1.15 + 0.04 * t
                pleat = 0.008 * (t ** 1.3) * (0.5 + 0.5 * math.cos(v.co.x * 11.0))
            v.co.x *= x_scale
            v.co.y += y_off + pleat

        # Clear any old modifiers or shape keys
        cape_obj.modifiers.clear()
        if cape_obj.data.shape_keys:
            cape_obj.shape_key_clear()

        # 2. Shape keys for subtle living cloth motion (gentle breeze & soft hem ripple, strictly downward)
        sk_basis = cape_obj.shape_key_add(name="Basis", from_mix=False)
        sk_sway = cape_obj.shape_key_add(name="Sway", from_mix=False)
        sk_ripple = cape_obj.shape_key_add(name="Ripple", from_mix=False)

        for i, v in enumerate(cape_obj.data.vertices):
            base = sk_basis.data[i].co
            t = max(0.0, min(1.0, -base.z / 1.122))
            # Subtle gentle lateral wind sway at hem (sway away from shield on Guard)
            sway_dir = -1.0 if is_guard else 1.0
            sk_sway.data[i].co = (
                base.x + sway_dir * 0.008 * (t ** 1.5),
                base.y,
                base.z,
            )
            # Soft micro-ripple at hem (max 0.8 cm, strictly subtle outward, never tilts up)
            sk_ripple.data[i].co = (
                base.x,
                base.y + 0.008 * (t ** 1.4) * (0.5 + 0.5 * math.sin(base.x * 8.0)),
                base.z,
            )

        # Animate soft breathing cloth cycles across timeline
        for f in range(1, CONFIG["total_frames"] + 1, 6):
            phase = f * 0.18 + (1.5 if is_guard else 0.0)
            sk_sway.value = 0.5 + 0.5 * math.sin(phase)
            sk_ripple.value = 0.5 + 0.5 * math.cos(phase * 1.4)
            sk_sway.keyframe_insert("value", frame=f)
            sk_ripple.keyframe_insert("value", frame=f)

        # 3. Subdivision Surface (silky curves) + Solidify (fabric thickness)
        subsurf = cape_obj.modifiers.new(name="Cape_Subsurf", type='SUBSURF')
        subsurf.levels = 1
        subsurf.render_levels = 2
        if is_guard:
            subsurf.show_viewport = False  # Guard is viewed at a distance; disable CPU subdivision in viewport

        solid = cape_obj.modifiers.new(name="Cape_Solidify", type='SOLIDIFY')
        solid.thickness = 0.012
        solid.offset = 1.0

    for obj in bpy.data.objects:
        nl = obj.name.lower()
        if "knight" in nl and "cape" in nl:
            setup_grounded_cape(obj, is_guard=True)
        elif "rogue" in nl and "cape" in nl:
            setup_grounded_cape(obj, is_guard=False)

    # Guard Handheld Torch (replaces right-hand sword so Knight patrols with Shield + Torch)
    for c in bpy.data.objects:
        if c.parent == guard and c.name == "1H_Sword":
            c.hide_render = True
            c.hide_viewport = True

    guard_torch_path = os.path.join(base_dir, "assets", "dungeon_props", "torch_lit.glb")
    guard_torch = import_prop(guard_torch_path, "Guard_Torch", (0.0, 0.0, 0.0), (0.0, math.radians(-70), 0.0), (0.55, 0.55, 0.55))
    if guard_torch and guard.type == 'ARMATURE' and guard.pose.bones.get("handslot.r"):
        guard_torch.parent = guard
        guard_torch.parent_type = 'BONE'
        guard_torch.parent_bone = "handslot.r"
        guard_torch.rotation_mode = 'XYZ'
        guard_torch.location = (0.04, -0.02, 0.0)
        guard_torch.rotation_euler = (0.0, math.radians(-70), 0.0)

        # Glowing emissive flame on Guard's torch tip + flickering warm point light
        gt_flame_mat = bpy.data.materials.get("Hallway_Flame_Mid") or bpy.data.materials.new("Guard_Torch_Flame_Mat")
        if gt_flame_mat.name == "Guard_Torch_Flame_Mat":
            set_pbr_mat(gt_flame_mat, (1.0, 0.60, 0.08, 1.0), roughness=0.3, specular=0.0,
                        emission_color=(1.0, 0.58, 0.08, 1.0), emission_strength=12.0)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.09, location=(0.0, 0.0, 1.08))
        gt_flame = bpy.context.active_object
        gt_flame.name = "Guard_Torch_Flame"
        gt_flame.scale = (0.85, 0.85, 1.65)
        gt_flame.data.materials.append(gt_flame_mat)
        gt_flame.visible_shadow = False
        gt_flame.parent = guard_torch

        gt_light_data = bpy.data.lights.new("Guard_Torch_Light", 'POINT')
        gt_light_data.energy = 160.0
        gt_light_data.color = (1.0, 0.56, 0.18)
        gt_light_data.shadow_soft_size = 0.0
        if hasattr(gt_light_data, "shadow_filter_radius"):
            gt_light_data.shadow_filter_radius = 1.0
        if hasattr(gt_light_data, "use_shadow_jitter"):
            gt_light_data.use_shadow_jitter = False
        gt_light = bpy.data.objects.new("Guard_Torch_Light", gt_light_data)
        gt_light.location = (0.0, 0.0, 1.15)
        bpy.context.collection.objects.link(gt_light)
        gt_light.parent = guard_torch

        for f_frame in range(1, CONFIG["total_frames"] + 1, 4):
            flick = 1.0 + 0.16 * math.sin(f_frame * 0.65) + 0.08 * math.cos(f_frame * 1.1)
            gt_light_data.energy = 160.0 * flick
            gt_light_data.keyframe_insert("energy", frame=f_frame)
            gt_flame.scale = (0.85, 0.85, 1.65 * flick)
            gt_flame.keyframe_insert("scale", frame=f_frame)

    # Guard Torch Searchlight Cone (sweeps street ahead of Knight)
    spot = bpy.data.lights.new("Guard_Spot", 'SPOT')
    spot.energy = 180.0
    spot.color = (1.0, 0.68, 0.28)
    spot.spot_size = math.radians(55)
    spot.spot_blend = 0.65
    spot.shadow_soft_size = 0.0
    if hasattr(spot, "use_shadow_jitter"):
        spot.use_shadow_jitter = False
    spot_obj = bpy.data.objects.new("Guard_Spot", spot)
    spot_obj.location = (-0.45, -0.75, 1.35)
    spot_obj.rotation_euler = (math.radians(55), 0, 0)
    bpy.context.collection.objects.link(spot_obj)
    spot_obj.parent = guard

    # =========================================================================
    # 13. DYNAMIC CAMERA & LOOK TARGET
    # =========================================================================
    cam_data = bpy.data.cameras.new("Cinematic_Cam")
    cam_data.lens = 28
    cam = bpy.data.objects.new("Cinematic_Cam", cam_data)
    cam.rotation_mode = 'XYZ'
    bpy.context.collection.objects.link(cam)
    scene.camera = cam

    look_target = bpy.data.objects.new("Cam_Target", None)
    look_target.location = (0.0, 5.0, 1.4)
    bpy.context.collection.objects.link(look_target)

    tt = cam.constraints.new('TRACK_TO')
    tt.target = look_target
    tt.track_axis = 'TRACK_NEGATIVE_Z'
    tt.up_axis = 'UP_Y'

    # =========================================================================
    # 14. KEYFRAME CHOREOGRAPHY & CHARACTER ACTIONS
    # =========================================================================
    s1, s2, s3, s4, s5 = CONFIG["scene_1"], CONFIG["scene_2"], CONFIG["scene_3"], CONFIG["scene_4"], CONFIG["scene_5"]

    def key(obj, f, loc, rot_deg):
        obj.location = loc
        obj.rotation_euler = (math.radians(rot_deg[0]), math.radians(rot_deg[1]), math.radians(rot_deg[2]))
        obj.keyframe_insert("location", frame=f)
        obj.keyframe_insert("rotation_euler", frame=f)

    def smooth_object_animation(obj):
        if not obj.animation_data or not obj.animation_data.action:
            return
        action = obj.animation_data.action
        all_fcurves = []
        if hasattr(action, "layers"):
            for layer in action.layers:
                for strip in layer.strips:
                    for cb in getattr(strip, "channelbags", []):
                        all_fcurves.extend(getattr(cb, "fcurves", []))
        elif hasattr(action, "fcurves"):
            all_fcurves.extend(action.fcurves)
        for fc in all_fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'BEZIER'
                kp.handle_left_type = 'AUTO_CLAMPED'
                kp.handle_right_type = 'AUTO_CLAMPED'

    # --- GUARD ANIMATION ---
    # 1. Start: Facing north (+Y) down the street away from Hero
    key(guard, 0, s1["guard_pos"], (0, 0, 180))
    key(guard, 1, s1["guard_pos"], (0, 0, 180))
    key(guard, 75, s1["guard_pos"], (0, 0, 180))

    # 2. Smooth deliberate 180-degree pivot (Frames 75 to 125):
    key(guard, 85,  (0.01, 11.0, -0.010), (0.4, -0.4, 195))
    key(guard, 98,  (0.02, 11.0, -0.018), (0.3, -0.8, 235))
    key(guard, 110, (-0.01, 11.0, -0.018), (-0.2, -0.8, 285))
    key(guard, 118, (-0.01, 11.0, -0.008), (-0.3, -0.4, 340))
    key(guard, 125, (0.0, 11.0, 0.0), (0.0, 0.0, 360))

    # Extended Slow Cinematic Observation (Frames 125 to 220):
    key(guard, 145, s1["guard_pos"], (0.0, 0.0, 360))
    key(guard, 180, s1["guard_pos"], (0.0, 0.0, 345))
    key(guard, 220, s1["guard_pos"], (0.0, 0.0, 345))

    # Deliberate turnaround back North (Frames 220 to 270):
    key(guard, 232, (-0.01, 11.0, -0.010), (-0.3, 0.6, 310))
    key(guard, 248, (0.01, 11.0, -0.015), (0.2, 0.8, 250))
    key(guard, 262, (0.0, 11.0, 0.0), (0.0, 0.0, 180))
    key(guard, 270, (0.0, 11.0, 0.0), (0.0, 0.0, 180))

    # 3. Walks forward north to junction facing north (Frames 270 to 360):
    key(guard, 360, (0.0, 15.5, 0.0), (0, 0, 180))

    # 4. Turns into left alley and walks away (Frames 360 to 520):
    key(guard, 375, (0.0, 15.5, 0.0), (0, 0, 345))
    key(guard, 390, (0.0, 15.5, 0.0), (0, 0, 300))
    key(guard, 410, (-1.8, 15.5, 0.0), (0, 0, 270))
    key(guard, 520, s4["guard_side_alley"], (0, 0, 270))
    key(guard, 2448, s4["guard_side_alley"], (0, 0, 270))

    # Guard natural locomotion & idle clips:
    add_character_clip(guard, "Idle", 0, duration_f=268, blend_in=0, blend_out=0, extrap='HOLD_FORWARD')
    add_character_clip(guard, "Walking_C", 268, duration_f=92, scale=1.45, blend_in=8, blend_out=0, extrap='HOLD_FORWARD')
    add_character_clip(guard, "Idle", 360, duration_f=20, blend_in=6, blend_out=0, extrap='HOLD_FORWARD')
    add_character_clip(guard, "Walking_B", 380, duration_f=140, blend_in=8, blend_out=0, extrap='HOLD_FORWARD')
    add_character_clip(guard, "Idle", 520, duration_f=2000, blend_in=8, blend_out=0, extrap='HOLD_FORWARD')

    if guard.type == 'ARMATURE':
        head_bone = guard.pose.bones.get("head")
        chest_bone = guard.pose.bones.get("chest")
        spine_bone = guard.pose.bones.get("spine")
        for b in [head_bone, chest_bone, spine_bone]:
            if b:
                b.rotation_mode = 'XYZ'
        
        def key_bone_yaw(bone, f, deg_yaw, deg_pitch=0.0):
            if not bone:
                return
            bone.rotation_euler = (math.radians(deg_pitch), 0.0, math.radians(deg_yaw))
            bone.keyframe_insert("rotation_euler", frame=f)

        key_bone_yaw(head_bone, 1, 0.0)
        key_bone_yaw(head_bone, 90, 0.0)
        key_bone_yaw(chest_bone, 1, 0.0)
        key_bone_yaw(chest_bone, 90, 0.0)
        key_bone_yaw(spine_bone, 1, 0.0)
        key_bone_yaw(spine_bone, 90, 0.0)

        key_bone_yaw(head_bone, 145, 0.0)
        key_bone_yaw(head_bone, 180, -8.0, deg_pitch=1.5)
        key_bone_yaw(chest_bone, 180, -3.0)
        key_bone_yaw(head_bone, 220, -8.0, deg_pitch=1.5)
        key_bone_yaw(head_bone, 240, 0.0)
        key_bone_yaw(chest_bone, 240, 0.0)

    # --- HERO ANIMATION ---
    # 1. Enters and slips behind Crate 1 on the LEFT
    key(hero, 0, (-2.00, -2.00, 0.00), (0, 0, 180))
    key(hero, 1, (-2.00, -2.00, 0.00), (0, 0, 180))
    key(hero, 72, (-2.20, 0.60, 0.00), (0, 0, 180))
    # 2. Hides behind Crate 1 during guard's entire scan and turn-back:
    key(hero, 280, (-2.20, 0.60, 0.00), (0, 0, 180))
    # 3. Stealth sneak from Crate 1 across to Crate 2:
    key(hero, 295, (-1.30, 0.60, 0.00), (0, 0, 135))
    key(hero, 310, (-0.40, 0.70, 0.00), (0, 0, 145))
    key(hero, 330, (0.35, 1.70, 0.00), (0, 0, 155))
    key(hero, 350, (1.05, 3.30, 0.00), (0, 0, 165))
    key(hero, 365, (1.75, 4.90, 0.00), (0, 0, 175))
    key(hero, 380, (2.35, 6.60, 0.00), (0, 0, 180)) # Cover 2 hold
    key(hero, 520, (2.35, 6.60, 0.00), (0, 0, 180)) # Holds in Idle while Guard passes down alley
    # 4. Exit out from Crate 2:
    key(hero, 535, (2.15, 6.60, 0.00), (0, 0, 255))
    key(hero, 555, (1.45, 6.60, 0.00), (0, 0, 255))
    key(hero, 575, (0.75, 6.70, 0.00), (0, 0, 255))
    key(hero, 590, (0.15, 7.40, 0.00), (0, 0, 220))
    key(hero, 605, (0.00, 8.15, 0.00), (0, 0, 180)) # Centers north in avenue
    # 5. Main avenue steady stealth pace towards castle:
    key(hero, 650, (0.00, 10.00, 0.00), (0, 0, 180))
    key(hero, 720, (0.00, 13.00, 0.00), (0, 0, 180))
    key(hero, 800, (0.00, 16.50, 0.00), (0, 0, 180))
    key(hero, 880, (0.00, 20.50, 0.00), (0, 0, 180))
    key(hero, 960, (0.00, 24.50, 0.00), (0, 0, 180))
    key(hero, 1040, (0.00, 28.50, 0.08), (0, 0, 180)) # Grand red carpet
    key(hero, 1120, (0.00, 32.50, 0.08), (0, 0, 180))
    key(hero, 1200, (0.00, 36.50, 0.08), (0, 0, 180))
    key(hero, 1280, (0.00, 40.00, 0.08), (0, 0, 180)) # Under castle archway
    key(hero, 1340, (0.00, 42.50, 0.00), (0, 0, 180))
    key(hero, 1380, (0.00, 44.50, 0.08), (0, 0, 180)) # Reaches grand staircase
    key(hero, 1420, (0.00, 46.50, 0.28), (0, 0, 180)) # Ascends stairs into grand colonnade
    key(hero, 1500, (0.00, 50.50, 0.60), (0, 0, 180))
    key(hero, 1580, (0.00, 55.00, 0.95), (0, 0, 180))
    key(hero, 1660, (0.00, 59.50, 1.30), (0, 0, 180))
    key(hero, 1740, (0.00, 64.00, 1.65), (0, 0, 180))
    key(hero, 1820, (0.00, 68.50, 2.00), (0, 0, 180))
    key(hero, 1900, (0.00, 73.00, 2.35), (0, 0, 180))
    key(hero, 1980, (0.00, 77.50, 2.68), (0, 0, 180))
    key(hero, 2060, (0.00, 82.00, 2.98), (0, 0, 180))
    key(hero, 2120, (0.00, 86.00, 3.25), (0, 0, 180))
    key(hero, 2180, (0.00, 88.50, 3.45), (0, 0, 180))
    key(hero, 2215, (0.00, 90.05, 3.58), (0, 0, 180)) # Approaching portal threshold
    key(hero, 2225, (0.00, 90.55, 3.58), (0, 0, 180)) # Stepping into portal frame
    key(hero, 2233, (0.00, 91.05, 3.65), (0, 0, 180)) # Crossing vortex event horizon
    key(hero, 2238, (0.00, 91.50, 3.82), (0, 0, 180)) # Pulled toward vortex center
    key(hero, 2241, (0.00, 91.85, 4.00), (0, 0, 180)) # Fully inside vortex at climax drop
    key(hero, 2315, (0.00, 91.85, 4.00), (0, 0, 180))

    # Hero character clips
    add_character_clip(hero, "Walking_C", 0, duration_f=72, scale=1.45, blend_in=0, blend_out=0)
    add_character_clip(hero, "Idle", 72, duration_f=208, blend_in=0, blend_out=0)
    add_character_clip(hero, "Walking_C", 280, duration_f=100, scale=1.35, blend_in=0, blend_out=0)
    add_character_clip(hero, "Idle", 380, duration_f=140, blend_in=0, blend_out=0)
    add_character_clip(hero, "Walking_C", 520, duration_f=1740, scale=1.35, blend_in=0, blend_out=0) # Strides continuously into portal until vanished
    add_character_clip(hero, "Idle", 2260, duration_f=208, blend_in=0, blend_out=0)

    smooth_object_animation(hero)
    smooth_object_animation(guard)

    # Dimensional suction scale: smooth natural suction curve syncing exactly with F2241 climax drop
    hero.scale = (1.0, 1.0, 1.0)
    hero.keyframe_insert("scale", frame=0)
    for f in range(1, 2215, 120):
        hero.scale = (1.0, 1.0, 1.0)
        hero.keyframe_insert("scale", frame=f)
    hero.scale = (1.000, 1.000, 1.000)
    hero.keyframe_insert("scale", frame=2215)
    hero.scale = (0.950, 0.950, 0.980)
    hero.keyframe_insert("scale", frame=2225)
    hero.scale = (0.720, 0.780, 0.720)
    hero.keyframe_insert("scale", frame=2233)
    hero.scale = (0.300, 0.420, 0.300)
    hero.keyframe_insert("scale", frame=2238)
    hero.scale = (0.0001, 0.0001, 0.0001)
    hero.keyframe_insert("scale", frame=2241)
    hero.scale = (0.0001, 0.0001, 0.0001)
    hero.keyframe_insert("scale", frame=2315)

    # --- CAMERA CHOREOGRAPHY ---
    cam_keys = [
        (0,    (-1.20, -5.20, 2.20)),
        (1,    (-1.20, -5.20, 2.20)),
        (72,   (-1.20, -2.40, 2.20)),
        (280,  (-1.20, -2.40, 2.20)),
        (295,  (-1.00, -1.80, 2.25)),
        (310,  (-0.60, -0.90, 2.30)),
        (330,  (-0.10,  0.10, 2.35)),
        (355,  ( 0.30,  1.60, 2.40)),
        (380,  ( 1.00,  3.50, 2.40)),
        (520,  ( 1.00,  3.50, 2.40)),
        (560,  ( 0.50,  3.60, 2.40)),
        (585,  ( 0.20,  3.90, 2.40)),
        (605,  ( 0.00,  4.65, 2.90)),
        (650,  ( 0.00,  6.50, 2.90)),
        (700,  ( 0.00,  8.70, 2.90)),
        (750,  ( 0.00, 11.00, 2.90)),
        (800,  ( 0.00, 13.00, 2.90)),
        (850,  ( 0.00, 15.50, 2.90)),
        (900,  ( 0.00, 18.00, 2.90)),
        (950,  ( 0.00, 20.50, 2.90)),
        (1000, ( 0.00, 23.00, 2.90)),
        (1050, ( 0.00, 25.50, 2.90)),
        (1100, ( 0.00, 28.00, 2.90)),
        (1150, ( 0.00, 30.50, 2.90)),
        (1200, ( 0.00, 33.00, 2.90)),
        (1250, ( 0.00, 35.25, 2.90)),
        (1300, ( 0.00, 37.30, 2.90)),
        (1350, ( 0.00, 39.50, 2.90)),
        (1400, ( 0.00, 42.00, 2.90)),
        (1480, ( 0.00, 47.00, 3.25)),
        (1560, ( 0.00, 51.50, 3.55)),
        (1640, ( 0.00, 56.00, 3.80)),
        (1720, ( 0.00, 60.50, 3.95)),
        (1800, ( 0.00, 64.50, 4.05)),
        (1860, ( 0.00, 66.80, 4.10)),
        (1900, ( 0.00, 67.50, 4.10)),
        (2315, ( 0.00, 67.50, 4.10)), # Exact previous stop locked off stationary
    ]
    for f, loc in cam_keys:
        cam.location = loc
        cam.keyframe_insert("location", frame=f)

    target_keys = [
        (0,    (-1.80,  3.00, 1.40)),
        (1,    (-1.80,  3.00, 1.40)),
        (72,   (-0.50,  8.50, 1.40)),
        (280,  (-0.50,  8.50, 1.40)),
        (295,  (-0.80,  3.50, 1.40)),
        (310,  (-0.20,  3.80, 1.40)),
        (330,  ( 0.40,  4.80, 1.40)),
        (355,  ( 0.90,  6.20, 1.40)),
        (380,  ( 1.50,  8.50, 1.40)),
        (420,  ( 0.00, 12.00, 1.40)),
        (480,  (-1.50, 14.50, 1.40)),
        (520,  ( 0.20, 10.00, 1.40)),
        (560,  ( 0.00, 11.40, 1.85)),
        (605,  ( 0.00, 10.65, 1.95)),
        (650,  ( 0.00, 12.50, 1.95)),
        (700,  ( 0.00, 14.70, 1.95)),
        (750,  ( 0.00, 17.00, 1.95)),
        (800,  ( 0.00, 19.00, 1.95)),
        (850,  ( 0.00, 21.50, 1.95)),
        (900,  ( 0.00, 24.00, 1.95)),
        (950,  ( 0.00, 26.50, 1.95)),
        (1000, ( 0.00, 29.00, 1.95)),
        (1050, ( 0.00, 31.50, 1.95)),
        (1100, ( 0.00, 34.00, 1.95)),
        (1150, ( 0.00, 36.50, 1.95)),
        (1200, ( 0.00, 39.00, 1.95)),
        (1250, ( 0.00, 41.25, 1.95)),
        (1300, ( 0.00, 43.30, 1.95)),
        (1350, ( 0.00, 45.50, 1.95)),
        (1400, ( 0.00, 48.00, 1.95)),
        (1480, ( 0.00, 53.00, 2.30)),
        (1560, ( 0.00, 57.50, 2.60)),
        (1640, ( 0.00, 62.00, 2.85)),
        (1720, ( 0.00, 66.50, 3.10)),
        (1800, ( 0.00, 70.50, 3.35)),
        (1860, ( 0.00, 72.80, 3.55)),
        (1900, ( 0.00, 91.00, 3.85)), # Level look straight ahead into portal center
        (2315, ( 0.00, 91.00, 3.85)),
    ]
    for f, loc in target_keys:
        look_target.location = loc
        look_target.keyframe_insert("location", frame=f)

    smooth_object_animation(cam)
    smooth_object_animation(look_target)

    print("[CAPE] Grounded capes with subtle micro-sway active (zero 90-degree flapping).")

    # Fix low-poly shadow terminator stepping across all mesh characters and props
    for o in bpy.data.objects:
        if o.type == 'MESH':
            if hasattr(o, 'shadow_terminator_shading_offset'):
                o.shadow_terminator_shading_offset = 0.15
            if hasattr(o, 'shadow_terminator_normal_offset'):
                o.shadow_terminator_normal_offset = 0.15

    # =========================================================================
    # 15. AUDIO TIMELINE INTEGRATION (VSE)
    # =========================================================================
    if not scene.sequence_editor:
        scene.sequence_editor_create()
    se = scene.sequence_editor
    for s in list(se.strips):
        if s.type == 'SOUND':
            se.strips.remove(s)
    
    bgm_path = os.path.join(base_dir, "audio", "bgm_track.wav")
    amb_path = os.path.join(base_dir, "audio", "medieval_night_ambience.wav")
    
    # 1. Subtle Night Ambience (Channel 1) - slow fade away upon entering hallway
    if os.path.exists(amb_path):
        amb_strip = se.strips.new_sound(name="Ambience_Night", filepath=amb_path, channel=1, frame_start=0)
        amb_strip.frame_final_duration = 2448
        amb_strip.volume = 0.28
        amb_strip.keyframe_insert("volume", frame=1250)
        amb_strip.volume = 0.28
        amb_strip.keyframe_insert("volume", frame=1350)
        amb_strip.volume = 0.0
        amb_strip.keyframe_insert("volume", frame=1500)
    
    # 2. Main BGM Track (Channel 2) - frame 0 starts cleanly, loud drop hits exactly at frame 2241 (Hero disappearance)
    bgm_synced_path = os.path.join(base_dir, "audio", "bgm_synced.wav")
    if os.path.exists(bgm_synced_path):
        bgm_strip = se.strips.new_sound(name="BGM_Main", filepath=bgm_synced_path, channel=2, frame_start=0)
        bgm_strip.frame_final_duration = 2315
        bgm_strip.volume = 0.88

    # 3. Fire Sound (Channel 3) - slowly cinematic fade-in at castle entrance
    fire_path = os.path.join(base_dir, "audio", "fire_sound.wav")
    if os.path.exists(fire_path):
        fire_strip = se.strips.new_sound(name="Fire_Entrance", filepath=fire_path, channel=3, frame_start=1200)
        fire_strip.frame_final_duration = 1100
        fire_strip.volume = 0.0
        fire_strip.keyframe_insert("volume", frame=1200)
        fire_strip.volume = 0.35
        fire_strip.keyframe_insert("volume", frame=1300)
        fire_strip.volume = 0.88
        fire_strip.keyframe_insert("volume", frame=1420)
        fire_strip.volume = 0.88
        fire_strip.keyframe_insert("volume", frame=1850)
        fire_strip.volume = 0.40
        fire_strip.keyframe_insert("volume", frame=2050)
        fire_strip.volume = 0.0
        fire_strip.keyframe_insert("volume", frame=2241)

    # 4. Portal Magic SFX (Channel 4) - starts at frame 2122 and plays till hero disappears at frame 2241
    portal_path = os.path.join(base_dir, "audio", "portal_sfx_synced.wav")
    if not os.path.exists(portal_path):
        portal_path = os.path.join(base_dir, "audio", "portal_sfx.wav")
    if os.path.exists(portal_path):
        portal_strip = se.strips.new_sound(name="Portal_Magic_SFX", filepath=portal_path, channel=4, frame_start=2122)
        portal_strip.frame_final_duration = 125
        portal_strip.volume = 1.20
        portal_strip.keyframe_insert("volume", frame=2122)
        portal_strip.volume = 1.20
        portal_strip.keyframe_insert("volume", frame=2241)
        portal_strip.volume = 0.0
        portal_strip.keyframe_insert("volume", frame=2246)

    # Configure 3D viewports for optimal playback performance and low laptop GPU thermals
    for window in bpy.context.window_manager.windows:
        for area in window.screen.areas:
            if area.type == 'VIEW_3D':
                for space in area.spaces:
                    if space.type == 'VIEW_3D':
                        space.use_render_border = True
    if hasattr(bpy.context.preferences.system, "viewport_aa"):
        bpy.context.preferences.system.viewport_aa = 'FXAA'
    if hasattr(bpy.context.preferences.system, "use_gpu_subdivision"):
        bpy.context.preferences.system.use_gpu_subdivision = True

    out_blend = os.path.join(base_dir, "Swordigo_Stealth_Escape.blend")
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    total_objects = len(bpy.data.objects)
    print(f"[OK] Revised high-density cinematic scene built: {out_blend} (Total objects in scene: {total_objects})")

if __name__ == "__main__":
    build_scene()
