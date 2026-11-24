import bpy
import math
import os

base_dir = os.path.dirname(os.path.abspath(__file__))

def test_tpp():
    scene = bpy.context.scene
    
    # 1. Hero: at (0, -4, 0), rotation Z = 0 deg (or let's test if 0 or 180 faces away)
    hero = bpy.data.objects.get("Hero")
    if hero:
        hero.animation_data_clear()
        hero.location = (0.0, -4.0, 0.0)
        hero.rotation_euler = (0, 0, 0) # Let's check 0 vs 180
        # If in the previous screenshot rotation was 0 (restored by animation), then 180 WILL turn his back!
        hero.rotation_euler = (0, 0, math.radians(180))
        
    guard = bpy.data.objects.get("Guard")
    if guard:
        guard.animation_data_clear()
        guard.location = (0.0, 10.0, 0.0)
        guard.rotation_euler = (0, 0, 0) # Facing towards player
        
    cam = bpy.data.objects.get("TPP_Cam")
    if cam:
        cam.animation_data_clear()
        cam.location = (0.4, -6.8, 2.2) # Slightly over right shoulder
        cam.rotation_euler = (math.radians(78), 0, math.radians(-3))

    test_img = os.path.join(base_dir, "test_tpp_view_frame1.png")
    scene.render.filepath = test_img
    bpy.ops.render.render(write_still=True)
    print("Rendered.")

if __name__ == "__main__":
    test_tpp()
