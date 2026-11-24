# FCG Project Guide: 3D Stealth Escape (Swordigo Inspired)

## 1. Project Overview
- **Title:** 3D Stealth Escape Cutscene
- **Subject:** Fundamentals of Computer Graphics (FCG)
- **Concept:** A low-poly 3D town scene inspired by *Swordigo*. The protagonist is viewed from a Third-Person Perspective (TPP) camera. The character sneaks past a patrolling guard, takes cover behind environment obstacles, avoids the guard's field-of-view (detection cone), and safely escapes through the town gates.

---

## 2. Core Computer Graphics (FCG) Concepts Demonstrated
1. **Geometric Modeling & Meshes:** Low-poly town assets (buildings, barrels, cobblestone ground, gates, character models).
2. **Transformations & Hierarchies:**
   - Translation, rotation, and scaling in 3D Euclidean space.
   - Parent-child object hierarchies (e.g., TPP Camera parented/tracked to player, weapon attached to character hand).
3. **Lighting & Shading:**
   - Directional light (moonlight/sunlight), point lights (torches/lanterns with attenuation).
   - Guard detection cone (spotlight / volumetric cone representing line of sight).
4. **Keyframe Animation & Interpolation:**
   - Linear and Bezier curve interpolation for player sneaking, guard patrol path, and camera transitions.
5. **Camera Projection & Viewport:**
   - Perspective projection matrix, Depth of Field (DoF), and dynamic TPP follow-cam angles.

---

## 3. Scene Breakdown & Storyboard
1. **Scene 01: Setup & Overview (Frames 1–60):** Establishing shot of the quiet town square.
2. **Scene 02: Guard Patrol (Frames 61–150):** Guard walks a repeating route with a visible detection spotlight / line of sight.
3. **Scene 03: The Sneak (Frames 151–240):** Player moves between cover (behind barrels / low walls) as the guard turns away.
4. **Scene 04: The Close Call (Frames 241–320):** Guard pauses and turns; player freezes in the blind spot.
5. **Scene 05: The Escape (Frames 321–400):** Player dashes through the town gate. Camera sweeps upward for the victory finish.

---

## 4. Technical Architecture (Blender Implementation)
- **Renderer:** EEVEE (fast, real-time lighting and volumetric cones) or Cycles.
- **Scripting:** Pure Python script (`bpy`) to procedurally generate the scene, materials, lighting, and keyframe animations automatically.

---

<!-- 
NOTE FOR COMPILER DESIGN (NEXT MONTH):
- Every player movement is represented as a sequence of translation/rotation keyframes.
- In the next phase, these static keyframe arrays will be replaced by bytecode/AST outputs from our custom DSL compiler!
-->
