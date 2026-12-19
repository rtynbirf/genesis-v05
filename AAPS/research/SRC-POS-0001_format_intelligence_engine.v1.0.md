# SRC-POS-0001 — Format Intelligence Engine (FIE) v1.0

**Source:** `ПРОИЗВОДСТВО.txt`, stage 1, line 22  
**Exact source wording:** «Определение типа произведения: полнометражный мультфильм, короткометражка, сериал, эпизод, образовательное видео, рекламный ролик или иной формат.»  
**Engine:** `DEV-FIE-001`  
**Status:** Implemented candidate; CI and production integration pending. The source position remains `UNASSESSED` until evidence and integration gates pass.

## 1. Scope boundary

This engine handles only the work-form decision in source position 1. It must not silently decide:
- purpose (position 2);
- audience (3), age group (4), viewing platform (5), distribution format (6);
- genre/subgenre (7–8), artistic concept (9), emotional impact (10);
- educational/entertainment/information priority (11);
- duration (12), episode/season count (13), technical specification (14);
- production method (15).

These may be unresolved constraints or handoffs. They are not inferred as approved decisions by FIE.

## 2. Research: practices worth learning from

### A. Story-native format selection
Animation development practice asks which format fits the idea, its narrative complexity, the number of characters and threads, and what animation uniquely contributes. A short has limited room for extensive setup and many narrative threads; a feature can support a larger arc; a series needs a repeatable story engine or serial progression. This is a useful diagnostic, not a rigid duration formula.  
Reference: *Animation from Concept to Production* (Focal Press/Routledge preview), https://api.pageplace.de/preview/DT0400.9781351701952_A31873884/preview-9781351701952_A31873884.pdf

### B. Audience pathway and commissioning reality
Screen Australia recommends identifying audience connection and likely pathways early, and asks whether episode length and structure support actual audience behaviour. We borrow the principle that format should be tested against a credible audience pathway, but audience definition and platform selection remain separate source positions.  
References: https://www.screenaustralia.gov.au/getting-started-in-the-screen-industry/find-your-audience/ and https://www.screenaustralia.gov.au/getmedia/ad36c02b-4fb7-497a-bcc0-758a33ad0705/Pathway-to-Audience-Guide.pdf

### C. Rights, business and feasibility as constraints
WIPO's audiovisual development guide connects concept definition to viability, rights, resources, budget, schedule and distribution planning. We borrow multi-dimensional feasibility and explicit constraint tracking; we do not let financial feasibility automatically override artistic intent.  
Reference: https://www.wipo.int/web-publications/development-and-pitching-of-audiovisual-projects/en/essential-planning-and-producing-checklist.html

### D. Delivery/accessibility resources are part of the production design
W3C's Media Accessibility User Requirements highlights the cost and error risk of late translation between production and delivery formats, and recommends clear declared formats and associating alternative resources with media. We borrow the principle of keeping the work-form decision compatible with future asset and accessibility handoffs. Delivery format itself remains position 6.  
Reference: https://www.w3.org/TR/media-accessibility-reqs/

### E. Episodic and serial forms are not interchangeable
Series development practice distinguishes episodic stories, serialized arcs, limited series and returning series. A series is not merely a feature cut into episodes; it may require a repeatable engine, while a serialized work requires cumulative continuity.  
Reference: EAVE Producers Workshop 2025 report, https://eave.org/eave_documents/Report_PW1_2025.pdf

## 3. Critical synthesis

A flat mutually-exclusive dropdown is insufficient:
- “Episode” is a unit that can belong to a series; it is not always a competing top-level format.
- “Educational” describes a content mode/purpose, not necessarily a work form; an educational work can also be a short, feature, series or episode.
- “Advertising” is a commissioning/content role and can have multiple shapes.
- “Other” must remain open to genuinely new forms, including interactive, immersive, participatory, live, modular or hybrid work.
- Choosing one format too early can suppress a stronger alternative.
- Choosing “all formats” without a lead hypothesis can create uncontrolled scope and multiply costs.

## 4. Emergent GENESIS solution

FIE uses a multi-axis representation:
1. source label (preserves the original list's vocabulary);
2. work form (standalone longform, standalone shortform, serial work, episode unit, video asset, campaign asset, other);
3. narrative structure (self-contained, episodic, serialized, modular, non-narrative, unknown);
4. content modes (narrative, educational, informational, promotional, experimental, mixed);
5. evidence state (observed, sourced, hypothesis, unknown);
6. decision state (explore, provisional, approved, rejected, deferred).

The engine generates and validates multiple hypotheses. It does not choose a winner. It preserves rationale, assumptions, evidence references, parent-work relations and unresolved questions. Human approval is required for a binding decision.

## 5. Algorithm

1. Preserve exact source position and wording.
2. Read available project intent and artifacts without treating missing data as negative evidence.
3. Generate at least two materially distinct candidate work-form hypotheses when the evidence permits; otherwise record one hypothesis and the missing evidence.
4. Represent each candidate across the orthogonal axes above.
5. Test story-form fit: self-contained arc, repeatable engine, serial progression, modularity, or non-narrative structure.
6. Test production feasibility as constraints: available capability, asset reuse, rights, budget/schedule evidence, technical risk and reversibility.
7. Test future audience and delivery compatibility as unresolved handoffs, not decisions belonging to positions 3–6.
8. Compare candidates on artistic fit, expressive potential, feasibility, audience-pathway evidence, accessibility/resource implications, uncertainty and reversibility.
9. Keep Pareto-relevant alternatives; do not collapse incomparable values into one opaque score.
10. Record what evidence would change the recommendation.
11. Return explore/provisional/approval-ready status and require human authorization for approval.
12. Reopen the decision when purpose, audience, platform, distribution, duration, episode count, technical specification or production method is clarified.

## 6. Implementation

Code: `GENESIS/wtie/format_intelligence_engine.py`  
Tests: `GENESIS/wtie/test_format_intelligence_engine.py`

The validator enforces taxonomy, provenance, hypothesis rationale, duplicate-ID checks, episode-parent warnings, content-mode consistency and scope boundaries. It explicitly returns `automatic_winner: null`.

## 7. Acceptance gates

- [x] Exact source wording and traceability preserved.
- [x] Research synthesis and source references documented.
- [x] Critical analysis separates work form from purpose, audience, platform, distribution and technical/production choices.
- [x] Candidate engine and regression tests authored.
- [ ] Execute tests in repository CI and record exact run/commit.
- [ ] Integrate with GENESIS capability/artifact/evidence registries without creating duplicate cycles.
- [ ] Run a real project case and compare at least two candidate work forms.
- [ ] Record authorized decision or explicit deferral with evidence.

**No completion claim:** position 1 remains open until the unchecked gates pass.
