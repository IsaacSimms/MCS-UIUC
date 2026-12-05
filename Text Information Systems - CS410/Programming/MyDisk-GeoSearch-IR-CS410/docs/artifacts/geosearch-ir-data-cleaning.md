---
title: GeoSearch-IR Data Cleaning & Corpus Prep Plan
status: complete
updated: 2026-12-04
project: /Users/isaacsimms/Desktop/repos/MCS-UIUC/Text Information Systems - CS410/Programming/GeoSearch-IR-CS410
---

# GeoSearch-IR Data Cleaning & Corpus Prep Plan

## TL;DR

Clean the derived corpus and geographic artifacts of `GeoSearch-IR-CS410` (without modifying the raw source `src/resources/restaurant_reviews.csv`) using TDD in two isolated commits on a new local feature branch (`isaac/data-cleaning-prep`): **Tier 1** fixes display/format corruption (`b"..."` UTF-8 byte literals, `nan` addresses, literal `\n` escapes in reviews) across JSONL, GeoJSON, and KML; **Tier 2** fixes BM25 `contents` representation defects (missing `RestaurantsDelivery`, negative `"<amenity>: no."` boilerplate, omitted venue `name`, missing-attribute coercion) gated on a verified before/after 25-topic MAP@10 and NDCG@10 improvement. The plan finishes with full local verification via `~/.cs410/venv` and a concise PR-style summary markdown doc in `MyDisk-GeoSearch-IR-CS410/docs/misc/`.

---

## Problem Statement

The team already built structural preprocessing (`src/scripts/prepare_lucene_docs.py` and `src/geo/create_geojson_from_pose.py`), the R-tree spatial index, the Lucene BM25 index, the Flask visualization app, and proxy evaluation harnesses. However, an audit of all **13,144 rows** in `src/resources/restaurant_reviews.csv` and its derived artifacts reveals concrete data-cleaning and BM25 document-representation bugs:

1. **Python byte-string literal corruption (display & tokenization bug):**
   - **2,534 restaurant names (19.28%)**, **36 addresses (0.27%)**, and **2 cities (0.02%)** are stored as raw Python byte literals (`b"..."` / `b'...'`), including 3 of the top 20 results on the README's own `pizza` query (`b"Giovanni's Hole In The Wall"`, `b"Da' Crust Pizza and Kitchen"`, `b"Rocco's NY Pizza & Pasta"`).
   - **261** of these contain escaped UTF-8 hex bytes (e.g., `b"1408 Rue de l'\xc3\x89glise"`, `b"L'\xc3\x8ele-Perrot"`), so naive quote-stripping leaves corrupted text.
2. **Literal `\n` escapes in reviews:**
   - **11,785 / 13,144 rows (89.7%)** contain literal two-character `\n` sequences (`\\n`) with zero real newlines, degrading readability and risking glued tokens during indexing.
3. **NaN address rendering:**
   - **43 rows** have empty/NaN `address`. `prepare_lucene_docs.py:108` formats `f"{row['address']}, {row['city']}, {row['state']}"` without `fillna("")`, emitting `"nan, City, State"` into `data/restaurants.jsonl`.
4. **BM25 `contents` representation defects (`prepare_lucene_docs.py:46-86`):**
   - `RestaurantsDelivery` is omitted from `contents`, even though `evaluation/topics.tsv` evaluates delivery queries (`PH02`, `PI02`).
   - Negative attributes are emitted as literal text (`"outdoor seating: no."`, `"good for kids: no."`, `"reservations: no."`, `"takeout: no."`), causing BM25 to match amenity query terms on *every* venue regardless of whether it offers the amenity and collapsing IDF.
   - Venue `name` is excluded from `contents` (stored only as metadata), so BM25 cannot match queries against restaurant names (e.g., `"diner"`, `"pizza"`).
   - **231 rows** have empty/unparseable `attributes` dicts, and **833–1,309 rows** per evaluated amenity are missing/null (`OutdoorSeating`: 1,309; `RestaurantsDelivery`: 1,140; `RestaurantsReservations`: 1,016; `GoodForKids`: 903; `RestaurantsTakeOut`: 833); `prepare_lucene_docs.py` silently coerces missing values to `"no"`.
