
import bpy

print('=== Adjusting Swordigo_Close_Portal.blend ===')

# 1. Remove Torches 3, 4, 5
to_remove = [obj.name for obj in bpy.data.objects if any(suffix in obj.name for suffix in ['_L3', '_L4', '_L5', '_R3', '_R4', '_R5']) and any(k in obj.name for k in ['Hallway_Torch', 'Torch_Hallway'])]
for name in to_remove:
    obj = bpy.data.objects.get(name)
    if obj:
        bpy.data.objects.remove(obj, do_unlink=True)
print(f'Removed {len(to_remove)} objects from Torches 3, 4, 5')

# 2. Position Portal at y=59.5 (Floor at y=59.5 is z=1.30)
dy = 59.5 - 90.95
dz = 1.30 - 3.58

portal_objs = [
    'Hallway_Portal_Vortex_Mesh',
    'Hallway_Portal_Lintel',
    'Hallway_Portal_Pillar_-0.85',
    'Hallway_Portal_Pillar_0.85',
    'Hallway_Portal_Light'
]
for name in portal_objs:
    o = bpy.data.objects.get(name)
    if o:
        o.location.y += dy
        o.location.z += dz
        print(f'Shifted {name} to {o.location}')

bw = bpy.data.objects.get('Hallway_BackWall')
if bw:
    bw.location.y = 61.2
    bw.location.z += dz
    print(f'Shifted BackWall to {bw.location}')

# 3. Shorten Hallway floor, ceiling, and walls to fit new length
for wname in ['Hallway_Wall_L', 'Hallway_Wall_R', 'Hallway_Ceiling', 'Hallway_Floor']:
    o = bpy.data.objects.get(wname)
    if o:
        o.location.y = 50.78
        o.scale.y = 20.85 / 52.5

bpy.ops.wm.save_mainfile()
print('Successfully saved adjusted blend file!')
