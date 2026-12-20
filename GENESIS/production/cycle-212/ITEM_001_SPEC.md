# GEN-PROD-001 — Определение типа произведения

**Исходный пункт 1 (формулировка неизменна):** «Определение типа произведения: полнометражный мультфильм, короткометражка, сериал, эпизод, образовательное видео, рекламный ролик или иной формат».

## Цель и результат
Определить тип производственной единицы, не смешивая родительский проект/сериал с отдельным эпизодом. Выход — `Work Type Decision Record` со статусом `NEEDS_INPUT`, `NEEDS_REVIEW`, `READY_FOR_APPROVAL` или `LOCKED`.

## Триггер и профиль
Запускается при регистрации нового проекта, серии или самостоятельного произведения, а также при создании дочернего эпизода. Применимо к CORE/STANDARD/FULL. Приоритет: MUST. Владелец исполнения: WP01; INT владеет общей очередью и интеграцией; творческое утверждение — уполномоченный человек.

## Входной контракт
JSON object:
- `project_id` (non-empty string)
- `entity_scope`: `PROJECT | SERIES | EPISODE | STANDALONE`
- `work_type`: `FEATURE_ANIMATION | SHORT_ANIMATION | ANIMATED_SERIES | SERIES_EPISODE | EDUCATIONAL_VIDEO | COMMERCIAL | MUSIC_VIDEO | EXPLAINER | SOCIAL_VIDEO | OTHER`
- `production_medium`: `ANIMATION_2D | ANIMATION_3D | STOP_MOTION | LIVE_ACTION | MOTION_GRAPHICS | HYBRID | MIXED_MEDIA | UNDECIDED`
- `distribution`: one or more of `CINEMA | TV | YOUTUBE | STREAMING | SOCIAL | INTERNAL | FESTIVAL | MULTI_PLATFORM | UNDECIDED`
- `primary_purpose`, `duration_minutes`, `episode_count`, `season_count`, `is_episode`, `episodic`
- `episode_count_policy`: `FIXED | OPEN_ENDED | UNSPECIFIED`
- `series_id`, `episode_id`, `decision`

The parent series and child episode are separate invocations and separate records. `project_id` is preserved in every output. For a series-level record, the stable `series_id` defaults to its canonical `project_id`; a child episode must carry that same parent ID explicitly. `OPEN_ENDED` explicitly means no fixed episode total has been approved; it is not an error and does not permit the classifier to invent a count.

## Rules
1. Preserve an explicitly supplied `work_type`; never silently replace it with a heuristic.
2. Resolve `entity_scope` before purpose-based classification. `SERIES` resolves to `ANIMATED_SERIES`; `EPISODE` resolves to `SERIES_EPISODE`. Educational purpose does not collapse a series into a single educational video.
3. A series-level record has `is_episode=false`, `episodic=true`. A child episode has `is_episode=true`, `episodic=true`, and requires stable `series_id` and `episode_id`.
4. A series with `episode_count_policy=OPEN_ENDED` may have null episode/season totals. `FIXED` requires an explicit positive count. `UNSPECIFIED` remains `NEEDS_INPUT`; no count is fabricated.
5. Contradictory scope/type/episode flags produce `NEEDS_REVIEW`, not silent correction.
6. Production medium, distribution and duration are orthogonal profile fields. Their absence is reported in `open_profile_fields`; it does not invalidate a well-supported work-type decision.
7. `LOCKED` requires explicit `decision.status=APPROVED`, non-empty `approved_by`, and a timezone-aware, calendar-valid ISO timestamp. The record is an attestation, not a cryptographic signature.
8. Reclassification after lock requires a separately versioned change request and impact analysis; this classifier does not mutate downstream artifacts.

## Output
Typed `Work Type Decision Record`: item/version/status, scope, work type and label, medium/distribution, episodic flags, counts and count policy, parent/child IDs, duration, confidence, reasons, warnings, required followups, open profile fields, approval requirement and valid decision record only when locked.

## «А ПОЧЕМУ?» vertical-slice mapping
The repository contains a multi-episode educational animation project: series architecture, an episode map and separate episode records for EP001 and EP002 (with additional episode candidates in the map). The correct unit distinction is therefore:
- parent: `project_id=apo-chemu`, `entity_scope=SERIES`, candidate `work_type=ANIMATED_SERIES`, `series_id=apo-chemu`, `episode_count_policy=OPEN_ENDED`;
- child: `entity_scope=EPISODE`, `work_type=SERIES_EPISODE`, `series_id=apo-chemu`, `episode_id=apo-chemu-001` for EP001.

The project documents establish the multi-episode structure, but the inspected decision ledger does not contain a dedicated authorized work-type approval record. Accordingly the example output remains `READY_FOR_APPROVAL`; it is not `LOCKED`, `ACCEPTED`, or a human sign-off.

## Dependencies and lineage
Source item 1 from `SOURCE_ITEMS_001_1585.md`; project evidence references: `PRODUCTION_TZ_ADDENDUM_v1_1.md`, `GENESIS_SERIES_ARCHITECTURE_v1.md`, `EPISODE_MAP_v1.csv`, and `episodes/apo-chemu-001.json` / `episodes/apo-chemu-002.json`. The classifier itself performs no network access and does not authenticate external research.

## Failure, recovery and idempotency
Invalid JSON shape, unknown enums, invalid booleans, non-positive or non-integral counts and invalid distribution values fail closed with `ValueError`/CLI exit 1. Missing parent/child IDs or fixed count produce `NEEDS_INPUT`; contradictions and invalid approval records produce `NEEDS_REVIEW`. Identical input yields identical output. No side effects occur except optional CLI output writing.

## Acceptance tests
Success: series/episode separation, open-ended series, explicit type preservation, legacy standalone classification, valid human approval. Failure/boundary: missing IDs, fixed/unspecified count, contradictory flags/scope/type, unknown enums, invalid numeric/boolean/distribution values, impossible approval dates, absent approver, malformed input. All tests must pass on the exact PR HEAD; CI and independent QA remain separate gates.
