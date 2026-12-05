---
title: GeoSearch-IR System Evaluation Analysis & Report Plan
status: done
updated: 2026-12-04
project: /Users/isaacsimms/Desktop/repos/MCS-UIUC/Text Information Systems - CS410/Programming/GeoSearch-IR-CS410
---

# GeoSearch-IR System Evaluation Analysis & Report Plan

## TL;DR

Execute a broad, system-level IR evaluation analysis of `GeoSearch-IR-CS410` covering strengths, persistent failure cases (backed by live `bm25_score` / `spatial_score` / `final_score` breakdowns), evaluation-methodology biases across both the `main` 4-method benchmark and Swarvanu's 3-profile harness (`food_profile_based_eval`), one focused read-only BM25 normalization experiment (`min-max` vs. `score / max_score`), and a capped 5–6 query live end-user walkthrough against Flask's `/api/search` endpoint. Package all verified findings—alongside concise supporting context from the completed data-cleaning commits—into a PR-ready team evaluation report at `GeoSearch-IR-CS410/docs/evaluation_analysis.md` committed directly onto the existing `isaac/data-cleaning-prep` branch, plus two separate presentation prep markdown docs in `MyDisk-GeoSearch-IR-CS410/docs/misc/`. The executing agent writes zero production code changes to `GeoSearch-IR-CS410` and stops before `git push` or PR creation so Isaac can review every artifact.

---

## Problem Statement

Isaac Simms (`isimms2`) owns evaluation data and results analysis for the CS 410 `GeoSearch-IR-CS410` term project (due **Thu Dec 10, 2026**; weekend tutorial recording Dec 5–6). In `GeoSearch-IR-CS410/README.md` (lines 40–44), his explicit team deliverables are:
1. Clean and prepare data for retrieval evaluation *(completed locally on `isaac/data-cleaning-prep` @ `a7f74f0`)*.
2. Assess and analyze evaluation results to identify strengths and failure cases *(not yet done)*.
3. Propose improvements based on the evaluation findings *(not yet backed by a unified report)*.

Current-state inventory and gaps:
- **`GeoSearch-IR-CS410/docs/` has no evaluation report** (only `images/` and `ui-redesign-prompt.md`). Documentation accounts for 20% and the tutorial presentation for 20% of the project grade (`grading_criteria.txt`).
- **Unexplained ranking behavior on `main` and after Tier 2 cleaning:**
  - On `main` (`cee61da`), `hybrid` (`MAP@10 = 0.7385`, `NDCG@10 = 0.8347`) trails `radius_bm25` (`MAP@10 = 0.7384`, `NDCG@10 = 0.8399`) on NDCG@10, tying or losing on 17 of 25 topics.
  - Even after Tier 2 data cleaning (`isaac/data-cleaning-prep` @ `a7f74f0`, isolated results in `MyDisk-GeoSearch-IR-CS410/docs/research/tier2_eval_output/metrics.json`), where `hybrid` jumped `+0.0275` MAP@10 (`0.7660`) and `+0.0518` NDCG@10 (`0.8865`), `hybrid` still trails `radius_bm25` (`MAP@10 = 0.7689`, `NDCG@10 = 0.8899`), and specific queries persist as weak performers (`PH05` NDCG `0.274`, `CH01` `0.414`, `PI01` `0.695` vs. `0.788` `radius_bm25`, `LV04` `0.708`, `PI05` `0.824`, `TO03` `0.853`).
- **Unquantified evaluation-methodology biases across two harnesses:**
  - In `evaluation/run.py` (`main`) and `evaluation/run_profiles.py` (`origin/food_profile_based_eval`), proxy relevance grades inside the search radius are completely **distance-blind**, giving zero extra credit when `hybrid` promotes closer equally-relevant restaurants.
  - In `evaluation/run_profiles.py` (`lazy` 10 mi, `moderate` 20 mi, `foodie` 25 mi), `pool = sorted(set(ranked_ids))` pools only a **single system's top-10** (`<= 10` docs/topic) rather than `main`'s 4-system Cranfield pool (753 pairs / ~30 per topic), structurally inflating `AP@10` / `NDCG@10` whenever few relevant docs enter the top 10 and coupling decay scale (`scale = radius`) to profile radius.
- **Unbenchmarked normalization fix:** `src/search/hybrid_search.py:235-244` (`_normalize_bm25_scores`) applies `min-max` scaling over `candidate_limit=50`, which stretches tiny relative BM25 spreads (e.g., `1.7335–1.7796`, ~2.5% on `pizza` at `36.12, -115.17`) across `[0, 1]` and lets distant venues outrank nearby matches. Replacing `min-max` with `score / max_score` has not yet been benchmarked quantitatively across `pizza` and the 25 topics.

---

## Requirements

### Functional Requirements
1. **R1 — Reproducible read-only analysis script & JSON dataset:** Create `MyDisk-GeoSearch-IR-CS410/docs/research/run_evaluation_analysis.py` that reads `GeoSearch-IR-CS410` and `MyDisk-GeoSearch-IR-CS410` evaluation inputs without mutating `GeoSearch-IR-CS410` files, and writes all computed tables and venue records to `MyDisk-GeoSearch-IR-CS410/docs/research/evaluation_analysis_data.json`.
2. **R2 — All-25 topic ground-truth coverage & metrics table:** Compute and report across all 25 topics in `evaluation/topics.tsv`:
   - Total eligible venues in the 13,144-venue corpus matching `label` and `label + attribute` at 3 mi (`main`) and 10 / 20 / 25 mi (`lazy` / `moderate` / `foodie`).
   - Pre-cleaning `main` vs. post-cleaning Tier 2 (`tier2_eval_output`) `AP@10` and `NDCG@10` for `radius_bm25` and `hybrid`.
   - Checked-in 3-profile `AP@10` and `NDCG@10` from `main` (if merged) or `git show origin/food_profile_based_eval:...` (read-only, no extra profile re-runs).
