# EP002 Production Reality Audit — Industry Benchmark

**Scope:** «А ПОЧЕМУ? — Почему мыльный пузырь переливается цветами?»  
**Audit status:** evidence-based gap analysis; not a claim that production assets exist.  
**Decision:** stop creating planning-only PRs as a proxy for episode progress. The next accepted milestone is a playable animatic assembled from actual boards and audio.

## 1. Executive finding

The previous EP002 deliverable is a **26-beat written shot outline**. It is not:
- 26 storyboard images/panels;
- a timed animatic movie;
- a shot/asset package;
- an animation pass;
- a rendered episode.

The 04:20 value is a target duration assigned as 26 × 10 seconds. It has not been validated against recorded dialogue, performance, pauses, music or story rhythm. The shot descriptions are not evidence of finished frames. The earlier claim that PR #77 was isolated from Pentad state was incorrect: its diff included `dm/ledger.jsonl` and `dm/state.json`. PR #77 has therefore been closed and must not be merged.

## 2. Benchmark: real production practice

| Practice | Public production reference | What it means for EP002 |
|---|---|---|
| Editorial is the source of truth throughout production; shot timing flows from the edit; published previews return to the edit for review | Blender Studio, Workflow: https://studio.blender.org/tools/pipeline/workflow | One canonical timeline, not a markdown duration table. Every shot has an ID, frame range, audio and current approved preview. |
| Animatic is a movie made from storyboard panels, dialogue/sound, timing and camera moves; it tests rhythm before expensive production | Toon Boom, Animatic: https://learn.toonboom.com/modules/the-animation-pipeline/topic/what-comes-next and https://helpcentre.toonboom.com/hc/en-ca/articles/57086299380371-About-the-Animation-Pipeline | Produce an actual MP4 early. Do not proceed to polished animation while story timing and clarity are unknown. |
| Iterative editorial loop: publish a preview, review centrally, adjust shot timing, pull the new publish back into the edit | Blender Studio: https://studio.blender.org/tools/pipeline/workflow | Each review round must create a visible versioned artifact and actionable notes. |
| Animation proceeds through briefing, scene setup, blocking, asset updates, polish and delivery; blocking is reviewed before polish | Blender Studio, Animation: https://studio.blender.org/tools/artist-guide/shot-production/animation | Animate rough poses and readable actions first. Polish only after performance approval. |
| Large productions separate story/front-end, core assets, performance/editorial, lighting, imaging and pipeline; tools serve artists and production flow | Netflix Animation Technology: https://www.prod.netflixanimation.com/technology | A solo/small-team production still needs explicit ownership and handoff, even when one person performs several roles. |
| Reusable assets and a linked edit/shot structure reduce repeated setup and drift | Blender Studio, Design Principles: https://studio.blender.org/tools/overview/design-principles | Reuse approved character rigs, sets, props and shot templates; do not generate unrelated one-off visuals. |

## 3. Honest scorecard: current EP002 package

| Production requirement | Current evidence | Status |
|---|---|---|
| Episode story/script locked | Not verified by this package | UNKNOWN |
| Approved character model sheets / visual bible | Referenced but not attached to the package | BLOCKED / verify source |
| Storyboard panels | Text-only shot descriptions | NOT DONE |
| Recorded dialogue placed on timeline | No synchronized audio timeline in package | NOT DONE |
| Animatic with actual images, camera moves and sound | No playable MP4 or editable timeline produced | NOT DONE |
| Shot IDs, frame ranges, task ownership, dependencies | Only numbered beats and assumed 10-second durations | PARTIAL |
| Blocking animation | No animated shot previews | NOT DONE |
| Final animation, lighting, compositing | No renders | NOT DONE |
| Sound mix, subtitles, final master | No final deliverables | NOT DONE |
| Review/approval trail | No visual review round evidenced | NOT DONE |

## 4. Correct production workflow for EP002

### Gate 0 — Source lock
Collect and verify: final script, approved character sheets/turnarounds, environment and prop references, recorded dialogue takes, music/SFX, target frame rate and delivery specs. Every input gets a path, version and owner. Missing inputs remain explicit blockers.

### Gate 1 — Storyboard (actual images)
Create storyboard panels for every editorial beat, with shot ID, composition, character posing, action, dialogue cue, camera instruction and continuity note. Use approved model sheets. Thumbnails are acceptable; text-only shot descriptions are not.

### Gate 2 — Animatic (first playable film)
Assemble actual panels with recorded dialogue, scratch SFX/music, holds, transitions and simple camera moves. Export a playable review MP4 and retain an editable timeline. Timing comes from dialogue/performance and story rhythm—not equal ten-second slots. Review for clarity, pace, emotional beats, visual continuity and runtime. Revise until approved.

### Gate 3 — Layout and blocking
Convert approved animatic shots into scene layouts. Place cameras, sets, characters and props. Animate rough key poses/blocking only. Publish playblasts per shot and review in sequence.

### Gate 4 — Animation polish
After blocking approval, refine acting, facial animation, hands, contacts, arcs, secondary motion and lip sync. Check continuity across cuts.

### Gate 5 — Lighting, FX, compositing
Use approved look-dev and reusable scene assets. Validate bubble transparency and thin-film interference consistently across shots. Publish low-cost previews before final rendering.

### Gate 6 — Sound and final editorial
Lock dialogue edit, sound design, music, mix, subtitles, color and final cut. Deliver a master plus separate audio stems and project/source files.

## 5. Immediate execution order

1. **Do not create more planning documents** unless they unblock a named production task.
2. Build an asset manifest from files that actually exist in the repository. No assumed voice takes, rigs, sheets or stems.
3. Produce the storyboard images from the approved visual source. Mark any exploratory image as PROPOSED.
4. Assemble the first animatic MP4 from real storyboard images and available audio. Use slates only where a source is genuinely missing.
5. Review the MP4; capture timestamped notes; revise the edit.
6. Only after animatic approval, begin layout/blocking.

## 6. Definition of done for the next milestone

**EP002 Animatic v001 is DONE only when all are true:**
- A playable MP4 exists in the production artifact location.
- The MP4 contains actual storyboard images for the full episode, not a text slate for every shot.
- Dialogue/scratch audio is synchronized and audible.
- Runtime is measured from the exported file, not inferred from a table.
- An editable project/timeline and source panel references are preserved.
- Every panel maps to a shot ID and approved visual reference or is clearly flagged as a temporary placeholder.
- A human review pass records timestamped changes and a decision.

## 7. Repository safety

- Never include `dm/ledger.jsonl` or `dm/state.json` in an ordinary production PR.
- Never rewrite append-only Pentad history.
- Keep generated artwork, MP4s and large binary assets in the designated asset/artifact storage; Git should contain manifests, source text and lightweight review metadata unless the repository explicitly defines otherwise.
- PR #77 was closed because its diff included the two protected Pentad state paths. No merge is authorized by this audit.

## 8. Sources

- Blender Studio — Design Principles: https://studio.blender.org/tools/overview/design-principles
- Blender Studio — Workflow: https://studio.blender.org/tools/pipeline/workflow
- Blender Studio — Animation: https://studio.blender.org/tools/artist-guide/shot-production/animation
- Toon Boom — Animatic: https://learn.toonboom.com/modules/the-animation-pipeline/topic/what-comes-next
- Toon Boom — Animation Pipeline: https://helpcentre.toonboom.com/hc/en-ca/articles/57086299380371-About-the-Animation-Pipeline
- Netflix Animation — Technology and Pipeline: https://www.prod.netflixanimation.com/technology