5. **Known corpus traits to document (not drop):**
   - **3,726 rows (28.3%)** have `is_open == 0`.
   - **0 duplicate `business_id`s**; **4 duplicate `(name, address, city)` groups** (9 rows total).

---

## Requirements

### Functional Requirements
1. **R1 — Byte-literal UTF-8 decoding:** A shared deterministic cleaner must decode any `b"..."` / `b'...'` string literal via `ast.literal_eval(s).decode("utf-8")` (falling back safely if malformed) across `name`, `address`, and `city` in `prepare_lucene_docs.py` and `create_geojson_from_pose.py`. After regeneration, **0 rows** in `data/restaurants.jsonl` and `src/resources/restaurant_reviews.geojson` may match `^b["'].*["']$` or contain raw `\x..` UTF-8 hex escapes in `name`, `address`, or `city`.
2. **R2 — NaN-safe address formatting:** When `address` is empty/NaN (43 rows), `prepare_lucene_docs.py` must omit the empty street prefix cleanly (e.g., `"{city}, {state}"`) so **0 documents** in `data/restaurants.jsonl` start with `"nan,"`.
3. **R3 — Review newline normalization:** Literal `\\n` sequences in `review` must be normalized to whitespace in `build_contents()` so **0 documents** in `data/restaurants.jsonl` contain literal `\\n`.
4. **R4 — Derived artifact consistency:** Regenerate all three checked-in derived artifacts from the untouched CSV:
   - `data/restaurants.jsonl`
   - `src/resources/restaurant_reviews.geojson`
   - `src/resources/restaurant_reviews.kml`
   All 13,144 `business_id`s, coordinates, and existing JSONL/GeoJSON field names and boolean types (`True`/`False`/absent in GeoJSON) must remain intact.
5. **R5 — Tier 2 `build_contents()` BM25 cleanup (benchmark-gated):**
   - Include cleaned venue `name` in `contents`.
   - Include `RestaurantsDelivery` in `contents` when `True`.
   - Emit positive-only amenity phrases (when `True`); do not emit `"<amenity>: no."` boilerplate for `False` or missing attributes.
   - Preserve missing/null amenity distinction (do not silently label missing attributes as `False`/`no`).
   - Gate inclusion of Tier 2 on a before/after 25-topic evaluation run written to `MyDisk-GeoSearch-IR-CS410/`: include Tier 2 on the branch only if net MAP@10 and NDCG@10 improve without major per-topic regressions.
6. **R6 — PR-style summary deliverable:** Write a concise PR-style markdown document at `MyDisk-GeoSearch-IR-CS410/docs/misc/pr-data-cleaning-summary.md` containing: what changed, why, before/after data-quality counts, before/after Tier 2 benchmark comparison, corpus audit notes (`is_open == 0` count, 4 near-duplicate groups, missing amenity rates), and exact verification/reproduction commands.

### Non-Functional & Compatibility Requirements
7. **R7 — Dual invocation compatibility:** `src/geo/create_geojson_from_pose.py` must continue to work both as `python src/geo/create_geojson_from_pose.py` (as documented in `README.md`) and as a module import, without `ModuleNotFoundError`.
8. **R8 — Full local verification:** All existing 8 unit tests plus new TDD unit tests must pass; CLI `run_hybrid_query` and Flask `/api/restaurants` & `/api/search` smoke tests must pass under `~/.cs410/venv`.

---

## Constraints

- **Raw CSV immutable:** Never modify `src/resources/restaurant_reviews.csv`.
- **No direct commits to `main`:** Always `git fetch origin`, fast-forward clean `main`, and work on local branch `isaac/data-cleaning-prep`.
- **No push or PR automatically:** Do not run `git push` or create a GitHub PR until Isaac reviews the diff, test output, and PR summary doc.
- **No silent overwrites of `evaluation/results/`:** Save before/after evaluation outputs under `MyDisk-GeoSearch-IR-CS410/` first; pause for Isaac's sign-off before overwriting checked-in `evaluation/results/` (or profile outputs if merged on `main`).
- **Environment isolation:** Use `/Users/isaacsimms/.cs410/venv` (`source ~/.cs410/venv/bin/activate`, which exports `JAVA_HOME` for Temurin JDK 21). Never install packages globally; do not install extra packages unless required and confirmed.
- **Row preservation:** Keep all 13,144 `business_id`s intact (do not drop closed restaurants or near-duplicates).
- **TDD discipline:** Write failing unit tests first (red-green-refactor) for both Tier 1 and Tier 2 cleaning logic.

