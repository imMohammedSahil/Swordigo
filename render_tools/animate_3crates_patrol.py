
import bpy
import math

scene = bpy.context.scene
hero = bpy.data.objects.get('Hero')
guard2 = bpy.data.objects.get('Guard2')
cam = bpy.data.objects.get('Cinematic_Cam')
target = bpy.data.objects.get('Cam_Target')

# 1. Animate Hero
# Clear keyframes on Hero for frame >= 560
for f in range(560, 2600):
    try:
        hero.keyframe_delete('location', frame=f)
    except:
        pass
    try:
        hero.keyframe_delete('rotation_euler', frame=f)
    except:
        pass

hero_keys = [
    # (frame, (x, y, z), (rx, ry, rz_deg))
    (560,  ( 2.35,  6.60, 0.00), (0, 0, 0)),
    (580,  ( 1.80,  8.50, 0.00), (0, 0, 15)),
    (605,  ( 0.40, 12.50, 0.00), (0, 0, 20)),
    (635,  (-1.60, 17.50, 0.00), (0, 0, 20)),
    (660,  (-3.00, 21.50, 0.00), (0, 0, 15)),
    (680,  (-3.60, 24.00, 0.00), (0, 0, 0)),   # Arrives behind Crate 3
    (790,  (-3.60, 24.00, 0.00), (0, 0, 0)),   # Holds cover during Guard 2 patrol
    (815,  (-2.60, 26.50, 0.00), (0, 0, -20)), # Curves out onto red carpet
    (840,  (-0.80, 29.50, 0.00), (0, 0, -15)),
    (865,  ( 0.00, 33.00, 0.00), (0, 0, 0)),   # Centered on red carpet
    (920,  ( 0.00, 40.00, 0.00), (0, 0, 0)),
    (980,  ( 0.00, 48.00, 0.00), (0, 0, 0)),
    (1040, ( 0.00, 56.00, 0.00), (0, 0, 0)),
    (1076, ( 0.00, 59.50, 0.00), (0, 0, 0)),   # Steps into portal (head submerged)
    (1100, ( 0.00, 61.50, 0.00), (0, 0, 0)),
]

for f, loc, rot_deg in hero_keys:
    hero.location = loc
    hero.rotation_euler = (math.radians(rot_deg[0]), math.radians(rot_deg[1]), math.radians(rot_deg[2]))
    hero.keyframe_insert('location', frame=f)
    hero.keyframe_insert('rotation_euler', frame=f)

# 2. Animate Guard 2
if guard2:
    # Clear any existing keyframes
    if guard2.animation_data and guard2.animation_data.action:
        guard2.animation_data_clear()
    
    guard2_keys = [
        # (frame, (x, y, z), rot_z_deg)
        (0,    (-6.50, 27.20, 0.00), 90),
        (680,  (-6.50, 27.20, 0.00), 90),   # Starts walking across at frame 680
        (760,  ( 3.80, 27.20, 0.00), 90),   # Reaches right side at frame 760
        (780,  ( 3.80, 27.20, 0.00), 0),    # Turns to face right wall (North/East)
        (1200, ( 3.80, 27.20, 0.00), 0),    # Holds facing wall
    ]
    for f, loc, rot_z in guard2_keys:
        guard2.location = loc
        guard2.rotation_euler = (0, 0, math.radians(rot_z))
        guard2.keyframe_insert('location', frame=f)
        guard2.keyframe_insert('rotation_euler', frame=f)

# 3. Animate Camera & Target
if cam and target:
    for f in range(560, 2600):
        try:
            cam.keyframe_delete('location', frame=f)
        except:
            pass
        try:
            target.keyframe_delete('location', frame=f)
        except:
            pass

    cam_keys = [
        (560,  ( 2.20,  1.50, 2.50)),
        (680,  (-3.60, 18.80, 2.50)),   # Cam framing Crate 3 & courtyard
        (790,  (-3.60, 18.80, 2.50)),   # Steady hold during patrol
        (865,  ( 0.00, 27.80, 2.50)),   # Centered behind red carpet
        (980,  ( 0.00, 42.80, 2.65)),
        (1076, ( 0.00, 54.35, 2.65)),   # Portal threshold
        (1100, ( 0.00, 55.00, 2.65)),
    ]
    for f, loc in cam_keys:
        cam.location = loc
        cam.keyframe_insert('location', frame=f)

    target_keys = [
        (560,  ( 2.20,  6.60, 1.40)),
        (680,  (-2.00, 26.00, 1.40)),   # Framing hero and courtyard
        (790,  (-2.00, 26.00, 1.40)),
        (865,  ( 0.00, 33.00, 1.40)),
        (980,  ( 0.00, 48.00, 1.40)),
        (1076, ( 0.00, 59.50, 1.40)),
        (1100, ( 0.00, 60.00, 1.40)),
    ]
    for f, loc in target_keys:
        target.location = loc
        target.keyframe_insert('location', frame=f)

bpy.ops.wm.save_as_mainfile()
print('Animation keyframes successfully applied and saved to Swordigo_3Crates_Sequence.blend!')
