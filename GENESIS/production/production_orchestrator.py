"""Executable dispatcher for the 71 sequential GENESIS production stages and WP17 cross-cutting systems."""
from __future__ import annotations
from importlib import import_module
from inspect import Parameter, signature
from typing import Any, Mapping

STAGE_MODULES = {
    1: "stage_01_project_charter",
    2: "stage_02_research_package",
    3: "stage_03_concept_package",
    4: "stage_04_story_package",
    5: "stage_05_script_package",
    6: "stage_06_production_breakdown",
    7: "stage_07_visual_direction",
    8: "stage_08_character_package",
    9: "stage_09_environment_package",
    10: "stage_10_style_package",
    11: "stage_11_composition_package",
    12: "stage_12_camera_package",
    13: "stage_13_storyboard_package",
    14: "stage_14_animatic_package",
    15: "stage_15_previs_package",
    16: "stage_16_voice_package",
    17: "stage_17_sound_foundation",
    18: "stage_18_asset_package",
    19: "stage_19_3d_modeling",
    20: "stage_20_2d_assets",
    21: "stage_21_geometry_readiness",
    22: "stage_22_material_shading",
    23: "stage_23_rigging",
    24: "stage_24_environment",
    25: "stage_25_animation_readiness",
    26: "stage_26_shot_assembly",
    27: "stage_27_layout",
    28: "stage_28_acting",
    29: "stage_29_blocking",
    30: "stage_30_character_animation",
    31: "stage_31_facial_lipsync",
    32: "stage_32_character_interaction",
    33: "stage_33_special_animation",
    34: "stage_34_secondary_animation",
    35: "stage_35_animation_polish",
    36: "stage_36_effects_simulation",
    37: "stage_37_lighting",
    38: "stage_38_render_preparation",
    39: "stage_39_final_render",
    40: "stage_40_compositing",
    41: "stage_41_image_postproduction",
    42: "stage_42_picture_editing",
    43: "stage_43_sound_effects",
    44: "stage_44_music",
    45: "stage_45_dialogue_master",
    46: "stage_46_audio_master",
    47: "stage_47_captions_titles_graphics",
    48: "stage_48_final_picture_audio_assembly",
    49: "stage_49_artistic_quality_control",
    50: "stage_50_picture_technical_qc",
    51: "stage_51_audio_technical_qc",
    52: "stage_52_automated_testing",
    53: "stage_53_continuity_consistency",
    54: "stage_54_audience_platform_compliance",
    55: "stage_55_defect_correction",
    56: "stage_56_final_acceptance",
    57: "stage_57_encoding_mastering",
    58: "stage_58_localization_adaptation",
    59: "stage_59_promotional_assets",
    60: "stage_60_publication_preparation",
    61: "stage_61_publication_distribution",
    62: "stage_62_monitoring_analytics",
    63: "stage_63_project_archiving",
    64: "stage_64_production_improvement",
    65: "stage_65_traditional_2d_animation",
    66: "stage_66_stop_motion_production",
    67: "stage_67_hybrid_animation",
    68: "stage_68_visual_effects_production",
    69: "stage_69_technical_production_support",
    70: "stage_70_production_management_communications",
    71: "stage_71_intellectual_property_legal_readiness",
}
CROSS_CUTTING_MODULE = "cross_cutting_production_systems"

def run_stage(stage_number: int, payload: Mapping[str, Any], **upstream: str) -> dict[str, Any]:
    """Validate and package one stage using its stage-specific implementation."""
    if stage_number not in STAGE_MODULES:
        raise ValueError(f"Unknown sequential production stage: {stage_number}")
    module = import_module(f"GENESIS.production.stages.{STAGE_MODULES[stage_number]}")
    builder = getattr(module, "build_package", None)
    if builder is None:
        builders = [getattr(module, name) for name in dir(module)
                    if name.startswith("build_") and callable(getattr(module, name))]
        if len(builders) != 1:
            raise TypeError(f"Stage {stage_number} must expose build_package or one unambiguous build_* function")
        builder = builders[0]
    params = signature(builder).parameters
    kwargs = dict(upstream)
    if "approvals" in params and "approvals" not in kwargs and "_approvals" in payload:
        kwargs["approvals"] = payload["_approvals"]
    accepted = {name for name, param in params.items()
                if name not in ("self",) and param.kind in (Parameter.POSITIONAL_OR_KEYWORD, Parameter.KEYWORD_ONLY)}
    unknown = sorted(set(kwargs) - accepted)
    if unknown and not any(param.kind == Parameter.VAR_KEYWORD for param in params.values()):
        raise TypeError(f"Stage {stage_number} received unsupported upstream fields: {unknown}")
    missing = [name for name, param in params.items()
               if name not in ("self",) and param.default is Parameter.empty
               and param.kind in (Parameter.POSITIONAL_OR_KEYWORD, Parameter.KEYWORD_ONLY)
               and name != next(iter(params), None) and name not in kwargs]
    if missing:
        raise ValueError(f"Stage {stage_number} requires explicit upstream evidence: {missing}")
    return builder(payload, **kwargs)

def run_cross_cutting_systems(payload: Mapping[str, Any], **upstream: str) -> dict[str, Any]:
    """Validate the lifecycle-wide WP17 systems; these are not a sequential stage."""
    module = import_module(f"GENESIS.production.stages.{CROSS_CUTTING_MODULE}")
    return module.build_package(payload, **upstream)

def run_pipeline(stage_payloads: Mapping[int, Mapping[str, Any]], *,
                 upstream_hashes: Mapping[int, Mapping[str, str]] | None = None,
                 cross_cutting_payload: Mapping[str, Any] | None = None,
                 cross_cutting_upstream: Mapping[str, str] | None = None) -> dict[str, Any]:
    """Execute supplied stage payloads in canonical order; missing stages are reported, never fabricated."""
    upstream_hashes = upstream_hashes or {}
    results = {}
    for number in sorted(stage_payloads):
        if number not in STAGE_MODULES:
            raise ValueError(f"Unknown sequential production stage: {number}")
        results[number] = run_stage(number, stage_payloads[number], **dict(upstream_hashes.get(number, {})))
    missing = sorted(set(STAGE_MODULES) - set(stage_payloads))
    cross_cutting = None
    if cross_cutting_payload is not None:
        cross_cutting = run_cross_cutting_systems(cross_cutting_payload, **dict(cross_cutting_upstream or {}))
    return {
        "pipeline_schema_version": "1.0.0",
        "stage_count": len(STAGE_MODULES),
        "executed_stages": sorted(results),
        "missing_stages": missing,
        "stage_results": results,
        "cross_cutting_systems": cross_cutting,
        "status": "NEEDS_INPUT" if missing or any(r["validation_issues"] for r in results.values()) or (cross_cutting and cross_cutting["validation_issues"]) else "READY_FOR_INTEGRATION"
    }
