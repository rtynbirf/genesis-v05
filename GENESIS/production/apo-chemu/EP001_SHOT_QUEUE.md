# EP001 shot-level production adapter

The studio engine now consumes the actual canonical EP001 shotlist rather than a generic example.

- Source of truth: `PILOT_001_STORYBOARD_SHOTLIST.md`.
- Stable IDs: `EP001-S01` … `EP001-S35`.
- Frame rate: 25 fps; timeline: 6,500 frames / 260 seconds.
- Every shot carries scene, time range, framing, action, dialogue, SFX, wardrobe and direction notes.
- `build_ep001_shot_queue.py --check` validates contiguous timing and exact coverage.
- `build_ep001_shot_queue.py --render` invokes the existing canonical renderer once per shot and writes independent shot files plus a manifest.

This is an executable shot queue, not a claim that the 35 shots have been newly rendered. Render execution requires the repository's Python/Pillow/NumPy/FFmpeg production environment. Human visual and editorial approval remains a separate gate.
