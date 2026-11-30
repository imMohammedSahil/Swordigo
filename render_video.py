"""
Master 1080p Video Renderer & MP4 Encoder for Swordigo Stealth Escape
"""
import bpy
import os
import subprocess

def render_and_encode():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    frames_dir = os.path.join(base_dir, "frames")
    os.makedirs(frames_dir, exist_ok=True)
    
    scene = bpy.context.scene
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.fps = 24
    scene.frame_start = 1
    total_frames = scene.frame_end

    # EEVEE Next cinematic lighting, ambient occlusion, shadows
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

    print(f"[1/3] Exporting synchronized audio mixdown from VSE...")
    audio_mixdown = os.path.join(base_dir, "audio_mixdown.wav")
    try:
        bpy.ops.sound.mixdown(filepath=audio_mixdown, container='WAV', codec='PCM')
        has_audio = os.path.exists(audio_mixdown) and os.path.getsize(audio_mixdown) > 0
    except Exception as e:
        print(f"[WARNING] Sound mixdown skipped: {e}")
        has_audio = False

    print(f"[2/3] Rendering {total_frames} frames (1080p FHD)...")
    bpy.ops.render.render(animation=True)
    print("[2/3] Frames render complete!")

    # Encode with FFmpeg
    output_mp4 = os.path.join(base_dir, "swordigo_stealth_escape_1080p.mp4")
    input_pattern = os.path.join(frames_dir, "frame_%04d.png")
    
    print(f"[3/3] Encoding 1080p MP4 video with FFmpeg to: {output_mp4} ...")
    cmd = [
        "ffmpeg", "-y",
        "-framerate", "24",
        "-i", input_pattern,
    ]
    if has_audio:
        cmd.extend(["-i", audio_mixdown])

    cmd.extend([
        "-c:v", "libx264",
        "-profile:v", "high",
        "-crf", "18",
        "-pix_fmt", "yuv420p",
    ])
    if has_audio:
        cmd.extend(["-c:a", "aac", "-b:a", "192k", "-shortest"])

    cmd.append(output_mp4)
    subprocess.run(cmd, check=True)

    if has_audio and os.path.exists(audio_mixdown):
        os.remove(audio_mixdown)

    print(f"\n[DONE] 1080p Video ready at: {output_mp4}\n")

if __name__ == "__main__":
    render_and_encode()
