# Swordigo 3D Stealth Escape: Cinematic Animation Engine

A procedural 3D animation and cinematic cutscene engine implemented in Blender 5.0 Python (`bpy`). The system builds an entire low-poly medieval stealth scenario, orchestrating skeletal animation blend trees, dynamic Third-Person Perspective (TPP) camera kinematics, procedural volumetric lighting, and multi-channel synchronized audio.

## Watch / Download Cutscene

- **Direct Download (1080p 24 FPS MP4, ~48.6 MB):** [Download Swordigo_Stealth_Escape.mp4](https://github.com/imMohammedSahil/Swordigo/releases/latest/download/Swordigo_Stealth_Escape.mp4)
- **All Releases:** [GitHub Releases](https://github.com/imMohammedSahil/Swordigo/releases)

## Technical Specifications

| Parameter | Specification |
| :--- | :--- |
| Core Engine | Blender 5.0.1 Python API (`bpy`, `bmesh`, `mathutils`) |
| Render Engine | EEVEE Next (`BLENDER_EEVEE`) |
| Color Management | AgX (Base Contrast, sRGB View Transform) |
| Target Resolution | 1920x1080 (FHD 1080p) / 1280x720 (720p Preview) |
| Frame Rate | 24 FPS |
| Sequence Length | 2315 Frames (~96.45 seconds) |
| Total Scene Objects | 539 instanced meshes, empties, lights, and armatures |
| Audio Subsystem | Blender Video Sequence Editor (VSE) 4-channel sync |

---

## System Architecture

```mermaid
flowchart TD
    subgraph Assets ["Asset Pipeline"]
        A1["Modular KayKit 3D Models (FBX/glTF)"]
        A2["Skeletal Rigs & Actions (Hero & Knight)"]
        A3["Synchronized Audio Assets (WAV)"]
    end

    subgraph Core ["Procedural Director (scene_director.py)"]
        B1["Scene Reset & World Shader Setup"]
        B2["Procedural Map Construction (Town, Alley, Keep)"]
        B3["NLA Non-Linear Skeletal Blend Trees"]
        B4["Camera Kinematics (Bezier Follow Path)"]
        B5["Volumetric & Shadow Engine Configuration"]
        B6["VSE Multi-Track Audio Sync"]
    end

    subgraph Output ["Target Deliverables"]
        C1["Production Scene File (Swordigo_Stealth_Escape.blend)"]
        C2["Master Video Stream (H.264 / AAC 24 FPS MP4)"]
    end

    A1 --> B2
    A2 --> B3
    A3 --> B6
    B1 --> B2 --> B3 --> B4 --> B5 --> B6
    B6 --> C1
    C1 --> C2
```

---

## Timeline & Scene State Machine

The cutscene transitions through 5 narrative states, coordinating the Hero rogue's evasion path with the patrolling Knight guard's awareness cones and camera viewports.

```mermaid
sequenceDiagram
    autonumber
    participant Hero as Hero Rogue
    participant Knight as Patrol Knight
    participant Cam as TPP Camera System
    participant Audio as VSE Audio Engine

    Note over Hero,Audio: Phase 1: Infiltration & Cover (Frames 1 - 55)
    Hero->>Hero: Sneak toward Cover Crate 1 (-2.4, 0.6)
    Knight->>Knight: Patrol forward north along main cobblestone
    Cam->>Cam: TPP shoulder track behind Hero
    Audio->>Audio: Night ambience (0.28 vol) + BGM start

    Note over Hero,Audio: Phase 2: Guard Suspicion & Scan (Frames 56 - 140)
    Hero->>Hero: Low crouch hold behind Crate 1
    Knight->>Knight: 180-degree turn with torch sweep (-25 deg)
    Cam->>Cam: Pull back, frame Knight torch cone and Hero cover

    Note over Hero,Audio: Phase 3: Secondary Cover Dash (Frames 141 - 220)
    Knight->>Knight: Resume north patrol to Junction (0.0, 15.5)
    Hero->>Hero: Dash across street to Crate 2 (2.0, 6.2)
    Cam->>Cam: Dynamic low-angle tracking

    Note over Hero,Audio: Phase 4: Alley Infiltration (Frames 221 - 330)
    Knight->>Knight: Turn into west market alley (-15.0, 15.5)
    Hero->>Hero: Shadow approach to central junction (0.0, 15.5)
    Cam->>Cam: Dolly forward along alley axis

    Note over Hero,Audio: Phase 5: Castle Approach & Portal Climax (Frames 331 - 2315)
    Hero->>Hero: Advance across red royal carpet to Portal
    Cam->>Cam: Rise to (0.0, 67.5, 4.10) locked-off terminal overview
    Audio->>Audio: Torch roar fade (f1200-1420), Portal sfx hit (f2122)
    Hero->>Hero: Step through dimensional vortex (f2241 drop)
```

### Detailed Sequence Progression

| Frame Range | Phase | Hero Trajectory | Knight Behavior | Audio Triggers |
| :--- | :--- | :--- | :--- | :--- |
| 1 - 55 | Approach & Cover 1 | Enters street, sneaks to `(-2.4, 0.6, 0.0)` | Patrols north toward alley midpoint | Night Ambience & BGM stem active |
| 56 - 140 | Guard Doubt Scan | Grounded crouch hold behind Crate 1 | Suspicious turnaround and torch search | Tension sustain |
| 141 - 220 | Cover 2 Transition | Sprint to east crate cluster `(2.0, 6.2, 0.0)` | Reaches northern intersection | Locomotion audio sync |
| 221 - 330 | Junction Bypass | Stealth glide to junction center | Turns west away from main avenue | Ambience level attenuation |
| 331 - 1200 | Avenue Approach | Advances north across grand cobblestone | Out of line-of-sight | Castle torch ambiance entry |
| 1201 - 2121 | Castle Keep Hallway | Ascends royal carpet toward gate | Cleared perimeter | Torch volume peaks at 0.88 |
| 2122 - 2315 | Dimensional Portal | Steps into active portal at frame 2241 | Cleared perimeter | Portal SFX climax drop, clean fadeout |

---

## Graphic Rendering & Shading Architecture

To achieve crisp edge definition and avoid artifacting in Blender 5.0 EEVEE Next, the engine enforces strict shadow resolution, ray clamping, and surface normal bias.

| Subsystem | Configuration Property | Value | Technical Rationale |
| :--- | :--- | :--- | :--- |
| GI & Occlusion | Fast GI Engine | `AMBIENT_OCCLUSION_ONLY` | Prevents red/orange specular firefly noise on carpet |
| Clamping | Indirect Clamping / Glossy Clamping | `2.0` / `2.0` | Eliminates high-energy fireflies around torchlights |
| Shadow Engine | Pool Size / Shadow Ray Count | `1024` / `4` | Delivers sharp, jitter-free shadow casting |
| Shadow Engine | Shadow Step Count | `16` | Ensures smooth penumbra transitions |
| Shadow Engine | Resolution Scale | `2.0` | Eliminates blocky shadow map artifacts |
| Mesh Normal Bias | `shadow_terminator_shading_offset` | `0.15` | Mitigates polygonal shadow stepping on low-poly meshes |
| Mesh Normal Bias | `shadow_terminator_normal_offset` | `0.15` | Preserves smooth lighting across organic character curves |
| World Lighting | Midnight Sky Shader | Matte Deep Blue (`0.005`) | Eliminates washed-out default background sky |
| Moonlight | Sun Light Cascade Limit | `65.0m` | Tightens cascade distribution across the visible alley |

---

## Audio Subsystem Synchronization

The cutscene utilizes a 4-channel timeline managed through Blender's Video Sequence Editor (`sequence_editor`):

```mermaid
gantt
    title VSE Multi-Channel Audio Timeline (Frames)
    dateFormat X
    axisFormat %s

    section Ch 1 Ambience
    Medieval Night Ambience (0.28) :active, amb, 0, 1500

    section Ch 2 BGM
    Main BGM Synced Track (0.88) :crit, bgm, 0, 2315

    section Ch 3 Torches
    Hallway Flame Crackle (0.88) :active, fire, 1200, 2241

    section Ch 4 Portal SFX
    Vortex Climax SFX (1.20) :crit, portal, 2122, 2246
```

| Channel | Identifier | Source File | Frame Range | Target Volume | Fade Envelope |
| :---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `Ambience_Night` | `audio/medieval_night_ambience.wav` | 0 - 1500 | 0.28 | Holds to f1350, fades to 0.0 at f1500 |
| 2 | `BGM_Main` | `audio/bgm_synced.wav` | 0 - 2315 | 0.88 | Steady rhythm; crescendo at f2241 |
| 3 | `Fire_Entrance` | `audio/fire_sound.wav` | 1200 - 2241 | 0.88 | In at f1200, peak f1420-1850, out f2241 |
| 4 | `Portal_Magic_SFX`| `audio/portal_sfx_synced.wav` | 2122 - 2246 | 1.20 | Keyed f2122, holds to f2241, sharp cutoff |

---

## Repository Structure

```
Swordigo/
├── .gitignore                          # Blender, Python, render, and system ignores
├── README.md                           # System documentation and specification
├── Swordigo_Stealth_Escape.blend       # Master Blender 5.0 production scene
├── scene_director.py                   # Master script: scene, animations, cameras, lighting
├── build_fcg_scene.py                  # Core map assembly utility
├── render_video.py                     # Full sequence video render pipeline (EEVEE Next)
├── render_preview_clip.py              # Frame-bounded preview render script
├── test_alignment.py                   # Scene inspection and spatial alignment verification
├── test_camera_track.py                # Camera tracking verification script
├── test_tpp.py                         # Viewport and perspective projection test harness
├── test_true_rigs.py                   # Skeletal bone mapping and armature verification
│
├── assets/                             # 3D assets, environment kits, character meshes
│   ├── characters/                     # Hero rogue and guard knight skeletal models
│   ├── dungeon_props/                  # Torches, braziers, and interactive props
│   └── medieval_env/                   # KayKit medieval structures, walls, cobblestone
│
├── audio/                              # Master synchronized audio assets
│   ├── bgm_synced.wav                  # Synchronized master musical score
│   ├── fire_sound.wav                  # Torchlight flame audio loop
│   ├── medieval_night_ambience.wav     # Outdoor ambient night wind and crickets
│   └── portal_sfx_synced.wav           # Climax portal activation and vortex sound
│
└── render_tools/                       # Animation debugging and scene inspection utilities
    ├── animate_3crates_patrol.py       # Cover animation sequence debugger
    ├── configure_render.py             # Render output parameters configuration
    ├── inspect_angles.py               # Joint angle and bone orientation validator
    ├── inspect_curve.py                # Bezier animation curve analyzer
    ├── inspect_guard_anim.py           # Guard patrol loop analyzer
    ├── inspect_knight.py               # Guard rig state inspector
    ├── render_lookback_sequence.py     # Frame slice verification renderer
    ├── retime_hero_cam.py              # Camera trajectory retiming tool
    ├── setup_close_portal.py           # Portal animation curve setup
    ├── setup_guard_keyframes.py        # Guard keyframe automation utility
    ├── test_guard_crate2_look.py       # Line-of-sight calculation test
    └── test_render_380.py              # Checkpoint frame test runner
```

---

## Execution Guide

All execution steps run headlessly or interactively using the Blender executable.

### 1. Procedural Scene Generation
Regenerate the entire 3D scene, objects, lighting, cameras, and audio strips from source:

```bash
blender -b --python scene_director.py
```

### 2. Single-Frame Verification Render
Render a diagnostic frame to verify lighting, camera framing, and terminator bias:

```bash
blender -b Swordigo_Stealth_Escape.blend -f 2241 -o //render_output/frame_####
```

### 3. Master Cutscene Video Render
Render the full 2315-frame animation sequence directly to MP4:

```bash
blender -b Swordigo_Stealth_Escape.blend --python render_video.py
```
