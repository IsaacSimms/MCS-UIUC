# Implementation — Thread Handoff Document

> **Handoff Mode: Implementation**
> **Receiving agent job: Resume and continue**

---

### 1. Thread Purpose
Execute **Goal 1 (Failure-Case & Evaluation Methodology Analysis)** of Isaac Simms's (`isimms2`) CS 410 `GeoSearch-IR-CS410` evaluation workstream (project due **Thu Dec 10, 2026**). Produce a rigorous, venue-level diagnosis of why hybrid retrieval ties or loses to `radius_bm25` on 17 of 25 topics on `main` (and why specific topics collapse), alongside a quantified critique of evaluation-methodology biases across both `main` and Swarvanu's `food_profile_based_eval` 3-profile harness.

---

### 2. Stack & Environment
- **OS / Hardware:** macOS arm64.
- **Course Runtime (`~/.cs410/`):**
  - Python `3.12.16` venv: `/Users/isaacsimms/.cs410/venv` (`source /Users/isaacsimms/.cs410/venv/bin/activate` sets `JAVA_HOME=/Users/isaacsimms/.cs410/jdk`).
  - Installed packages: `pyserini==2.4.0`, `pandas==3.1.1`, `Flask==3.1.3`, `matplotlib==3.11.2`, `numpy==2.5.5`, `scipy==1.18.1`, `scikit-learn==1.9.1`, `rtree==1.4.1`, `geopy==2.5.0`, `simplekml==1.3.6`.
