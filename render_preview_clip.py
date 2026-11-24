"""
Fast Preview Renderer for Final 3.5 Seconds (Frames 276-360)
"""
import bpy
import os
import subprocess

def render_preview():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    frames_dir = os.path.join(base_dir, "frames_final_preview")
    os.makedirs(frames_dir, exist_ok=True)
    
    scene = bpy.context.scene
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    scene.render.fps = 24
    scene.frame_start = 276
    scene.frame_end = 360

    # Workbench for high-speed stylized render
    scene.render.engine = 'BLENDER_WORKBENCH'
    scene.display.shading.light = 'STUDIO'
    scene.display.shading.color_type = 'TEXTURE'
    scene.display.shading.show_shadows = False
    scene.display.shading.background_type = 'VIEWPORT'
    scene.display.shading.background_color = (0.05, 0.08, 0.16)

    scene.render.image_settings.file_format = 'PNG'
    scene.render.filepath = os.path.join(frames_dir, "frame_")

    print("[1/2] Rendering final 85 frames (frames 276-360, 720p)...")
    bpy.ops.render.render(animation=True)
    print("[1/2] Preview frames complete!")

    output_mp4 = os.path.join(base_dir, "swordigo_final_shot.mp4")
    input_pattern = os.path.join(frames_dir, "frame_%04d.png")
    
    print(f"[2/2] Encoding MP4 to: {output_mp4} ...")
    cmd = [
        "ffmpeg", "-y",
        "-framerate", "24",
        "-start_number", "276",
        "-i", input_pattern,
        "-c:v", "libx264",
        "-profile:v", "high",
        "-crf", "20",
        "-pix_fmt", "yuv420p",
        output_mp4
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print("FFmpeg Error:", res.stderr)
    else:
        print(f"\n[DONE] Preview video ready at: {output_mp4}")

if __name__ == "__main__":
    render_preview()