---

## Key Decisions

> **Decision:** Scope this execution plan strictly to data cleaning; split the remaining 4 goals into separate agent-ready handoff docs under `MyDisk-GeoSearch-IR-CS410/docs/handoffs/`.
> **Rationale:** Keeps the data-cleaning branch small, independently verifiable, and unblocked while preserving clean handoffs for failure analysis, ranking benchmarks, report drafting, and human grading.
> **Alternatives considered:** Bundling all unblocked evaluation work into one large plan; bundling human grading immediately.

> **Decision:** Keep `src/resources/restaurant_reviews.csv` untouched and apply cleaning deterministically in the preprocessing scripts.
> **Rationale:** Preserves raw source provenance, keeps code diffs small and reviewable, and avoids a 48 MB CSV diff in Git history.
> **Alternatives considered:** Rewriting `restaurant_reviews.csv` in place.

> **Decision:** Have the implementing agent run `git fetch origin`, fast-forward local `main` if clean, and create local branch `isaac/data-cleaning-prep`, with `git push` and PR creation forbidden until Isaac approves.
> **Rationale:** Follows the team's feature-branch squash-merge convention cleanly while preventing accidental pushes to `origin/main` while teammates are merging.
> **Alternatives considered:** Manual user branch creation prior to starting the agent; prototyping exclusively outside `GeoSearch-IR-CS410`.

> **Decision:** Implement Tier 1 (display/format cleanup) and Tier 2 (`build_contents()` BM25 cleanup) via `/tdd` in two separate phases/commits.
> **Rationale:** Every cleaning rule is deterministic and unit-testable; separate commits guarantee Tier 1 ships cleanly even if Tier 2 shows mixed IR metrics or team-sync friction.
> **Alternatives considered:** Tier 1 only on the branch; committing Tier 1 + Tier 2 unconditionally in a single commit.

> **Decision:** Gate Tier 2 inclusion on a before/after 25-topic evaluation saved to `MyDisk-GeoSearch-IR-CS410/`; pause for Isaac's sign-off before overwriting checked-in `evaluation/results/` (or merged profile outputs).
> **Rationale:** Changing `contents` shifts BM25 rankings and invalidates cached `runs.json` / `judging_pool.tsv` / PDF reports; inspecting real before/after deltas first prevents unnecessary churn right before the Dec 10 deadline.
> **Alternatives considered:** Automatically overwriting checked-in `evaluation/results/` as soon as aggregate metrics improve.

> **Decision:** Regenerate all three checked-in derived artifacts (`data/restaurants.jsonl`, `src/resources/restaurant_reviews.geojson`, `src/resources/restaurant_reviews.kml`) while keeping all existing schemas and GeoJSON boolean types unchanged.
> **Rationale:** Keeps CLI, Lucene index, Flask map popups, proxy evaluator, and KML export 100% consistent with negligible runtime (~2 seconds for KML).
> **Alternatives considered:** Regenerating JSONL only; regenerating JSONL + GeoJSON while skipping KML.

> **Decision:** Keep all 13,144 rows intact (do not drop the 3,726 `is_open == 0` venues or 4 near-duplicate groups) and document them in the PR-style summary doc.
> **Rationale:** Dropping ~28% of the corpus would break `business_id` parity with teammates' evaluation runs and saved states on a static historical Yelp snapshot.
> **Alternatives considered:** Filtering out closed restaurants and duplicate `(name, address, city)` rows.

> **Decision:** Require full local verification via `~/.cs410/venv`: `unittest` (existing 8 + new TDD tests), CLI `run_hybrid_query` (`pizza` + decoded UTF-8/apostrophe check), Flask `/api/restaurants` & `/api/search` check, and 25-topic before/after eval.
> **Rationale:** Verifies every runtime surface (Python tests, Pyserini/Lucene CLI, Flask webapp, and IR metrics) before presenting the branch for review.
> **Alternatives considered:** Core `unittest` + single CLI smoke test only.

