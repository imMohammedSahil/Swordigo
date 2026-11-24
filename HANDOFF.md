# Swordigo 3D Stealth Escape - Project Handoff

## 1. Project Overview
- **Phase 1 (Current - FCG):** 3D Stealth Escape animated cutscene in Blender featuring a Rogue (Hero) sneaking past a patrolling Knight (Guard) in a medieval town.
- **Phase 2 (Upcoming - Compiler Design):** Scene is architected to be driven by a custom domain-specific language (DSL compiler) next month.

---

## 2. Master Deliverables
- **Cutscene Video (720p, 24 fps, 15 sec):** [`swordigo_stealth_escape_720p.mp4`](file:///c:/Antigravity/Swordigo/swordigo_stealth_escape_720p.mp4)
- **Final Shot Preview Video (3.5 sec, Frames 276-360):** [`swordigo_final_shot.mp4`](file:///c:/Antigravity/Swordigo/swordigo_final_shot.mp4)
- **Blender Scene File:** [`Swordigo_Stealth_Escape.blend`](file:///c:/Antigravity/Swordigo/Swordigo_Stealth_Escape.blend)
- **Director Script (Scene Generator):** [`scene_director.py`](file:///c:/Antigravity/Swordigo/scene_director.py)
- **Render Script:** [`render_video.py`](file:///c:/Antigravity/Swordigo/render_video.py)
- **Preview Render Script (Final 3.5s):** [`render_preview_clip.py`](file:///c:/Antigravity/Swordigo/render_preview_clip.py)
- **FCG Guide:** [`FCG_PROJECT_GUIDE.md`](file:///c:/Antigravity/Swordigo/FCG_PROJECT_GUIDE.md)
- **Compiler Design Architecture:** [`COMPILER_DESIGN_INTEGRATION_GUIDE.md`](file:///c:/Antigravity/Swordigo/COMPILER_DESIGN_INTEGRATION_GUIDE.md)

---

## 3. Directorial Choreography (Locked)
1. **Scene 1 (Frames 1–55):** Knight stands facing north down the street. Hero enters and hides behind the giant crate fortress on the **left** ($X = -2.4, Y = 0.6$).
2. **Scene 2 (Frames 56–140):** Knight suspects a sound, turns 180° around in doubt, scans directly toward the left crate cluster, pauses, sees nothing, and turns back north.
3. **Scene 3 (Frames 141–220):** Knight marches north toward the junction. Hero slides out into the street and dashes across to Cover 2 on the **right** ($X = 2.2, Y = 6.2$).
4. **Scene 4 (Frames 221–360):** 
   - Knight reaches the junction and **turns left into the side market alley** ($Y = 15.5$).
   - Hero steps forward and advances straight north toward the grand stone archway.
   - **Camera:** Follows behind the Hero while panning gently to the left to capture **both characters simultaneously** (Knight walking away into the left alley, Hero advancing straight).
   - **Exit:** Camera smoothly realigns directly behind the Hero in third-person perspective (TPP) as he escapes into freedom.

---

## 4. Key Fixes & Improvements Implemented
- **Atmospheric Sky & Environment (301 Scene Objects):** A glowing stylized 3D moon sphere, deep midnight navy backdrop, catapult siege ammo pyramids (`projectile_catapult.fbx`), and realistic 3D interior castle hallway with weapon rack, military weapons chest, and quiver of arrows subtly visible in deep atmospheric shadow.
- **Cleaned Visibility & Sightlines:** Replaced the barrel ("jug") with a military long chest and quiver of arrows, and darkened the hallway walls and floor to deep shadow so interior props remain subtly visible without excessive brightness; removed locked wooden castle door and inner recessed wall in the final shot to create an authentic 3D open arched portal; removed center gate tree to keep castle doorway completely open and unobstructed; removed off-camera distant mountains and side church to optimize scene cleanliness and performance; removed clouds per presentation requirements.
- **Warm Medieval Street Lighting:** Added atmospheric warm lantern and torchlight point sources at cover outposts, market alley, tavern, and gate archways to bring the night town to life.
- **Architectural & Fortification Expansion:** Integrated the Royal Castle, Cathedral church, catapult defense towers, scaffolding, stone town walls, and perimeter fences.
- **High-Density Town Clutter (4.5x Density):** 160+ medieval props and structures across 11 zoned sectors.
- **Zero Collision Clipping:** Validated clearance corridors for both characters; Knight's market alley walkway ($Y=14.2..16.8$) and Hero's central escape boulevard ($X=-0.8..+0.8$) remain 100% unobstructed.
- **Hero-Centric Camera:** Camera stays anchored to the Hero throughout, avoiding whip-pans and crate penetration.

---

## 5. Command Reference
```powershell
# Rebuild scene from code
& "C:\Program Files\Blender Foundation\Blender 5.0\blender.exe" -b --python "c:\Antigravity\Swordigo\scene_director.py"

# Fast 720p render & MP4 compile
& "C:\Program Files\Blender Foundation\Blender 5.0\blender.exe" -b "c:\Antigravity\Swordigo\Swordigo_Stealth_Escape.blend" --python "c:\Antigravity\Swordigo\render_video.py"
```