3. **R3 — Venue-level strengths & persistent failure-case breakdowns (with live component scores):** Print and verify concrete restaurant-level top-10 rankings (`name`, `distance_m`, `label`, target `attribute`, proxy grade, live `bm25_score`, `spatial_score`, `final_score`, `is_open` status, and concise review/evidence note) comparing `radius_bm25` vs. `hybrid` for:
   - **4–5 queries that struggled across the board** (persisting even after Tier 2 cleaning, e.g., `PH05`, `CH01`, `PI01`, `LV04`, `TO03`/`PI05`), classifying each into explicit IR root causes (coarse Yelp labels, sparse eligible venues, missing attribute metadata, cross-cuisine review mentions, min-max BM25 distortion, etc.).
   - **4–5 queries that performed great across the board** (spanning both cuisine-only and cuisine+amenity topics, e.g., `LV02`, `PH04`, `PI03`, `LV01`/`TO01`/`PH01`), proving why the pipeline excels on those intents.
4. **R4 — Quantified evaluation-methodology critique:** Produce exact numbers for both harnesses:
   - **Distance-blind proxy rubric inside radius:** Across all 25 topics (on both `main` and Tier 2 outputs), quantify how often `hybrid` moves equal-grade venues closer vs. farther than `radius_bm25`, mean/median top-10 distance reduction (`radius_bm25` vs. `hybrid`), and confirm zero proxy-grade credit is awarded for proximity inside 3 miles.
   - **Single-system top-10 pooling (`run_profiles.py`):** Report exact pool size per topic (`<= 10`) vs. `main`'s 4-system Cranfield pool (753 pairs / ~30 per topic), count topics where single-system pooling produces inflated `AP@10` / `NDCG@10` relative to total corpus-eligible venues within radius, and analyze how `scale = radius` (10 / 20 / 25 mi) affects spatial differentiation across `lazy` / `moderate` / `foodie`.
5. **R5 — Focused read-only BM25 normalization benchmark (mini-Goal 2):** Using `~/.cs410/venv` against the cleaned Tier 2 Lucene index (`geosearch_work/index` + Tier 2 `data/restaurants.jsonl` while on `isaac/data-cleaning-prep`), compare `min-max` vs. `score / max_score` (keeping default `bm25_weight=0.75`, `spatial_weight=0.25`, `candidate_limit=50`, `top_k=10`, decay scale `5 mi`) on:
   - **Concrete `pizza` case study** (`36.12, -115.17`, default radius): exact top-5 ranked venues with distance, raw BM25, normalized BM25, spatial score, and final score.
   - **Full 25-topic suite (3 mi):** `MAP@10`, `NDCG@10`, mean/median top-10 distance (m), per-topic W/T/L, and one clearly defined **distance-weighted NDCG@10** comparing `radius_bm25`, `hybrid (min-max)`, and `hybrid (score / max_score)`.
6. **R5b — Capped live end-user walkthrough via Flask `/api/search`:** Run 5–6 predefined realistic user scenarios read-only through `src.webapp.app`'s Flask test client (`GET /api/search`, no browser automation or UI edits) covering single-word (`pizza`), dish/vibe (e.g., `patio brunch` or `date night`), venue-name/UTF-8 (`café`), multi-constraint, sparse-location/tight-radius, and zero-match/out-of-coverage queries. Across both the 25-topic top-10 runs and the live walkthrough, quantify user-visible quality traits missed by offline IR metrics: `% is_open == 0` (closed venues returned with no UI warning) and `% unknown` amenity fields.
7. **R6 — Team evaluation report on current branch (`isaac/data-cleaning-prep`):** Stay on the existing local branch `isaac/data-cleaning-prep` in `GeoSearch-IR-CS410` (no new branch) and write `GeoSearch-IR-CS410/docs/evaluation_analysis.md` (tables-only markdown, no charts). The report must:
   - Center on broad system-level IR evaluation (strengths, failures, live end-user UX findings, methodology critique, and evidence-backed improvement proposals).
   - Include data-cleaning findings (`pr-data-cleaning-summary.md`) concisely as a supporting context section rather than the focal point.
   - Frame Independent Human Relevance Grading (`judging_pool.tsv` + `evaluation/score_human.py`) under *Limitations & Future Work* with **no** empty `[PENDING]` placeholder table.
   - Frame critiques of teammates' harnesses (`run.py`, `run_profiles.py`, `hybrid_search.py`) constructively as system evaluation findings and next-iteration improvements.
8. **R7 — Two personal presentation prep docs in `MyDisk-GeoSearch-IR-CS410/docs/misc/`:**
   - `MyDisk-GeoSearch-IR-CS410/docs/misc/presentation_prep_isaac.md`: Comprehensive personal prep brief covering everything Isaac needs to speak and defend confidently (headline numbers, concrete venue stories, end-user UX takeaways, IR terminology cheat sheet, likely grader/teammate Q&A).
   - `MyDisk-GeoSearch-IR-CS410/docs/misc/presentation_outline_team_handoff.md`: Concise, team-shareable speaking outline of Isaac's tutorial segment plus ready-to-paste Campuswire #401 work-division slide bullets aligned with `README.md`.

