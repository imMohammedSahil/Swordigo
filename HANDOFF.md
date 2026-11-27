# Swordigo 3D Stealth Escape - Project Handoff

## 1. Project Status
- **Current State:** Fully scripted 560-frame (23.3s @ 24fps) 3D stealth escape cutscene in Blender 5.0.
- **Scene File:** [`Swordigo_Stealth_Escape.blend`](file:///c:/Antigravity/Swordigo/Swordigo_Stealth_Escape.blend) (539 objects).
- **Master Script:** [`scene_director.py`](file:///c:/Antigravity/Swordigo/scene_director.py).
- **Git Commit:** `158a6ee` on `master`.

---

## 2. Latest Critical Fixes
1. **Barrel Heights & Wall Clipping:** Fixed junction barrels clipping into Barracks wall ($X=-4.10$ curb) and eliminated floating top stacked barrels ($Z=0.95\text{m}$).
2. **Knight Turn & Stance:** Replaced premature walk cycle with solid, grounded `Idle` stance during the 180° turnaround (frames 46–82). Eliminates the unnatural left-leg kick towards screen-left.
3. **Knight Arm Flare / T-Pose Pop Elimination:** Set NLA strip extrapolation to `HOLD_FORWARD` across all locomotion transitions (`Idle` -> `Walking_B` at f164, `Walking_B` -> `Idle` at f208, and `Idle` -> `Walking_B` at f218 into alley). Eliminates the pop where Knight's arms flared up horizontally into rest/T-pose while blending into walk cycles.
4. **Observation Hold:** Extended Knight's tense observation pause from frame 82 to 142 with subtle slow scan toward Crate 1.
5. **Stealth & Camera Sync:** Hero and Camera hold behind Crate 1 until frame 172. Hero only dashes to Cover 2 after Knight completely turns north and begins walking.
6. **Cinematic EEVEE Lighting, Dark Sky & Torch Fix:** Switched `render_video.py` and `scene_director.py` to `BLENDER_EEVEE` (`AgX`, raytraced AO/GI, 16-sample render), created a dark midnight `Night_World` shader + matte `Sky_Mat` (eliminating white sky), set high-roughness PBR cobblestone materials (fixing white tile borders in shadows), and attached a physical handheld `Guard_Torch` (`torch_lit.glb` + flickering flame & forward `Guard_Spot`) to the Knight's right hand (`handslot.r`).
7. **Elimination of Red Dot Fireflies (Fast GI Noise):** Switched EEVEE fast GI method from noisy screen-space `GLOBAL_ILLUMINATION` to `AMBIENT_OCCLUSION_ONLY` with indirect surface and glossy clamping ($2.0$). Completely eliminates the stippled red/orange firefly dots bouncing off the royal carpet and torchlight around the castle archway.
8. **Crisp Shadow Edges & Terminator Smoothing:** Upgraded EEVEE shadow engine (`shadow_pool_size='1024'`, `shadow_ray_count=4`, `shadow_step_count=16`, `shadow_resolution_scale=2.0`), tightened torch soft radius from $0.45\text{m}$ to $0.08\text{m}$ with `use_shadow_jitter=True`, tightened Moonlight cascade to $65\text{m}$, and added `shadow_terminator_shading_offset=0.15` across all meshes. Completely removes blurry dither noise, shadow crawling, and blocky terminator stepping on Hero's cloak and props.
9. **Real-time Playback Optimization (24+ FPS):** Decoupled viewport interactive samples (`taa_samples=12`) from render samples (`taa_render_samples=32`), set point light shadow cutoff distances ($16\text{m}$) to eliminate off-screen shadow map redraws, and lowered cape viewport subsurf to level 1 (keeping render at level 2). Delivers smooth 24+ fps viewport playback through Numpad 0 camera with zero render quality loss.

---

## 3. Quick Run Commands (PowerShell)
```powershell
# Rebuild scene from procedural script
& "C:\Program Files\Blender Foundation\Blender 5.0\blender.exe" -b --python "c:\Antigravity\Swordigo\scene_director.py"

# Render single frame (e.g. frame 65)
& "C:\Program Files\Blender Foundation\Blender 5.0\blender.exe" -b "c:\Antigravity\Swordigo\Swordigo_Stealth_Escape.blend" -f 65 -o "c:\tmp\####"

# Render full cutscene (560 frames to MP4)
& "C:\Program Files\Blender Foundation\Blender 5.0\blender.exe" -b "c:\Antigravity\Swordigo\Swordigo_Stealth_Escape.blend" --python "c:\Antigravity\Swordigo\render_video.py"
```
