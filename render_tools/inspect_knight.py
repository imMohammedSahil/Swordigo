import bpy

print("=== SCENE OBJECTS ===")
for obj in bpy.data.objects:
    name_low = obj.name.lower()
    if any(k in name_low for k in ['knight', 'guard', 'crate', 'hero']):
        print(f"{obj.name} | type={obj.type} | loc={obj.location}")

print("\n=== ARMATURES & ANIMATIONS ===")
for arm in bpy.data.armatures:
    print(f"Armature: {arm.name}")

for action in bpy.data.actions:
    print(f"Action: {action.name}, frames={action.frame_range}")