> **Decision:** Produce a short PR-style summary markdown doc in `MyDisk-GeoSearch-IR-CS410/docs/misc/pr-data-cleaning-summary.md` as the final step of this plan, including the corpus audit notes (`is_open == 0`, near-duplicates, byte-string and missing-amenity counts).
> **Rationale:** Gives Isaac ready-to-paste PR notes backed by actual verified counts and test outputs rather than speculative placeholders.
> **Alternatives considered:** Writing a separate standalone audit doc outside the PR summary; drafting an unverified PR template before running code.

> **Decision:** Split the remaining non-cleaning goals into 4 separate agent-ready handoff docs in `MyDisk-GeoSearch-IR-CS410/docs/handoffs/`: (1) Failure-Case & Methodology Analysis, (2) Ranking/Normalization Benchmarks, (3) Draft Evaluation & Results Report, (4) Independent Human Relevance Grading.
> **Rationale:** Allows each goal to be executed cleanly in its own focused session without context bloat or cross-goal tangling.
> **Alternatives considered:** Grouping into 2 or 3 combined handoff docs.

---

## Deferred

- **Failure-Case & Evaluation Methodology Analysis** → handed off to `MyDisk-GeoSearch-IR-CS410/docs/handoffs/2026-12-04-goal-1-failure-case-and-methodology-analysis.md`.
- **Ranking / BM25 Normalization & Distance-Decay Benchmarks (`src/search/hybrid_search.py`)** → handed off to `MyDisk-GeoSearch-IR-CS410/docs/handoffs/2026-12-04-goal-2-ranking-normalization-benchmarks.md`.
- **Draft Evaluation & Results Analysis Report** → handed off to `MyDisk-GeoSearch-IR-CS410/docs/handoffs/2026-12-04-goal-3-draft-evaluation-report.md`.
- **Independent Human Relevance Grading (`judging_pool.tsv` + `score_human.py`)** → handed off to `MyDisk-GeoSearch-IR-CS410/docs/handoffs/2026-12-04-goal-4-independent-human-relevance-grading.md`.
- **Overwriting checked-in `evaluation/results/` or merged `evaluation/results/profiles/`** → deferred until Isaac reviews the Tier 2 before/after benchmark numbers.
- **Pushing branch / opening GitHub PR** → deferred until Isaac inspects the finished local branch and PR summary doc.

---

## Implementation Phases

### Phase 0: Sync Repo, Cut Feature Branch, and Capture Baseline

**Objective:** Start from the latest upstream `main` on a clean local feature branch and lock baseline 25-topic metrics for comparison.

**Tasks:**
1. Inside `GeoSearch-IR-CS410`, run `git status -sb` and `git fetch origin`.
2. Verify working tree is clean; if `origin/main` has advanced (e.g., Swarvanu's `food_profile_based_eval` or Suman's UI PR merged), fast-forward local `main` (`git merge --ff-only origin/main`). Note any newly merged files affecting evaluation (`evaluation/run_profiles.py`, `src/webapp/app.py`).
3. Create and switch to `git checkout -b isaac/data-cleaning-prep`.
4. Activate `~/.cs410/venv` (`source /Users/isaacsimms/.cs410/venv/bin/activate`) and run existing tests (`python -m unittest discover -s tests -v`) to confirm baseline green.
5. Capture baseline metrics snapshot (copy `evaluation/results/metrics.json` — and `evaluation/results/profiles/all_profiles.json` if present on `main` — to `MyDisk-GeoSearch-IR-CS410/docs/research/baseline_metrics_pre_cleaning.json` for exact before/after diffing).

**Acceptance Criteria:**
- [ ] Local branch is `isaac/data-cleaning-prep` branched from latest `origin/main`; `main` is unmodified.
- [ ] All baseline unit tests pass.
- [ ] Baseline metrics JSON snapshot is saved under `MyDisk-GeoSearch-IR-CS410/docs/research/`.

---

### Phase 1: Tier 1 Display & Format Cleanup (TDD — Commit 1)

**Objective:** Eliminate all `b"..."` byte-string literals (including UTF-8 `\x..` escapes), `"nan, City, State"` addresses, and literal `\n` review escapes across the derived JSONL, GeoJSON, and KML files without altering BM25 attribute semantics.