### Non-Functional Requirements
9. **R8 — Metric & provenance fidelity:** Every metric, count, venue name, distance, score, and attribute value in all three markdown deliverables must come directly from `evaluation_analysis_data.json`, `pr-data-cleaning-summary.md`, or verified source JSON/TSV files on disk — zero invented or unverified numbers.
10. **R9 — Clean docs-only commit:** The new commit added on `isaac/data-cleaning-prep` (`git show --stat HEAD`) must contain **only** `docs/evaluation_analysis.md` (zero edits to `src/`, `data/`, `evaluation/`, `tests/`, or `README.md`, and prior data-cleaning commits `1a29e9b` and `a7f74f0` remain untouched).
11. **R10 — Isaac's authentic formal voice in `GeoSearch-IR-CS410/docs/evaluation_analysis.md`:** The team-facing evaluation report must follow the `Writing Style & Voice Contract` section below (plain, direct, observational technical prose modeled on Isaac's formal writing; zero em dashes `—`; zero LLMisms). Markdown files inside `MyDisk-GeoSearch-IR-CS410/` are exempt and may use standard concise agent formatting.

---

## Constraints

- **No production code or index edits in `GeoSearch-IR-CS410`:** Do not edit `src/search/hybrid_search.py`, `evaluation/run.py`, `evaluation/run_profiles.py`, `evaluation/results/`, `data/restaurants.jsonl`, or rebuild `geosearch_work/index`.
- **Stay on `isaac/data-cleaning-prep` (no separate branch):** Do not create a new branch or switch off `isaac/data-cleaning-prep`. Commit `docs/evaluation_analysis.md` cleanly on top of `a7f74f0` so data cleaning and the evaluation report ship together in one PR and `geosearch_work/index` stays aligned with `data/restaurants.jsonl`.
- **No `git push` or GitHub PR automatically:** Keep `isaac/data-cleaning-prep` local until Isaac reviews `docs/evaluation_analysis.md` and explicitly approves pushing/PRing. Do not amend `1a29e9b`/`a7f74f0` or touch `main`.
- **Tables-only markdown:** Do not spend time generating matplotlib PNG charts.
- **Environment isolation:** Use `/Users/isaacsimms/.cs410/venv/bin/python` (`source /Users/isaacsimms/.cs410/venv/bin/activate`, which exports `JAVA_HOME=/Users/isaacsimms/.cs410/jdk`) for Pyserini/Lucene queries; stdlib `python3` suffices for JSON/TSV inspection. Never install global Python packages.
- **Constructive team framing:** Treat `food_profile_based_eval` and `main` as complementary evaluation views; frame biases as methodology limitations and next-iteration opportunities rather than criticizing teammates.

---

## Key Decisions

> **Decision:** Combine failure-case & methodology analysis (Goal 1) and a slimmed team evaluation report + presentation prep docs (Goal 3) into one plan.
> **Rationale:** Consolidates analysis and deliverable creation so findings ship directly as a PR-ready team document and presentation material before the Dec 10 deadline rather than sitting as unused research notes.
> **Alternatives considered:** Executing Goal 1 strictly as standalone raw research notes in `MyDisk-GeoSearch-IR-CS410/docs/research/` and deferring the report to a separate pass.

> **Decision:** Keep broad, system-level IR evaluation (strengths, persistent failures, and evaluation-methodology biases) as the primary focus, with data-cleaning gains included concisely as supporting context.
> **Rationale:** Directly fulfills Isaac's `README.md` role (*assess and analyze evaluation results to identify strengths and failure cases; propose improvements*) without over-centering the report on his cleaning PR.
> **Alternatives considered:** Centering the failure analysis on pre-cleaning defects that Tier 2 already resolved.

> **Decision:** Analyze pre-cleaning `main` and post-cleaning Tier 2 (`tier2_eval_output`) 25-topic snapshots alongside checked-in 3-profile outputs (read dynamically from `main` if merged, else via `git show origin/food_profile_based_eval:...`), with no extra 3-profile re-runs.
> **Rationale:** Captures full system behavior and cross-harness methodology biases cleanly without extra runtime churn or schema drift.
> **Alternatives considered:** Re-running `run_profiles.py` against the Tier 2 index; analyzing only `main` without Tier 2; omitting per-topic 3-profile inspection.

> **Decision:** Pair an all-25 topic coverage/metrics table with restaurant-by-restaurant breakdowns of **4–5 queries that struggled across the board (and why)** and **4–5 queries that performed great (and why)** — rather than highlighting queries fixed by data cleaning.
> **Rationale:** Directly demonstrates both system strengths and persistent structural failure modes with concrete venue-level evidence.
> **Alternatives considered:** Deep dives on only the worst 4 failing queries; deep dives on pre-cleaning failures fixed by Tier 2; summary tables with only 1–2 inline examples.

> **Decision:** Include one focused, read-only BM25 normalization benchmark (`min-max` vs. `score / max_score`) on `pizza` (`36.12, -115.17`) and the 25 topics against the cleaned Tier 2 Lucene index, reporting `MAP@10`, `NDCG@10`, mean/median top-10 distance, and one distance-weighted NDCG metric.
> **Rationale:** Gives the *Proposed Improvements* section hard IR and spatial-proximity proof without rebuilding indexes or expanding into full Goal 2 hyperparameter sweeps.
> **Alternatives considered:** Skipping normalization experiments altogether (qualitative proposals only); adding RRF, decay-scale grids, weight sweeps, and BM25 `(k1, b)` tuning; running against both pre- and post-cleaning indexes.

> **Decision:** Document Independent Human Relevance Grading (Goal 4) under *Limitations & Future Work* with no empty `[PENDING]` table.
> **Rationale:** Ensures `docs/evaluation_analysis.md` ships complete and self-contained for the Dec 10 submission while clearly articulating why proxy grading is distance-blind and why `score_human.py` validation is the next step.
> **Alternatives considered:** Keeping a `[PENDING]` placeholder table for `score_human.py`; performing a partial ~60-venue manual spot-check inside this plan.

