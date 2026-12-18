# GENESIS — Work Type Intelligence Engine (WTIE) v1.0

- **Source position:** Part I → Stage 1 → Item 1 (original list, item 1)
- **Source wording:** “Определение типа произведения: полнометражный мультфильм, короткометражка, сериал, эпизод, образовательное видео, рекламный ролик или иной формат.”
- **Stable ID:** `DEV-WTIE-001`
- **Status:** `IMPLEMENTED; CURRENT PR ACCEPTANCE PENDING`
- **Decision mode:** automated classification proposal + human approval
- **Purpose:** classify the work and derive the correct production structure without conflating work format, purpose, narrative structure, medium, deliverables, or distribution.

## 1. Problem statement

The source list mixes distinct dimensions:
- work form (feature, short, series, special, standalone);
- a unit within a larger work (episode);
- purpose (educational, advertising, entertainment);
- potentially derived deliverables (trailer, promo, cut-down).

A single-choice field is therefore insufficient. One work may be an educational animated series whose individual episodes are short-form 3D animation and whose release package includes trailers and vertical edits.

The engine must preserve these distinctions and avoid inventing unknown values.

## 2. Research signals and adopted principles

Research references:
- Toei Animation, *PERO'S REPORT 2021*, animation planning and production process: the project proposal establishes theme, aim, overall structure, characters, items and settings.
- Animation World Network, “In The Beginning…” (2024): animated feature and series pre-production includes concept, script, art direction, storyboarding, design, casting, sound and animatics; workflow varies with project, budget and studio.
- Kitsu documentation, *Production Structure*: production hierarchy supports production → episode/sequence/shot and assets; episode is optional for feature-style work.
- Screen Ireland / Animation Ireland, *Animation & Visual Storytelling Competency Framework*: series-level creative vision, episode outlines, story bibles, character arcs, scripts and delivery coordination.
- Cartoon Forum 2025 press kit: format and episode duration patterns are market signals, not rules for selecting an individual project's format.
- AWN, *Inspired 3D Short Film Production — Production Planning*: development, pre-production, shot production and post-production are distinct planning layers.

Adopted principles:
1. Classify on independent axes, not one mutually exclusive list.
2. Keep the work's identity separate from its purpose, medium, delivery platform and derivative materials.
3. Build only the hierarchy applicable to the selected form.
4. Derive downstream production requirements from the classification.
5. Preserve confidence, evidence, unknowns, conflicts and decision history.
6. Reclassification triggers impact analysis; it must not silently overwrite approved work.

## 3. Classification dimensions

### A. Work form
- `FEATURE`
- `SHORT_FILM`
- `SERIES`
- `SPECIAL`
- `STANDALONE_VIDEO`
- `ANTHOLOGY`
- `INTERACTIVE_WORK`
- `OTHER`
- `UNKNOWN`

### B. Purpose
- `ENTERTAINMENT`
- `EDUCATION`
- `EDUTAINMENT`
- `DOCUMENTARY`
- `ADVERTISING`
- `INFORMATIONAL`
- `ARTISTIC`
- `EXPERIMENTAL`
- `OTHER`
- `UNKNOWN`

Purpose is multi-label where necessary; e.g. education + entertainment.

### C. Narrative organization
- `LINEAR`
- `EPISODIC`
- `SERIALIZED`
- `ANTHOLOGICAL`
- `NONLINEAR`
- `NON_NARRATIVE`
- `HYBRID`
- `UNKNOWN`

### D. Production hierarchy
Applicable nodes only:
- `PROJECT`
- `SEASON`
- `EPISODE`
- `SPECIAL`
- `SEQUENCE`
- `SCENE`
- `SHOT`

For example, a feature may be Project → Sequence → Scene → Shot; a series may be Project → Season → Episode → Sequence → Scene → Shot. The model must not force seasons or episodes onto a standalone feature.

### E. Deliverable variants
- `MAIN_RELEASE`
- `TRAILER`
- `TEASER`
- `PROMO`
- `SHORT_CUT`
- `VERTICAL_CUT`
- `LOCALIZED_VERSION`
- `ACCESSIBILITY_VERSION`
- `OTHER`

A trailer or vertical cut is normally a deliverable derived from a work, not a new work form.

### F. Medium / production technique
- `2D`
- `3D`
- `STOP_MOTION`
- `TRADITIONAL_ANIMATION`
- `MOTION_GRAPHICS`
- `HYBRID_ANIMATION`
- `LIVE_ACTION_ANIMATION_MIX`
- `OTHER`
- `UNKNOWN`

### G. Distribution environment
- `CINEMA`
- `TELEVISION`
- `STREAMING`
- `WEB`
- `SOCIAL_MEDIA`
- `EDUCATIONAL_PLATFORM`
- `INTERACTIVE_PLATFORM`
- `INTERNAL`
- `OTHER`
- `UNKNOWN`

Distribution does not determine the work form. A series may be distributed on the web, television and streaming.

## 4. Algorithm