**Tasks:**
1. **Red (TDD):** Create `tests/test_data_cleaning.py` covering:
   - Byte-literal decoding of apostrophe names (`b"Rubio's"`, `b"Ming's Table"`), single-quoted byte literals (`b'...'`), UTF-8 hex escapes (`b"1408 Rue de l'\xc3\x89glise"`, `b"L'\xc3\x8ele-Perrot"`), plain ASCII strings (pass-through), `None`/`NaN` inputs, and malformed `b"` strings (graceful fallback without raising).
   - NaN/empty address formatting (`format_address(None/nan, "Las Vegas", "NV") == "Las Vegas, NV"` vs. normal street address).
   - Review newline unescaping (`"line1\\n\\nline2"` → clean whitespace without literal `\\n`).
   - Run `python -m unittest discover -s tests -v` and confirm the new tests fail.
2. **Green (TDD):**
   - Implement a small, focused cleaning module (e.g., `src/text_cleaning.py` with `decode_byte_literal`, `format_address`, `clean_review_text`).
   - Wire it into `src/scripts/prepare_lucene_docs.py` (`name`, `address`, `city`, `review`) and `src/geo/create_geojson_from_pose.py` (`name`, `address`, `city`, preserving `SCALAR_ATTRS` boolean types and ensuring `python src/geo/create_geojson_from_pose.py` works directly from repo root).
   - Run `python -m unittest discover -s tests -v` and confirm all tests pass.
3. **Regenerate & Audit Tier 1 Derived Artifacts:**
   - Run `python -m src.scripts.prepare_lucene_docs --input src/resources --output data`.
   - Run `python src/geo/create_geojson_from_pose.py`.
   - Run `python src/geo/create_kml_from_geojson.py`.
   - Rebuild Lucene index: `python -m src.text.bm25_search --rebuild`.
   - Run a verification one-liner confirming: 13,144 docs in JSONL & GeoJSON, **0** byte-literal `name`/`address`/`city` values, **0** `\x` escape remnants in decoded fields, **0** `"nan,"` addresses, **0** literal `\n` in `contents`, and `git diff src/resources/restaurant_reviews.csv` is empty.
4. **Commit 1:** Commit the Tier 1 code, tests, and regenerated `data/restaurants.jsonl`, `src/resources/restaurant_reviews.geojson`, `src/resources/restaurant_reviews.kml` on `isaac/data-cleaning-prep`.

**Acceptance Criteria:**
- [ ] All unit tests (existing + `tests/test_data_cleaning.py`) pass.
- [ ] `restaurants.jsonl`, `restaurant_reviews.geojson`, and `restaurant_reviews.kml` regenerated with 13,144 records and 0 byte-literal/NaN-address/literal-`\n` defects.
- [ ] `python src/geo/create_geojson_from_pose.py` succeeds when invoked directly from repo root.
- [ ] `src/resources/restaurant_reviews.csv` has zero diff.
- [ ] Tier 1 changes are isolated in Commit 1 on `isaac/data-cleaning-prep`.

---

### Phase 2: Tier 2 BM25 `contents` Cleanup (TDD + Benchmark Gate — Commit 2)

**Objective:** Fix `build_contents()` representation defects via TDD, measure exact 25-topic (and profile, if merged) MAP@10 and NDCG@10 impact against baseline, and include Commit 2 only if the benchmark gate passes.

**Tasks:**
1. **Red (TDD):** Extend `tests/test_data_cleaning.py` with tests for `build_contents()`:
   - Cleaned venue `name` is present in `contents`.
   - `RestaurantsDelivery=True` emits a delivery phrase; `False`/`None` emits nothing for delivery.
   - `OutdoorSeating`, `GoodForKids`, `RestaurantsTakeOut`, `RestaurantsReservations`, `RestaurantsGoodForGroups`, and valet parking emit positive phrases only when `True` — `False` and `None` do **not** emit `"outdoor seating: no."`, `"good for kids: no."`, `"takeout: no."`, `"reservations: no."`, etc.
   - Empty/unparseable `attributes` (`""`, `nan`) do not crash and do not emit false amenity terms.
   - Run tests and confirm new tests fail.