- **Project Repo:** `/Users/isaacsimms/Desktop/repos/MCS-UIUC/Text Information Systems - CS410/Programming/GeoSearch-IR-CS410`
  - Remote: `origin` = `https://github.com/taeyang-uiuc/GeoSearch-IR-CS410`.
  - Last observed state: `main` @ `cee61da` (clean), `origin/food_profile_based_eval` @ `7acc65c` (Swarvanu stated Fri 7:16 am he would merge PR #1 into `main` within hours).
- **Personal Docs / Output Repo:** `/Users/isaacsimms/Desktop/repos/MCS-UIUC/Text Information Systems - CS410/Programming/MyDisk-GeoSearch-IR-CS410`

---

### 3A. What Was Accomplished
1. Verified local runtime, 13,144-doc Lucene index (`geosearch_work/index`), and all 8 unit tests.
2. Audited `src/resources/restaurant_reviews.csv` and `src/scripts/prepare_lucene_docs.py` (all 13,144 rows):
   - 2,534 names (19.28%), 36 addresses, 2 cities have raw Python `b"..."` literals (261 with `\x..` UTF-8 escapes).
   - 11,785 reviews (89.7%) contain literal `\\n`.
   - 43 empty/NaN addresses become `"nan, City, State"` in `data/restaurants.jsonl`.
   - `build_contents()` omits `RestaurantsDelivery` (despite delivery topics `PH02`, `PI02`), omits venue `name`, emits `"<amenity>: no."` boilerplate on non-matching restaurants, and coerces 833–1,309 missing amenities per field (plus 231 empty `attributes` dicts) to `"no"`.
   - 3,726 rows (28.3%) have `is_open == 0`; 4 duplicate `(name, address, city)` groups exist; 0 duplicate `business_id`s.
3. Identified top failure topics in `evaluation/results/metrics.json` (`main`):
   - `PH05` (*kid friendly american restaurant*): `radius_bm25 = 0.000`, `hybrid = 0.000`, `distance = 0.374` NDCG@10.
   - `CH01` (*american diner*): `distance = 0.565` beats `radius_bm25 = 0.441` and `hybrid = 0.414`.
   - Largest `hybrid` NDCG@10 drops vs. `radius_bm25`: `LV03` (`-0.112`), `CH03` (`-0.095`), `PI01` (`-0.081`), `LV04` (`-0.043` NDCG / `-0.130` AP), `PI05` (`-0.041`).
4. Finalized a separate data-cleaning execution plan at `MyDisk-GeoSearch-IR-CS410/docs/artifacts/geosearch-ir-data-cleaning.md` (not yet executed).

---

### 4A. Current State
- **GeoSearch-IR-CS410:** Clean on `main`; Swarvanu's `food_profile_based_eval` and Suman's profile UI changes may have been merged since Dec 4 morning — run `git fetch origin` first.
- **No failure-case analysis script or findings document exists yet** in `MyDisk-GeoSearch-IR-CS410/docs/research/`.
- All read-only data needed for this analysis already exists in `evaluation/results/` on `main` and `origin/food_profile_based_eval:evaluation/results/profiles/` (or merged `main`).

---

### 5. Key Decisions & Rationale

| Decision | Rationale |
|----------|-----------|
| Keep this session read-only on `GeoSearch-IR-CS410` | Save analysis scripts and output markdown under `MyDisk-GeoSearch-IR-CS410/docs/research/` so this work never collides with teammates' merges or the data-cleaning branch. |
| Analyze **both** `main` (3-mile 4-method Cranfield pool) and `food_profile_based_eval` (3-profile 10/20/25-mile pools) | Team is merging the 3-profile harness into `main`, and comparing both exposes methodology biases clearly. |
| Cite concrete venues (names, distances, labels, attribute values, review snippets) | Generic commentary is weak for a CS 410 report; venue-level evidence proves each root cause. |

---

### 6. Blockers & Open Questions
- **Upstream merge status:** Check `git fetch origin` to see if `food_profile_based_eval` is already merged into `origin/main` or still on `origin/food_profile_based_eval` (readable via `git show` either way).
- **Data-cleaning branch status:** Check if `MyDisk-GeoSearch-IR-CS410/docs/misc/pr-data-cleaning-summary.md` or `MyDisk-GeoSearch-IR-CS410/docs/research/tier2_eval_output/` already exists; if so, note pre- vs. post-cleaning differences where relevant.
- **Sandbox boundary:** Standard `python3` suffices for JSON/CSV inspection (sandboxed); only Pyserini/Lucene queries require `~/.cs410/venv` (outside workspace, needs sandbox bypass).

---

### 7. Next Steps (Ordered)
1. Run `git -C "/Users/isaacsimms/Desktop/repos/MCS-UIUC/Text Information Systems - CS410/Programming/GeoSearch-IR-CS410" fetch origin` and inspect whether `evaluation/results/profiles/` is now on `main` or still on `origin/food_profile_based_eval`.
2. Write a read-only Python analysis script under `MyDisk-GeoSearch-IR-CS410/docs/research/` (or scratch) that loads:
   - `evaluation/topics.tsv`, `evaluation/results/{metrics.json,runs.json,proxy_qrels.json,judging_pool.tsv}`
   - `src/resources/restaurant_reviews.geojson` and `data/restaurants.jsonl`
   - `evaluation/results/profiles/{all_profiles.json,{lazy,moderate,foodie}/{metrics,runs,qrels}.json}` (from `main` or `git show origin/food_profile_based_eval:...`)
3. Produce **Per-Topic Ground-Truth Coverage** across all 25 topics: count total eligible venues in the corpus matching `label` and `label + attribute` at 3 mi (`main`) and 10 / 20 / 25 mi (`lazy` / `moderate` / `foodie`).
4. Run **Deep Failure-Case Breakdown** on the worst 6–8 topics (`PH05`, `CH01`, `LV03`, `LV04`, `CH03`, `PI01`, `PI05`, plus `PH02`/`PI02` delivery topics):
   - Print top-10 `radius_bm25` vs. `hybrid` venues with `name`, `distance_m`, `label`, target `attribute` value, proxy grade, and review snippet/explanation.
   - Categorize every failure into explicit root causes (e.g., `"<amenity>: no."` BM25 noise, omitted `RestaurantsDelivery`, omitted venue `name`, missing amenity metadata causing false grade 1 vs. 2, min-max BM25 score distortion overriding distance, coarse Yelp cuisine labels, cross-cuisine review mentions).
5. Quantify **Evaluation Methodology Biases**:
   - **Distance-blind proxy rubric inside radius (`main` & profiles):** Measure average rank/distance of grade-2 venues promoted vs. demoted by `hybrid`, showing how closer relevant venues receive zero extra proxy credit.
   - **Single-system top-10 pooling (`evaluation/run_profiles.py`):** Show exact pool size per topic (`<= 10`) vs. `main`'s 4-system Cranfield pool (753 pairs / ~30 per topic) and quantify how single-system pooling inflates MAP@10 and penalizes `lazy` vs. `foodie` by construction.
6. Save structured findings to `MyDisk-GeoSearch-IR-CS410/docs/research/failure_case_and_methodology_analysis.md` (tables + concrete venue examples ready for Goal 3's report).

---

### 8. Must-Knows for the New Thread
- **Do NOT modify `GeoSearch-IR-CS410` files** in this goal — keep all scripts and markdown outputs inside `MyDisk-GeoSearch-IR-CS410/`.
- **Do NOT install global Python packages**; use stdlib `python3` or `/Users/isaacsimms/.cs410/venv/bin/python`.
- `GeoSearch-IR-CS410/` is gitignored inside `MCS-UIUC/.gitignore`, so ignore-aware search tools run from `MCS-UIUC` will skip it unless explicitly targeted at `GeoSearch-IR-CS410`.
- Remember the team's Friday chat consensus: `bm25` (corpus-wide) and `distance` only baselines were dropped in `food_profile_based_eval` in favor of 3 user profiles (`lazy`, `moderate`, `foodie`), so frame the critique constructively as methodology limitations and opportunities for human validation.

---

### 9. Relevant Artifacts
- `GeoSearch-IR-CS410/evaluation/{topics.tsv,run.py,score_human.py}` — `main` 25-topic eval harness.
- `GeoSearch-IR-CS410/evaluation/results/{metrics.json,runs.json,proxy_qrels.json,judging_pool.tsv}` — `main` outputs.
- `origin/food_profile_based_eval:evaluation/{run_profiles.py,report.py}` & `evaluation/results/profiles/` — 3-profile harness & outputs.
- `GeoSearch-IR-CS410/src/scripts/prepare_lucene_docs.py` — `build_contents()` source of several text-matching failures.
- `GeoSearch-IR-CS410/src/search/hybrid_search.py` — `_normalize_bm25_scores()` (lines 235–244).
- `MyDisk-GeoSearch-IR-CS410/docs/artifacts/geosearch-ir-data-cleaning.md` — sibling data-cleaning plan.
- `MyDisk-GeoSearch-IR-CS410/docs/handoffs/2026-12-04-goal-3-draft-evaluation-report.md` — downstream consumer of this analysis.
