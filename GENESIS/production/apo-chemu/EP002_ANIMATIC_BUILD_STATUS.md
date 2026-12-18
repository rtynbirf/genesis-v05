# EP002 animatic build status — 2026-12-18

## Executable timeline contract

`EP002_ANIMATIC_TIMELINE.json` formalizes the locked storyboard timing:
- 8 scenes, 0–230 s (3:50);
- separate series mark, 230–260 s (0:30);
- 260 s total (4:20), 1280×720, 24 fps;
- 30 recorded voice clips mapped to their screenplay scenes.

The visual-beat slots in the JSON are editorial planning slots, **not an approved shot breakdown**. The storyboard remains the authority for framing and continuity.

## Asset audit

The repository contains all 30 EP002 dialogue WAV files under `assets/audio/ep002/`, plus the episode's ambience/effects and the series jingle.

The repository tree currently contains no EP002 approved visual-shot assets. The validator therefore reports the visual stage as blocked and refuses to authorize an animatic render. It does not generate placeholder frames, reuse EP001 images, or pretend that a finished video exists.

## Run locally / CI

```bash
cd GENESIS/production/apo-chemu/tools
PYTHONPATH=. python3 -m unittest discover -s ../tests -p 'test_ep002_animatic_validator.py' -v
python3 ep002_animatic_validator.py \
  --root .. \
  --report /tmp/ep002-animatic-validation.json
```

A valid timeline and present audio can pass the code-validation step while the JSON report still marks `render_authorized=false`. Missing approved visuals are production blockers, not software test failures.

## Next production inputs

1. Approved shot breakdown derived from the eight storyboard scenes.
2. Approved visual assets for each beat/shot, including continuity and 9:16 safe-area review.
3. Approved sound mix and editorial sign-off.

Only after these inputs exist can the build step create and FFprobe-check a real MP4. No duration is inferred from dialogue count or arbitrary scene averages.