2. **Green (TDD):** Update `build_contents()` in `src/scripts/prepare_lucene_docs.py` until all tests pass.
3. **Regenerate & Run Before/After Benchmark (into `MyDisk-GeoSearch-IR-CS410/`):**
   - Run `python -m src.scripts.prepare_lucene_docs --input src/resources --output data`.
   - Rebuild Lucene index: `python -m src.text.bm25_search --rebuild`.
   - Run `python -m evaluation.run --output "/Users/isaacsimms/Desktop/repos/MCS-UIUC/Text Information Systems - CS410/Programming/MyDisk-GeoSearch-IR-CS410/docs/research/tier2_eval_output"` (does **not** touch checked-in `evaluation/results/`).
   - If `evaluation/run_profiles.py` is present on `main`, also run it to an isolated output folder under `MyDisk-GeoSearch-IR-CS410/docs/research/` (or capture profile metrics without modifying checked-in files).
   - Compare baseline vs. Tier 2 aggregate and per-topic MAP@10 & NDCG@10 (especially `PH05`, `CH01`, `PH02`, `PI02`, `LV03`, `LV04`, `CH03`, `PI05`).
4. **Gate Decision:**
   - **If net MAP@10 and NDCG@10 improve without major per-topic regressions:** Commit Tier 2 code, tests, and updated `data/restaurants.jsonl` as Commit 2 on `isaac/data-cleaning-prep`. Do **not** overwrite checked-in `evaluation/results/` yet — note exact deltas and pause for Isaac's sign-off.
   - **If metrics regress or fail the gate:** Revert Tier 2 changes in `GeoSearch-IR-CS410` (returning cleanly to Commit 1 + rebuilding the Tier 1 Lucene index), and record the full Tier 2 experiment results in `MyDisk-GeoSearch-IR-CS410/docs/misc/pr-data-cleaning-summary.md` explaining why Tier 2 was held back.

**Acceptance Criteria:**
- [ ] All Tier 2 TDD unit tests pass.
- [ ] Before/after 25-topic comparison JSON and per-topic delta table are saved under `MyDisk-GeoSearch-IR-CS410/docs/research/`.
- [ ] Checked-in `evaluation/results/` remains untouched pending Isaac's review.
- [ ] Commit 2 is either cleanly committed (gate passed) or cleanly reverted back to Commit 1 (gate failed).

---

### Phase 3: Full Local Verification & PR-Style Summary Deliverable

**Objective:** Prove end-to-end runtime health across tests, CLI, and Flask webapp, and write the PR-style summary markdown document.

**Tasks:**
1. Run full test suite: `python -m unittest discover -s tests -v`.
2. Run CLI smoke tests under `~/.cs410/venv`:
   - `python -m src.scripts.run_hybrid_query --query 'pizza' --latitude 36.12 --longitude -115.17` — confirm previously corrupted hits (`Giovanni's Hole In The Wall`, `Da' Crust Pizza and Kitchen`, `Rocco's NY Pizza & Pasta`) render cleanly without `b"..."`.
   - Query a venue/city with decoded UTF-8 characters (e.g., Montreal/Quebec address or `L'Île-Perrot`) to verify accented characters render properly.
