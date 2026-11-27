"""
Fast 720p Video Renderer & MP4 Compiler for Swordigo Stealth Escape
"""
import bpy
import os
import subprocess

def render_and_encode():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    frames_dir = os.path.join(base_dir, "frames")
    os.makedirs(frames_dir, exist_ok=True)
    
    scene = bpy.context.scene
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    scene.render.fps = 24
    scene.frame_start = 1
    # Maintain full timeline set by scene_director (e.g. 560 frames)
    total_frames = scene.frame_end

    # EEVEE for cinematic lighting, ambient occlusion, shadows, and glowing torches
    scene.render.engine = 'BLENDER_EEVEE'
    if hasattr(scene.eevee, "fast_gi_method"):
        scene.eevee.fast_gi_method = 'AMBIENT_OCCLUSION_ONLY'
    if hasattr(scene.eevee, "clamp_surface_indirect"):
        scene.eevee.clamp_surface_indirect = 2.0
    if hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = 32
    scene.view_settings.view_transform = 'AgX'

    scene.render.image_settings.file_format = 'PNG'
    scene.render.filepath = os.path.join(frames_dir, "frame_")

    print(f"[1/2] Rendering {total_frames} frames (720p)...")
    bpy.ops.render.render(animation=True)
    print("[1/2] Frames render complete!")

    # Encode with FFmpeg
    output_mp4 = os.path.join(base_dir, "swordigo_stealth_escape_720p.mp4")
    input_pattern = os.path.join(frames_dir, "frame_%04d.png")
    
    print(f"[2/2] Encoding MP4 video with FFmpeg to: {output_mp4} ...")
    cmd = [
        "ffmpeg", "-y",
        "-framerate", "24",
        "-i", input_pattern,
        "-c:v", "libx264",
        "-profile:v", "high",
        "-crf", "20",
        "-pix_fmt", "yuv420p",
        output_mp4
    ]
    subprocess.run(cmd, check=True)
    print(f"\n[DONE] 720p Video ready at: {output_mp4}\n")

if __name__ == "__main__":
    render_and_encode()
