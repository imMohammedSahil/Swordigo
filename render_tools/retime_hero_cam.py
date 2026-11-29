
import bpy

hero = bpy.data.objects.get('Hero')
cam = bpy.data.objects.get('Cinematic_Cam')
target = bpy.data.objects.get('Cam_Target')

hero_keys = [
    (560, (1.28, 6.60, 0.00)),
    (580, (0.50, 7.20, 0.00)),
    (600, (0.00, 8.50, 0.00)),
    (640, (0.00, 14.00, 0.00)),
    (680, (0.00, 22.00, 0.00)),
    (720, (0.00, 31.00, 0.08)),
    (760, (0.00, 40.50, 0.08)),
    (790, (0.00, 46.50, 0.28)),
    (820, (0.00, 53.00, 0.80)),
    (845, (0.00, 58.50, 1.25)),
    (855, (0.00, 59.50, 1.30)),
    (865, (0.00, 60.50, 1.40)),
    (880, (0.00, 60.50, 1.40))
]

for f, loc in hero_keys:
    hero.location = loc
    hero.keyframe_insert('location', frame=f)

# Hero scale suction into vortex
hero.scale = (1.0, 1.0, 1.0)
hero.keyframe_insert('scale', frame=845)
hero.scale = (0.05, 0.05, 0.05)
hero.keyframe_insert('scale', frame=865)
hero.scale = (0.0001, 0.0001, 0.0001)
hero.keyframe_insert('scale', frame=870)

cam_keys = [
    (560, (0.50, 3.60, 2.40)),
    (600, (0.00, 4.65, 2.90)),
    (640, (0.00, 9.50, 2.90)),
    (680, (0.00, 17.00, 2.90)),
    (720, (0.00, 25.50, 2.90)),
    (760, (0.00, 34.50, 2.90)),
    (790, (0.00, 40.50, 3.10)),
    (820, (0.00, 46.50, 3.40)),
    (850, (0.00, 52.00, 3.50)),
    (880, (0.00, 52.00, 3.50))
]
for f, loc in cam_keys:
    cam.location = loc
    cam.keyframe_insert('location', frame=f)

target_keys = [
    (560, (0.00, 11.40, 1.85)),
    (600, (0.00, 10.65, 1.95)),
    (640, (0.00, 16.00, 1.95)),
    (680, (0.00, 24.00, 1.95)),
    (720, (0.00, 33.00, 1.95)),
    (760, (0.00, 43.00, 1.95)),
    (790, (0.00, 49.00, 2.20)),
    (820, (0.00, 55.50, 2.50)),
    (850, (0.00, 59.50, 2.80)),
    (880, (0.00, 59.50, 2.80))
]
for f, loc in target_keys:
    target.location = loc
    target.keyframe_insert('location', frame=f)

bpy.context.scene.frame_end = 880
bpy.ops.wm.save_mainfile()
print('Hero, Camera, and Target keyframes inserted successfully up to frame 880!')