3. Run Flask webapp smoke test (using Flask's test client against `src.webapp.app` — no lingering background daemon needed):
   - `GET /api/restaurants` returns HTTP 200, 13,144 items, 0 `b"..."` names, and valid boolean amenity fields.
   - `GET /api/search?query=pizza&lat=36.12&lon=-115.17` (or profile param if Suman's UI PR merged) returns HTTP 200 with clean venue names in both rankings.
4. Confirm `git status -sb` shows clean working tree on `isaac/data-cleaning-prep`, `src/resources/restaurant_reviews.csv` untouched, and nothing pushed.
5. Write `MyDisk-GeoSearch-IR-CS410/docs/misc/pr-data-cleaning-summary.md` (short, PR-ready format):
   - Summary of what changed and why (Tier 1 + Tier 2 outcome)
   - Verified before/after data-quality counts
   - Verified before/after 25-topic benchmark numbers (and note whether checked-in `evaluation/results/` should be regenerated)
   - Corpus audit findings retained intentionally (`is_open == 0`: 3,726 rows [28.3%]; 4 near-duplicate `(name, address, city)` groups; 231 empty `attributes` dicts; 833–1,309 missing per evaluated amenity)
   - Exact verification commands run & outcomes
   - Reminder for teammates to run `python -m src.text.bm25_search --rebuild` if Tier 2 is merged.
6. Update this plan's `## Progress` checklist and frontmatter `status`/`updated`.

**Acceptance Criteria:**
- [ ] All unit tests, CLI smoke checks, and Flask API checks pass under `~/.cs410/venv`.
- [ ] `git diff main -- src/resources/restaurant_reviews.csv` is empty; no commits on `main`; no `git push`.
- [ ] `MyDisk-GeoSearch-IR-CS410/docs/misc/pr-data-cleaning-summary.md` exists and contains actual verified counts, benchmark deltas, and audit notes.

---

## Testing Strategy

- **Runtime:** Always activate `/Users/isaacsimms/.cs410/venv/bin/activate` before running Python/Lucene commands (sets `JAVA_HOME=/Users/isaacsimms/.cs410/jdk`). Commands invoking `~/.cs410/venv` access paths outside the repo workspace and may need sandbox bypass.
- **TDD Suite (`tests/test_data_cleaning.py`):**
  - Unit-test byte-literal decoding (apostrophes, single quotes, UTF-8 hex escapes like `\xc3\x89` / `\xc3\x8e`, passthrough ASCII, `None`/`NaN`, malformed strings).
  - Unit-test NaN address formatting and review `\\n` normalization.
  - Unit-test `build_contents()` positive-only amenity emission, `RestaurantsDelivery`, cleaned `name` inclusion, and missing/malformed `attributes`.
- **Regression Suite:** `python -m unittest discover -s tests -v` (existing 8 tests in `tests/test_hybrid_search.py` and `tests/test_webapp.py` + new cleaning tests).
- **End-to-End Smoke Checks:** CLI `run_hybrid_query`, Flask test client `/api/restaurants` & `/api/search`, and `evaluation.run` 25-topic comparison.

---

## Reference Files

- `GeoSearch-IR-CS410/src/resources/restaurant_reviews.csv` — immutable raw source (13,144 rows).
- `GeoSearch-IR-CS410/src/scripts/prepare_lucene_docs.py` — builds `data/restaurants.jsonl` (`build_contents` at lines 46–86).
- `GeoSearch-IR-CS410/src/geo/create_geojson_from_pose.py` — builds `src/resources/restaurant_reviews.geojson`.
- `GeoSearch-IR-CS410/src/geo/create_kml_from_geojson.py` — builds `src/resources/restaurant_reviews.kml`.
- `GeoSearch-IR-CS410/src/text/bm25_search.py` — builds/queries `geosearch_work/index` (`--rebuild`).
- `GeoSearch-IR-CS410/src/search/adapters.py` — `load_jsonl_metadata` contract.
- `GeoSearch-IR-CS410/src/webapp/app.py` — Flask webapp consuming GeoJSON, JSONL, and Lucene index.
- `GeoSearch-IR-CS410/evaluation/run.py` & `evaluation/topics.tsv` — 25-topic benchmark runner (`--output` flag supported).
- `GeoSearch-IR-CS410/tests/test_hybrid_search.py` & `tests/test_webapp.py` — existing regression tests.

---

## Progress

- [x] **Phase 0:** Sync repo (`git fetch`), cut `isaac/data-cleaning-prep`, verify baseline tests, save baseline metrics snapshot.
- [x] **Phase 1:** Implement Tier 1 cleanup via `/tdd`, regenerate JSONL/GeoJSON/KML, rebuild index, verify 0 display/format defects, create Commit 1.
- [x] **Phase 2:** Implement Tier 2 `build_contents()` cleanup via `/tdd`, run before/after 25-topic eval into `MyDisk-GeoSearch-IR-CS410/docs/research/`, evaluate gate (Commit 2 or revert), pause for sign-off before overwriting `evaluation/results/`.
- [x] **Phase 3:** Run full local verification (unittest + CLI + Flask test client), write `MyDisk-GeoSearch-IR-CS410/docs/misc/pr-data-cleaning-summary.md`, update plan status.

---

## Cold-start

> Read `/Users/isaacsimms/Desktop/repos/MCS-UIUC/Text Information Systems - CS410/Programming/MyDisk-GeoSearch-IR-CS410/docs/artifacts/geosearch-ir-data-cleaning.md` and continue from the plan. Honor Constraints and Key Decisions; do not re-open them. Start at the first incomplete Progress item (Phase 0). Do not implement until I explicitly say to execute the plan; confirm readiness and flag any blockers first.
