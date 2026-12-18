# EP002 picture-and-sound assembly

## Build
`python3 tools/build_ep002_master.py`

The build produces `assets/release/ep002/ep002_master_16x9_v001.mp4`:
- 1280×720, H.264, 24 fps;
- exactly 260 seconds (4:20), verified with ffprobe;
- all 30 recorded EP002 dialogue takes in screenplay order;
- original EP002 shimmer, canopy ambience and flashlight SFX, plus series plup/Bip sounds and series jingle;
- nine timed scene sections, title slates, moving soap-bubble colour bands, animated thin-film wave model, and the approved canonical cast lineup artwork;
- AAC stereo output and machine-readable ffprobe/QC reports.

## Visual scope and honest status
This is the first assembled picture-and-sound cut, not the final character-animation master. The approved cast lineup is used as the character artwork plate; it is not misrepresented as independently rigged acting or lip-sync. Character expression/action sheets, shot-specific backgrounds, mouth animation and director/audio sign-off remain production tasks. Do not mark the episode released or approved based on a successful technical render alone.

## Automated acceptance
The CI build fails if any dialogue/SFX asset is missing, if FFmpeg/ffprobe cannot encode, or if the resulting file is not H.264 + AAC at 1280×720 with a duration within 0.15 seconds of 260 seconds. QC reports are emitted beside the master.
