# Contributing to Swordigo

Contributions to enhance the 3D scene, optimize procedural generation scripts, or refine camera and animation curves are welcome.

## Development Workflow

1. **Fork and Clone:**
   ```bash
   git clone https://github.com/<your-username>/Swordigo.git
   cd Swordigo
   ```

2. **Branch Naming:**
   - Feature: `feature/camera-smoothing`
   - Optimization: `perf/eevee-samples`
   - Bug fix: `fix/guard-turn-interpolation`

3. **Blender Environment Requirements:**
   - Blender 5.0.0 or higher.
   - Run verification via headless command line:
     ```bash
     blender -b Swordigo_Stealth_Escape.blend -f 1 -o //render_output/test_frame
     ```

4. **Code Quality Guidelines:**
   - Keep scripts modular and compatible with Blender's embedded Python interpreter.
   - Do not commit render output folders (`frames/`, `render_output/`) or large video files.
   - All assets must be referenced with relative paths (`//audio/`, `//assets/`).

5. **Submitting Pull Requests:**
   - Describe what problem the PR solves.
   - Include before/after details or a test frame number if visual changes were made.