```python
def work_type_intelligence_engine(brief, evidence):
    normalized = normalize_brief(brief)

    profile = {
        "work_form": classify_work_form(normalized),
        "purpose": classify_purpose(normalized),
        "narrative": classify_narrative_organization(normalized),
        "hierarchy": infer_applicable_units(normalized),
        "deliverables": classify_deliverables(normalized),
        "medium": classify_medium_and_technique(normalized),
        "distribution": classify_distribution(normalized),
    }

    # Never turn missing information into a guessed value.
    profile = attach_confidence_and_evidence(profile, evidence)
    profile = mark_unknowns(profile)

    conflicts = validate_cross_dimension_consistency(profile)
    hierarchy = build_only_applicable_hierarchy(profile)

    production_branches = derive_production_branches(
        work_form=profile["work_form"],
        purpose=profile["purpose"],
        narrative=profile["narrative"],
        hierarchy=hierarchy,
        medium=profile["medium"],
        deliverables=profile["deliverables"],
        distribution=profile["distribution"],
    )

    requirements = derive_artifacts_and_gates(production_branches)
    risks = assess_classification_and_delivery_risks(profile, conflicts)

    status = (
        "NEEDS_HUMAN_REVIEW"
        if conflicts or has_critical_unknowns(profile)
        else "READY_FOR_APPROVAL"
    )

    return {
        "profile": profile,
        "hierarchy": hierarchy,
        "production_branches": production_branches,
        "required_artifacts": requirements,
        "conflicts": conflicts,
        "risks": risks,
        "status": status,
    }
```

## 5. Validation rules

1. `EPISODE` requires a parent episodic work or an explicitly declared anthology/collection context.
2. `SEASON` is applicable only when the project is organized into seasons.
3. `FEATURE` and `SHORT_FILM` are work forms; duration thresholds must be project/jurisdiction-specific configuration, not hard-coded universal assumptions.
4. `EDUCATION`, `ADVERTISING` and `ENTERTAINMENT` are purposes, not mutually exclusive work forms.
5. `2D`, `3D`, stop-motion and hybrid are medium/technique values, not work forms.
6. Cinema, television, streaming and web are distribution environments, not work forms.
7. Trailer, teaser, promo and localized/accessibility cuts are deliverables unless separately commissioned as independent works.
8. Any unknown critical field remains `UNKNOWN` and creates a review requirement; the engine must not guess.
9. Conflicting evidence creates a conflict record with source, timestamp, severity and resolution owner.
10. A change to an approved classification triggers impact analysis across hierarchy, assets, schedule, budget, staffing, technical pipeline and deliverables.

## 6. Derived production consequences

The classification drives, but does not itself execute, the following configuration:
- hierarchy template (feature vs episodic vs standalone);
- story/series bible requirements;
- episode and season tracking;
- asset reuse and continuity strategy;
- shot and sequence tracking;
- delivery variants and platform-specific QC;
- schedule, resource and budget model;
- required review gates and approval roles.

## 7. Required outputs

- `Work Type Profile`
- `Production Hierarchy`
- `Production Branch Matrix`
- `Deliverable Manifest`
- `Classification Evidence Record`
- `Classification Decision Record`
- `Impact Analysis Report` (on change)
- `Profile Validation Report`

Each record must have a stable ID, version, status, owner/approver, evidence references, timestamps and change history.

## 8. Acceptance criteria

- All seven dimensions are represented independently.
- Multiple purposes and techniques can be represented where justified.
- Inapplicable hierarchy nodes are omitted, not fabricated.
- Unknowns and confidence are explicit.
- Cross-dimension contradictions are detected.
- Deliverables are not misclassified as independent works by default.
- Classification generates a traceable production configuration.
- Reclassification produces an impact report and preserves prior approved versions.
- Human approval is required before the profile becomes the authoritative project classification.

## 9. GENESIS/AAPS integration contract

- **ID:** `DEV-WTIE-001`
- **Name:** Work Type Intelligence Engine
- **Category:** Project Intelligence / Project Initialization
- **Inputs:** project brief, known constraints, evidence and user decisions
- **Outputs:** approved Work Type Profile and derived production configuration
- **Consumers:** project charter, story development, production breakdown, scheduling, budgeting, asset strategy, pipeline setup and delivery planning
- **Mode:** automated proposal + human approval
- **Failure path:** unresolved critical unknown/conflict → `NEEDS_HUMAN_REVIEW`; do not launch dependent configuration
- **Change path:** new classification version + impact analysis; never overwrite history

## 10. Decision for current project

The project appears to be an educational animated series with episodic production, but this is a provisional classification to be confirmed against the authoritative project brief. The engine must not infer the final medium, episode duration, season count or distribution commitments from an individual episode or proof-of-motion alone.

## 11. Executable implementation

- Runtime module: `work_type_intelligence_engine.py` (repository root; Python standard library only).
- Acceptance tests: `test_wtie.py` (stdlib `unittest`).
- CI: `.github/workflows/genesis-v05-watch.yml` runs `python3 test_wtie.py` in addition to the existing GENESIS suite.
- API: `work_type_intelligence_engine(brief, evidence)`, `impact_analysis(previous, proposed)`, `approve_profile(proposal, approver, decision_id)`.
- Scope: deterministic classification from structured input. Natural-language extraction is intentionally not claimed as implemented; it must supply candidate fields and evidence to this engine.
- Safety: unresolved critical unknowns/conflicts block approval; approval returns a new immutable envelope and does not mutate the proposal; reclassification returns a before/after impact record.

## 12. Verification status

`HISTORICAL CI PASS` — the dedicated WTIE test step and existing GENESIS workflow completed on commit `b565089e5f2072fc323f5d2bb2adfb389b57949a` (workflow run 1240). This historical result does not validate later PR commits. Current PR #103 acceptance remains pending until all required checks complete on its exact HEAD. The active «А ПОЧЕМУ?» production validator re-runs WTIE against `WORK_TYPE_PROFILE.json`. The profile remains `PROPOSAL_NOT_APPROVED` until an authorized project decision is recorded. This is a real-project integration check, not a full end-to-end evaluation of format changes across a live production.
