import bpy, os, subprocess

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
blend_path = os.path.join(base_dir, "render_tools", "Swordigo_Guard_Lookback_Fix.blend")
frames_dir = os.path.join(base_dir, "frames")
os.makedirs(frames_dir, exist_ok=True)
out_video = os.path.join(base_dir, "render_tools", "guard_lookback.mp4")

scene = bpy.context.scene
scene.render.image_settings.file_format = 'PNG'

print("=== STARTING RENDERING FRAMES 380 TO 400 ===")
for f in range(380, 401):
    scene.frame_set(f)
    frame_path = os.path.join(frames_dir, f"frame_{f:04d}.png")
    scene.render.filepath = frame_path
    bpy.ops.render.render(write_still=True)
    print(f"Rendered frame {f:04d} -> {frame_path}")

print("=== ALL 21 FRAMES RENDERED! NOW ENCODING q2_guard_lookback.mp4 ===")

# Frame sequence: 380..388 (9 frames), 388 held for 59 frames, 389..400 (12 frames) = 80 frames (3.33s @ 24fps)
frame_numbers = list(range(380, 389)) + [388] * 59 + list(range(389, 401))
print(f"Total encoded frames: {len(frame_numbers)} ({len(frame_numbers)/24.0:.2f}s)")

cmd = [
    'ffmpeg', '-y',
    '-f', 'image2pipe',
    '-framerate', '24',
    '-i', '-',
    '-c:v', 'libx264',
    '-pix_fmt', 'yuv420p',
    '-crf', '12',
    '-preset', 'slow',
    out_video
]

proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
for f in frame_numbers:
    p = os.path.join(frames_dir, f"frame_{f:04d}.png")
    with open(p, 'rb') as img_f:
        proc.stdin.write(img_f.read())

proc.stdin.close()
proc.wait()
print(f"Successfully encoded {out_video}, size={os.path.getsize(out_video)} bytes!")
