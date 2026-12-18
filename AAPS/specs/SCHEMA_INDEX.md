# AAPS Visual Contour — Schema Index

| Schema | Cycle | Purpose |
|--------|-------|--------|
| cycle_contract.schema.json | all | Base machine contract |
| I74_character_identity.schema.json | I74 | Character Identity Package |
| I75_style_identity.schema.json | I75 | Style Identity Package |
| C12_composition_blueprint.schema.json | C12 | Composition Blueprint |
| C13_camera_package.schema.json | C13 | Camera Package |
| C14_animatic_package.schema.json | C14 | Storyboard/Animatic Package |
| C16_generation_record.schema.json | C16 | Generation Record + identity/style checks |
| C17_visual_bible.schema.json | C17 | Visual Bible (deps + asset statuses) |
| F28_layout_scene.schema.json | F28 | Layout Scene Package |
| handoff_package.schema.json | all | Cross-cycle handoff |

Validate: `python3 AAPS/specs/validate_schemas.py`