> **Decision:** Deliver tables-only markdown split cleanly by audience: analysis script + JSON in `MyDisk-GeoSearch-IR-CS410/docs/research/`, two personal presentation docs in `MyDisk-GeoSearch-IR-CS410/docs/misc/` (Isaac's full prep brief + a short team-shareable speaking outline), and the unified team evaluation report committed directly to `GeoSearch-IR-CS410/docs/evaluation_analysis.md` on a new local docs-only feature branch (`isaac/evaluation-analysis` off latest `origin/main`).
> **Rationale:** Makes the team docs PR clean, focused, and immediately reviewable while keeping scripts, raw JSON, and presentation notes neatly separated in `MyDisk-GeoSearch-IR-CS410`.
> **Alternatives considered:** Staging the evaluation report in `MyDisk-GeoSearch-IR-CS410/docs/misc/` first; committing the report onto `isaac/data-cleaning-prep`; writing two overlapping evaluation markdown files (raw research + polished report); generating matplotlib PNG charts.

> **Decision:** Pipe live per-venue component scores (`bm25_score`, `spatial_score`, `final_score`) from the live 25-topic run into the 4–5 strong and 4–5 struggling venue breakdowns, and add a strictly capped 5–6 query live end-user walkthrough via Flask's `/api/search` test client (measuring top-10 `is_open == 0` closed-venue and `unknown`-amenity rates).
> **Rationale:** `runs.json` omits component scores while the normalization benchmark already executes all 25 topics live (zero extra runtime); a capped live Flask walkthrough catches real user-experience gaps (closed venues, non-benchmark queries, sparse clicks) that offline IR metrics miss without wasting time re-running deterministic offline builds.
> **Alternatives considered:** Re-running the entire offline build + indexing pipeline multiple times; relying solely on saved `runs.json` without live component scores or Flask `/api/search` walkthroughs.

> **Decision (supersedes separate-branch choice above):** Stay on the existing `isaac/data-cleaning-prep` branch and commit `GeoSearch-IR-CS410/docs/evaluation_analysis.md` directly on top of `a7f74f0` — do **not** create a separate `isaac/evaluation-analysis` branch.
> **Rationale:** Keeps Isaac's workflow simple (one single PR containing data cleaning + evaluation report, zero branch switching, and zero index/data mismatch between branches).
> **Alternatives considered:** Creating a separate `isaac/evaluation-analysis` docs-only branch off `origin/main`.

> **Decision:** Write `GeoSearch-IR-CS410/docs/evaluation_analysis.md` in Isaac's formal, direct business/technical voice (calibrated from his sent formal emails) with zero LLMisms (no em dashes, no rhetorical contrasts, no buzzword filler); leave `MyDisk-GeoSearch-IR-CS410` personal prep docs in standard concise agent markdown.
> **Rationale:** The team-facing report submitted to the public CS 410 repo should read like Isaac actually wrote it rather than generic AI prose, while internal prep notes in `MyDisk` optimize for fast scanning.
> **Alternatives considered:** Writing all markdown docs in default agent style.

---

## Writing Style & Voice Contract (Team Report Only)

Applies **strictly** to `GeoSearch-IR-CS410/docs/evaluation_analysis.md`. Files inside `MyDisk-GeoSearch-IR-CS410/` do not need to follow this contract.

### Voice Profile (Calibrated from Isaac's Formal Sent Emails)
- **Plain, direct, linear prose:** Short-to-medium declarative sentences (roughly 12–22 words), one clear idea per sentence, grouped into natural 2–4 sentence paragraphs.
- **Step-by-step observational tone:** Explains what was run, what happened, and what went wrong in straightforward cause-and-effect English rather than abstract framing.
- **Unforced formal register:** Frequently uses full forms (`is not`, `do not`, `cannot`, `unable to`, `I have` / `we have` / passive or impersonal third-person technical phrasing) without sounding stiff or corporate.
- **Simple punctuation:** Periods, commas, colons (to introduce a table, list, or example), and occasional parentheses for quick inline clarification (e.g., `(Azure)`, `(3 miles)`).
- **Grounded, modest word choice:** Prefers everyday connectors and phrases (`unfortunately`, `simply`, `also`, `such as`, `in order to`, `so far`, `because`, `as a result`, `for example`, `noticed`, `found that`).

### Reference Tone Excerpts (Isaac's Real Formal Prose Patterns)
Use these to calibrate rhythm, directness, and punctuation (adapted to remove personal contact info):
- *Observational problem description:* "I am able to access the application and see that the resume is attached. When clicking on the View Status page, the system shows that there are more steps, but that button does not provide those steps. The prospective profile is accessible, but there are no tasks listed under the Tasks section."
- *Structured technical self-description:* "Professionally, I work as a systems administrator who specializes in endpoints, working with Intune, scripting via PowerShell and Bash, and on-prem infrastructure such as SCCM. Intellectually, I am interested in distributed systems, cloud architecture (Azure), and modern authentication and identity (Entra ID)."
- *Direct cause-and-effect explanation:* "I started the application and got far enough that I was unable to delete the file and upload a new one. I decided to submit a new version, so I withdrew the application to start over. Unfortunately, once withdrawn, the system does not allow starting again."

### Strict Anti-LLMism Rules for `docs/evaluation_analysis.md`
- **Zero em dashes (`—`) and zero en dashes used as sentence breaks.** Use periods, commas, parentheses, or split into two sentences. Run a check before committing (`grep -n '—' docs/evaluation_analysis.md` must return 0 matches).
- **Avoid "not X, but Y" / "not only X, but also Y" rhetorical inversions.** State the point directly instead.
- **Avoid stacked `**Bold Lead-In:** ...` bullet walls.** Use concise prose paragraphs and clean markdown tables; keep bullet lists plain and short when listing factual items.
- **Ban AI filler vocabulary:** Do not use *delve, leverage, underscore, showcase, pivotal, crucial, compelling, robust, seamless, holistic, landscape, nuanced, decisively, notably, remarkably, structurally, it is worth noting that, at its core, paints a picture, serves as a testament*.
- **Use plain, literal headings:** e.g., `Executive Summary`, `Evaluation Overview`, `High-Performing Queries`, `Failure Cases`, `Live End-User Walkthrough`, `Data Cleaning Context`, `Evaluation Methodology Limitations`, `Proposed Improvements`, `Limitations and Future Work`, `Reproduction Commands`. Avoid cute or slogan-style titles.

### Rewrite Calibration Example
- **Do NOT write (LLM-style):** "Notably, min-max normalization structurally distorts narrow BM25 spreads — stretching a mere 2.5% score gap across `[0, 1]` and decisively overriding spatial proximity, which underscores a pivotal flaw in the ranker."
- **DO write (Isaac's formal voice):** "Min-max normalization stretches small BM25 score differences across the full 0 to 1 range. On the Las Vegas `pizza` query, the top 50 BM25 scores only differ by about 2.5%, so scaling them to `[0, 1]` makes minor text score gaps outweigh distance. As a result, a restaurant 16 km away ranks ahead of closer pizza options."

---

## Deferred

- **Full Goal 2 ranking/hyperparameter sweeps** (`RRF`, multi-scale distance decay grids, `(bm25_weight, spatial_weight)` sweeps, BM25 `(k1, b)` tuning) — deferred; single `min-max` vs. `score / max_score` benchmark is sufficient evidence for proposed improvements.
- **Goal 4 bulk Independent Human Relevance Grading** (manually judging 753 `main` pairs or 750 profile pairs in `judging_pool.tsv`) — deferred to future work / team coordination.
- **Implementing `score / max_score` in `src/search/hybrid_search.py`** — deferred unless Isaac explicitly approves a separate ranking-change PR after reviewing the benchmark numbers.
- **Overwriting checked-in `evaluation/results/` or `evaluation/results/profiles/`** — deferred until teammates finish merging and Isaac approves regenerating canonical results.
- **Matplotlib charts / slide deck creation** — deferred; tables-only markdown and concise speaking outlines are sufficient.
- **Pushing `isaac/data-cleaning-prep` or opening a GitHub PR** — deferred until Isaac inspects the final commit and presentation docs.

---

## Implementation Phases

### Phase 0: Sync Provenance & Verify Inputs (On `isaac/data-cleaning-prep`)

**Objective:** Confirm clean local state on `isaac/data-cleaning-prep`, fetch upstream branch status, and verify every required input file before running analysis.

**Tasks:**
1. Inside `GeoSearch-IR-CS410`, run `git status -sb`, `git log -n 3 --oneline`, and `git fetch origin`.
2. Confirm current branch is `isaac/data-cleaning-prep` (clean working tree, containing `1a29e9b` and `a7f74f0`) and verify `geosearch_work/index` exists.
3. Check whether `evaluation/results/profiles/all_profiles.json` is now on `origin/main` or still on `origin/food_profile_based_eval` (record exact commit hashes of `origin/main`, `origin/food_profile_based_eval`, and `isaac/data-cleaning-prep`).
4. Verify all required input files are readable:
   - `GeoSearch-IR-CS410/evaluation/topics.tsv`
   - `GeoSearch-IR-CS410/evaluation/results/{metrics,runs,proxy_qrels}.json` & `judging_pool.tsv`
   - `GeoSearch-IR-CS410/data/restaurants.jsonl` & `src/resources/restaurant_reviews.geojson`
   - `MyDisk-GeoSearch-IR-CS410/docs/research/tier2_eval_output/{metrics,runs,proxy_qrels}.json` & `judging_pool.tsv`
   - `MyDisk-GeoSearch-IR-CS410/docs/misc/pr-data-cleaning-summary.md`
   - 3-profile outputs (`all_profiles.json` + `{lazy,moderate,foodie}/{metrics,runs,qrels}.json` via disk or `git show`).

**Acceptance Criteria:**
- [x] `git fetch origin` completes and exact commit hashes for `origin/main` (`bec7e35`), `origin/food_profile_based_eval` (`f4ce508`), and `isaac/data-cleaning-prep` (`985365c`, with Tier 1 `4b1e8d4` and Tier 2 `985365c` rebased onto `bec7e35`) are recorded.
- [x] Current checkout is clean on `isaac/data-cleaning-prep` with Tier 2 artifacts and `geosearch_work/index` present.
- [x] All baseline, Tier 2, corpus, and 3-profile input sources are verified readable.

---

### Phase 1: Build & Run Read-Only Evaluation Analysis + Normalization Benchmark Script

**Objective:** Produce a single reproducible script and verified JSON dataset (`evaluation_analysis_data.json`) capturing all 25-topic coverage counts, venue-level strengths and persistent failures, quantified methodology biases, and the `min-max` vs. `score / max_score` benchmark — all executed while checked out on `isaac/data-cleaning-prep`.

**Tasks:**
1. Create `MyDisk-GeoSearch-IR-CS410/docs/research/run_evaluation_analysis.py` (read-only on `GeoSearch-IR-CS410`) with five cleanly separated analysis functions:
   - **`compute_topic_coverage_and_metrics()`:** For all 25 topics, count exact corpus-wide eligible venues matching `label` and `label + attribute` at 3 mi (`main`), 10 mi (`lazy`), 20 mi (`moderate`), and 25 mi (`foodie`); join pre-cleaning `main`, post-cleaning Tier 2, and checked-in 3-profile `AP@10` / `NDCG@10` scores.
   - **`extract_strength_and_failure_cases()`:**
     - Select **4–5 persistently struggling queries** (lowest post-cleaning `hybrid` / `radius_bm25` NDCG@10 and/or largest persistent `hybrid` vs. `radius_bm25` drops, e.g., `PH05`, `CH01`, `PI01`, `LV04`, `TO03` or `PI05`) and **4–5 consistently high-performing queries** (spanning both cuisine-only and cuisine+amenity intents with `NDCG@10 >= 0.95–1.00` across both snapshots).
     - For each selected topic, emit structured top-10 `radius_bm25` and `hybrid` venue tables (`rank`, `business_id`, `name`, `distance_m`, `label`, `target_attribute_value`, `proxy_grade`, `is_open`, live `bm25_score`, `spatial_score`, `final_score` joined from `benchmark_bm25_normalization()`, and a short review/content excerpt explaining lexical match).
   - **`quantify_methodology_biases()`:**
     - *Distance-blind proxy rubric (`main` & Tier 2):* Compute mean/median top-10 distance (m) for `radius_bm25` vs. `hybrid`, count topics where `hybrid` reduces mean top-10 distance while earning `<= 0` proxy NDCG delta, and measure equal-grade venue promotions where closer venues earn zero extra proxy gain.
     - *Single-system top-10 pooling (`run_profiles.py`):* Compute exact pool sizes per topic for `lazy` / `moderate` / `foodie` (`<= 10`) vs. `main`'s 4-system pool (`753` pairs, mean/min/max per topic), compare pooled relevant count against total corpus-eligible relevant venues within 10 / 20 / 25 mi, and identify concrete topics where single-system pooling yields inflated `AP@10 = 1.0` or near-`1.0` despite sparse top-10 recall. Also compute `exp(-d / scale)` contrast at 1 mi vs. 5 mi vs. 10 mi for `scale = 10 / 20 / 25 mi` vs. `5 mi`.
   - **`benchmark_bm25_normalization()`:**
     - Using `/Users/isaacsimms/.cs410/venv/bin/python` against `GeoSearch-IR-CS410`'s R-tree + Tier 2 `data/restaurants.jsonl` + Tier 2 `geosearch_work/index` (without modifying `hybrid_search.py`), run `min-max` vs. `score / max_score` (`bm25_weight=0.75`, `spatial_weight=0.25`, `candidate_limit=50`, `top_k=10`, `decay_scale = 5 mi`):
       1. `pizza` case study (`36.12, -115.17`, default radius used by `run_hybrid_query`): capture exact top-5 venues, raw BM25, normalized BM25, spatial score, final score, and distance (m).
       2. Full 25-topic 3-mile benchmark: evaluate `radius_bm25`, `hybrid (min-max)`, and `hybrid (score / max_score)` on standard `MAP@10`, standard `NDCG@10`, mean/median top-10 distance (m), per-topic W/T/L, and one explicit **distance-weighted NDCG@10** (scaling each venue's graded gain `(2^grade - 1)` by `exp(-distance_m / RADIUS)` so closer relevant venues within 3 mi earn higher utility). Retain per-venue `bm25_score`, `spatial_score`, and `final_score` for every topic so `extract_strength_and_failure_cases()` includes exact live scores.
   - **`run_live_end_user_walkthrough()`:**
     - Using `src.webapp.app`'s Flask test client (`GET /api/search`, strictly read-only), run 5–6 realistic user scenarios: (1) single-word `pizza` at Las Vegas default coords, (2) a dish/vibe query (e.g., `patio brunch` or `date night`), (3) an accented/venue-name query (`café` in Montreal `45.50, -73.57`), (4) a multi-constraint query (`outdoor patio pizza good for kids`), (5) a sparse-area / tight-radius (`0.25 mi`) click, and (6) an out-of-coverage / zero-match coordinate check.
     - Capture HTTP status, result counts, top-5 venue summaries (`name`, `distance_m`, `bm25_score`, `spatial_score`, `final_score`, `is_open`), and compute aggregate top-10 `% is_open == 0` (closed venues surfaced with no UI badge) and `% unknown` amenity rates across both the 25-topic runs and the live walkthrough.
2. Run `run_evaluation_analysis.py` via `/Users/isaacsimms/.cs410/venv/bin/python` and write `MyDisk-GeoSearch-IR-CS410/docs/research/evaluation_analysis_data.json`.
3. Cross-check sanity assertions automatically inside the script:
   - Script's computed `main` and Tier 2 `MAP@10` / `NDCG@10` aggregates match `evaluation/results/metrics.json` and `tier2_eval_output/metrics.json` within `1e-6`.
   - Script's `hybrid (min-max)` on the Tier 2 index reproduces `tier2_eval_output/metrics.json` `hybrid` aggregate within `1e-4`.
   - Zero `NaN`/missing topics; `git -C GeoSearch-IR-CS410 status -sb` remains completely clean.

**Acceptance Criteria:**
- [x] `MyDisk-GeoSearch-IR-CS410/docs/research/run_evaluation_analysis.py` runs cleanly end-to-end under `~/.cs410/venv`.
- [x] `MyDisk-GeoSearch-IR-CS410/docs/research/evaluation_analysis_data.json` is written and passes all automated parity checks against `metrics.json` and `tier2_eval_output/metrics.json`.
- [x] Data covers all 25 topics, 4–5 struggling + 4–5 strong venue-level breakdowns (with live component scores), quantified methodology bias metrics, the `min-max` vs. `score / max_score` (`pizza` + 25-topic) benchmark, and the 5–6 query live Flask `/api/search` end-user walkthrough + closed-venue/`unknown`-amenity rates.
- [x] `GeoSearch-IR-CS410` working tree has zero modifications during Phase 1.

---

### Phase 2: Write Team Evaluation Report on Current Branch (`isaac/data-cleaning-prep`)

**Objective:** Synthesize verified findings into `GeoSearch-IR-CS410/docs/evaluation_analysis.md` as a clean docs-only commit directly on the existing `isaac/data-cleaning-prep` branch (no new branch).

**Tasks:**
1. Confirm `GeoSearch-IR-CS410` is clean and still checked out on `isaac/data-cleaning-prep` (at `a7f74f0`). Do **not** switch branches or create a new branch.
2. Inspect `GeoSearch-IR-CS410/README.md` (and any newly merged evaluation docs/PDF references on `origin/main`) to ensure consistent terminology and zero contradictions.
3. Write `GeoSearch-IR-CS410/docs/evaluation_analysis.md` (tables-only markdown, constructive framing, strictly adhering to the `Writing Style & Voice Contract` above—plain direct technical prose in Isaac's formal voice, zero em dashes, zero LLMisms) with these sections:
   1. **Executive Summary** — 4–5 concrete headline takeaways backed by exact numbers.
   2. **Evaluation Setup & 25-Topic Overview** — summarizes both `main` (4-method 3-mile Cranfield benchmark) and `food_profile_based_eval` (`lazy`/`moderate`/`foodie` 10/20/25-mile profiles), followed by the all-25 topic ground-truth coverage and metrics table.
   3. **System Strengths: Consistently High-Performing Queries (4–5 Deep Dives)** — venue-level evidence (with live `bm25_score` / `spatial_score` / `final_score`) explaining why the pipeline excels when cuisine terms are lexically distinct, amenities are clean, and local candidate density is healthy.
   4. **Failure-Case Analysis: Persistently Struggling Queries (4–5 Deep Dives)** — venue-level `radius_bm25` vs. `hybrid` top-10 comparisons (with live component scores) and explicit root-cause taxonomy (coarse Yelp labels, sparse eligible venues, missing attribute metadata, cross-cuisine review noise, min-max score distortion).
   5. **Live End-User Experience Walkthrough (Flask `/api/search`)** — compact table of the 5–6 realistic user scenarios plus user-visible top-10 quality rates (`% is_open == 0` closed venues shown without UI badges and `% unknown` amenity cards) bridging offline metrics to real user utility.
   6. **Corpus & Data-Preparation Context** — concise supporting summary (1 short subsection + compact table) noting corpus traits (`is_open == 0`, near-duplicates, missing attribute rates) and the Tier 1/Tier 2 lift from `isaac/data-cleaning-prep` without making data cleaning the focal point.
   7. **Evaluation Methodology Critique** — quantified evidence on (a) distance-blind proxy relevance inside the radius and (b) single-system top-10 pooling inflation + radius-scaled decay in `run_profiles.py`, framed constructively as next-iteration evaluation improvements.
   8. **Proposed Improvements with Experimental Evidence** — hard before/after comparison of `min-max` vs. `score / max_score` on `pizza` (`36.12, -115.17`) and the 25-topic suite (`MAP@10`, `NDCG@10`, mean/median top-10 distance, distance-weighted NDCG@10), plus targeted recommendations (`is_open` filtering/badging in the UI, distance-aware metric, Cranfield multi-system pooling for profiles, attribute/label enrichment).
   9. **Limitations & Future Work** — explains why automated proxy grades cannot replace independent human relevance grading (`evaluation/score_human.py` over `judging_pool.tsv`), plus corpus snapshot constraints.
   10. **Reproduction Commands** — exact `~/.cs410/venv` commands to reproduce every benchmark and table.
4. Cross-check every cited number, venue name, and distance in `docs/evaluation_analysis.md` against `evaluation_analysis_data.json` and `pr-data-cleaning-summary.md`, and run a style/LLMism check confirming **0 em dashes (`—`)** and adherence to the `Writing Style & Voice Contract`.
5. Stage and commit **only** `docs/evaluation_analysis.md` on `isaac/data-cleaning-prep` (do **not** amend `a7f74f0`, do **not** run `git push`), and verify `git show --stat HEAD` lists only `docs/evaluation_analysis.md`.

**Acceptance Criteria:**
- [x] Branch remains `isaac/data-cleaning-prep` with prior commits `4b1e8d4` and `985365c` untouched (no extra branch created).
- [x] `GeoSearch-IR-CS410/docs/evaluation_analysis.md` exists, uses tables-only markdown, has zero `[PENDING]` placeholders, has **0 em dashes (`—`)**, follows the `Writing Style & Voice Contract`, and passes full numeric/venue verification against `evaluation_analysis_data.json`.
- [x] `git show --stat HEAD` (`206c12d`) contains **only** `docs/evaluation_analysis.md`; `main` is untouched; nothing is pushed.

---

### Phase 3: Write Isaac's Two Presentation Prep Docs & Finalize Plan

**Objective:** Produce Isaac's two audience-separated presentation docs in `MyDisk-GeoSearch-IR-CS410/docs/misc/` and confirm clean final repo state.

**Tasks:**
1. Write `MyDisk-GeoSearch-IR-CS410/docs/misc/presentation_prep_isaac.md` (*Isaac's Presentation Prep Brief*):
   - Core narrative arc (30-second elevator summary of what Isaac owned and found).
   - Headline numbers cheat sheet (system metrics, methodology bias numbers, `pizza` + 25-topic normalization results, concise data-cleaning lift).
   - 2–3 memorable venue-level stories to cite live (one strong query, one persistent failure query, and the `pizza` min-max distortion example).
   - Quick IR terminology refresher (Cranfield pooling, proxy vs. human qrels, graded NDCG@10, BM25 IDF / positive-only attributes, distance-weighted NDCG).
   - Likely teammate/grader Q&A (5–6 sharp questions + 2-sentence answers).
2. Write `MyDisk-GeoSearch-IR-CS410/docs/misc/presentation_outline_team_handoff.md` (*Short Team-Shareable Speaking Outline & Work-Division Summary*):
   - Crisp, time-boxed outline (~2–3 minutes) of what Isaac will cover during the tutorial video so teammates can slot it cleanly into the slide deck.
   - Ready-to-paste Campuswire #401 work-division slide bullets matching `README.md` lines 40–44 (concise, concrete, no personal notes or internal critique jargon).
3. Verify `git -C GeoSearch-IR-CS410 status -sb` is clean on `isaac/data-cleaning-prep` and `git -C GeoSearch-IR-CS410 log -n 4 --oneline` shows `1a29e9b`, `a7f74f0`, and the new `docs/evaluation_analysis.md` commit cleanly on top of `main`.
4. Update this plan file's `## Progress` checklist and frontmatter (`status: done`, `updated`).

**Acceptance Criteria:**
- [x] `MyDisk-GeoSearch-IR-CS410/docs/misc/presentation_prep_isaac.md` and `presentation_outline_team_handoff.md` both exist and match verified numbers in `evaluation_analysis_data.json`.
- [x] `presentation_outline_team_handoff.md` is concise, team-shareable, and contains ready-to-paste work-division slide bullets.
- [x] `GeoSearch-IR-CS410` is clean on `isaac/data-cleaning-prep` with zero unapproved pushes.
- [x] Plan `## Progress` and frontmatter are updated.

---

## Reference Files

- `GeoSearch-IR-CS410/README.md` — team roles (lines 40–44) and `main` benchmark summary.
- `GeoSearch-IR-CS410/grading_criteria.txt` — CS 410 project grading rubric (65% code/docs, 20% tutorial presentation).
- `GeoSearch-IR-CS410/evaluation/topics.tsv` — 25 evaluation queries, coordinates, labels, target amenities.
- `GeoSearch-IR-CS410/evaluation/run.py` — `main` 4-method 3-mile Cranfield benchmark harness.
- `GeoSearch-IR-CS410/evaluation/results/{metrics,runs,proxy_qrels}.json` & `judging_pool.tsv` — `main` pre-cleaning outputs.
- `origin/food_profile_based_eval:evaluation/run_profiles.py` & `evaluation/results/profiles/` — 3-profile harness & checked-in outputs (may be merged into `origin/main` at execution time).
- `GeoSearch-IR-CS410/src/search/hybrid_search.py` — `_normalize_bm25_scores()` (lines 235–244), `exponential_distance_decay()`, `search_restaurants()`.
- `GeoSearch-IR-CS410/data/restaurants.jsonl` & `src/resources/restaurant_reviews.geojson` — corpus metadata & review text (Tier 2 cleaned on `isaac/data-cleaning-prep`).
- `MyDisk-GeoSearch-IR-CS410/docs/misc/pr-data-cleaning-summary.md` — verified data-cleaning counts and Tier 2 deltas.
- `MyDisk-GeoSearch-IR-CS410/docs/research/tier2_eval_output/{metrics,runs,proxy_qrels}.json` — isolated Tier 2 25-topic evaluation outputs.
- `MyDisk-GeoSearch-IR-CS410/docs/research/tier2_vs_baseline_deltas.md` — per-topic pre- vs. post-cleaning delta table.

---

## Progress

- [x] **Phase 0:** Sync `GeoSearch-IR-CS410` (`git fetch origin`), confirm clean `isaac/data-cleaning-prep` + Tier 2 `geosearch_work/index`, record commit hashes (`origin/main` `bec7e35`, `origin/food_profile_based_eval` `f4ce508`, `isaac/data-cleaning-prep` `985365c`), verify all input files.
- [x] **Phase 1:** Write and run `MyDisk-GeoSearch-IR-CS410/docs/research/run_evaluation_analysis.py` (while on `isaac/data-cleaning-prep`) to generate and validate `evaluation_analysis_data.json` (all-25 coverage/metrics, 5 strong + 5 struggling venue dives with live component scores, methodology bias metrics, `min-max` vs. `score / max_score` benchmark, and 6-query live Flask `/api/search` walkthrough).
- [x] **Phase 2:** Staying on `isaac/data-cleaning-prep`, write verified `GeoSearch-IR-CS410/docs/evaluation_analysis.md`, verify `git show --stat HEAD` lists only that file (`206c12d`), commit locally (no push).
- [x] **Phase 3:** Write `MyDisk-GeoSearch-IR-CS410/docs/misc/presentation_prep_isaac.md` and `presentation_outline_team_handoff.md`, verify final git state, update plan status.

---

## Cold-start

> Read `/Users/isaacsimms/Desktop/repos/MCS-UIUC/Text Information Systems - CS410/Programming/MyDisk-GeoSearch-IR-CS410/docs/artifacts/geosearch-ir-evaluation-analysis.md` and continue from the plan. Honor Constraints and Key Decisions; do not re-open them. Stay on `isaac/data-cleaning-prep` throughout (do not create a new branch). Start at the first incomplete Progress item. Do not implement until I explicitly tell you to execute the plan; confirm readiness and flag any blockers first.

---

## Revision Notes

- **2026-12-04:** Added live per-venue component scores (`bm25_score`, `spatial_score`, `final_score`) to Module 2's strong/failing venue breakdowns and added Module 5 (`run_live_end_user_walkthrough()`): a strictly capped 5–6 query live walkthrough against Flask's `/api/search` endpoint (plus top-10 `is_open == 0` closed-venue and `unknown`-amenity rates) to tie offline IR metrics to real end-user UX.
- **2026-12-04:** Updated Phase 2, Constraints, and Key Decisions to stay on the existing `isaac/data-cleaning-prep` branch (committing `docs/evaluation_analysis.md` cleanly on top of `a7f74f0` instead of creating a separate `isaac/evaluation-analysis` branch).
- **2026-12-04:** Added `Writing Style & Voice Contract (Team Report Only)` calibrated from Isaac's formal sent Gmail messages (plain, linear, observational prose; zero em dashes; banned LLMisms; rewrite calibration example) and added an explicit pre-commit style/em-dash check to Phase 2 (`R10`). `MyDisk-GeoSearch-IR-CS410` docs remain exempt.
