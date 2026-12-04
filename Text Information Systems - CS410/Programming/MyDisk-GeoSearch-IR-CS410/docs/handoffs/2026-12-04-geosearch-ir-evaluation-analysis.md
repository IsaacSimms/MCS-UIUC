# Implementation — Thread Handoff Document

> **Handoff Mode: Implementation**
> **Receiving agent job: Resume and continue**

---

### 1. Thread Purpose
Resume Isaac Simms's (`isimms2`) evaluation workstream for the CS 410 final project (`GeoSearch-IR-CS410`, due **Thu Dec 10, 2026**). The local runtime, Lucene index, and unit tests are already verified; this session should execute the branch-independent evaluation analysis (data quality audit, failure-case analysis, read-only improvement benchmarks, and a draft evaluation writeup) so Isaac has concrete, publication-ready findings and code/report deliverables ready once teammates confirm which judging pool to use for human grading.

---

### 2. Stack & Environment
- **OS / Hardware:** macOS arm64.
- **Course Runtime (`~/.cs410/`):**
  - Python `3.12.16` venv at `/Users/isaacsimms/.cs410/venv`
  - Temurin JDK 21 at `/Users/isaacsimms/.cs410/jdk` (`JAVA_HOME` is exported by `source ~/.cs410/venv/bin/activate`)
  - Key packages in venv: `pyserini==2.4.0`, `pandas==3.1.1`, `Flask==3.1.3`, `matplotlib==3.11.2`, `numpy==2.5.5`, `scipy==1.18.1`, `scikit-learn==1.9.1`, `rtree==1.4.1`, `geopy==2.5.0`, `simplekml==1.3.6`
- **Project Repo (nested Git repo, ignored by `MCS-UIUC`):**
  `/Users/isaacsimms/Desktop/repos/MCS-UIUC/Text Information Systems - CS410/Programming/GeoSearch-IR-CS410`
  - Remote: `origin` = `https://github.com/taeyang-uiuc/GeoSearch-IR-CS410`
  - Checked-out branch: `main` at `cee61da` (clean working tree)
  - Remote feature branch: `origin/food_profile_based_eval` at `7acc65c` (Swarvanu's PR #1; 3-profile eval + PDF report)
- **Personal Working / Docs Folder (tracked in `MCS-UIUC`):**
  `/Users/isaacsimms/Desktop/repos/MCS-UIUC/Text Information Systems - CS410/Programming/MyDisk-GeoSearch-IR-CS410`
  - Docs root: `MyDisk-GeoSearch-IR-CS410/docs/` (`artifacts/`, `recaps/`, `handoffs/`, `checks/`, `research/`, `misc/`)

---

### 3A. What Was Accomplished
1. Mapped team work division from `algo_and_work_distribution.md`, `README.md` (commit `da1b84c`), and team chat:
   - **Isaac's documented role (`README.md` lines 40–45):**
     1. Clean and prepare data for retrieval evaluation.
     2. Assess and analyze evaluation results to identify strengths and failure cases.
     3. Propose improvements based on the evaluation findings.
   - **Independent human grading** is explicitly marked *"pending"* in `README.md` on both `main` and `origin/food_profile_based_eval`.
2. Installed missing geo dependencies (`rtree`, `geopy`, `simplekml`) into `~/.cs410/venv` with `--no-cache-dir` (nothing installed globally).
3. Built the 13,144-document Lucene BM25 index at `GeoSearch-IR-CS410/geosearch_work/index` via `python -m src.text.bm25_search --build-only`.
4. Verified all 8 unit tests pass (`python -m unittest discover -s tests -v`).
5. Verified live end-to-end hybrid retrieval via `python -m src.scripts.run_hybrid_query --query pizza --latitude 36.12 --longitude -115.17 --json`.
6. Added `Text Information Systems - CS410/Programming/GeoSearch-IR-CS410/` to `MCS-UIUC/.gitignore` and scaffolded `MyDisk-GeoSearch-IR-CS410/docs/`.

---

### 4A. Current State
- **GeoSearch-IR-CS410 (`main` @ `cee61da`):** Clean, unmodified, index built, tests passing.
- **Preliminary anomalies already spotted (ready for systematic quantification):**
  1. **Byte-string corruption in data:** Raw Python byte-literal strings appear in restaurant names/addresses (e.g., `b"Ming's Table"` in `evaluation/results/judging_pool.tsv:10`, and 3 of the top 20 `pizza` smoke-test hits: `b"Giovanni's Hole In The Wall"`, `b"Da' Crust Pizza and Kitchen"`, `b"Rocco's NY Pizza & Pasta"`).
  2. **Min-max BM25 distortion in `src/search/hybrid_search.py:235-244` (`_normalize_bm25_scores`):** Min-max scaling over the top candidate pool stretched a tiny 0.046 BM25 spread (`1.7335–1.7796`, ~2.5% difference) across the full `[0, 1]` range in the `pizza` smoke test. As a result, *Bistro Pizza* (`bm25=1.780`, **16,026 m** away, `spatial=0.136`, `final=0.784`) ranked #1 ahead of *Social Life Pizza* (`bm25=1.746`, **300 m** away, `spatial=0.963`, `final=0.444`) and *Di Fara Pizza* (`bm25=1.734`, **623 m** away, `spatial=0.925`, `final=0.231`).
  3. **Main benchmark vs. hybrid reranking (`evaluation/results/metrics.json`):** Hybrid (`MAP@10=0.7385`, `NDCG@10=0.8347`) tied or underperformed `radius_bm25` (`MAP@10=0.7384`, `NDCG@10=0.8399`) on 17 of 25 topics (8 wins, 9 ties, 8 losses; e.g., `LV03`, `LV04`).
  4. **Proxy-grading & pooling biases:**
     - `main` (`evaluation/run.py`): Proxy grades treat distance strictly as binary `<= 3 mi` vs. `> 3 mi`, so distance reranking inside 3 miles gets zero credit from proxy qrels.
     - `origin/food_profile_based_eval` (`evaluation/run_profiles.py`): Pools only a single profile's top 10 results (no multi-system Cranfield pool), inflating MAP@10 (~0.88+ for `lazy`), and uses a distance-blind proxy rubric inside each profile's radius (penalizing `lazy`'s 0.75 spatial weight relative to `foodie`'s 0.75 BM25 weight by construction).
- **Pending external input:** Isaac messaged the team asking whether to run human grading against `food_profile_based_eval` (once merged) or `main`, and confirming weekend availability for the tutorial video. Also note Suman planned to push web-app profile changes and Swarvanu planned an end-to-end test on Dec 4 (`git fetch` before cutting any branch on `GeoSearch-IR-CS410`).

---

### 5. Key Decisions & Rationale

| Decision | Rationale |
|----------|-----------|
| Do **not** bulk-grade `judging_pool.tsv` yet | `main` has 753 pairs (3-mile radius); `origin/food_profile_based_eval` has three 250-pair profile sheets (10/20/25-mile radii). Wait for team confirmation so effort isn't wasted on the wrong sheet. |
| Keep all packages inside `~/.cs410/venv` with `--no-cache-dir` | Matches `Programming/Remove-Environment.md` so Isaac can delete the entire course environment with `rm -rf ~/.cs410` after the semester. |
| Keep `GeoSearch-IR-CS410` `main` untouched until ready to open a feature branch PR | Team agreed on feature branches + squash-merged PRs to `main`. Keep scratch scripts and draft analysis docs in `MyDisk-GeoSearch-IR-CS410/` until ready to submit a PR. |
| Run analysis locally (not via cloud agent) | Both folders and the prebuilt `~/.cs410/` JDK/Pyserini/Lucene setup already exist locally; `GeoSearch-IR-CS410` is a separate gitignored repo. |

---

### 6. Blockers & Open Questions
- **Which judging pool is canonical?** Waiting on Swarvanu/Taeyang to confirm `food_profile_based_eval` (3 profiles) vs. `main` (4-method 3-mile pool) before starting manual human relevance grading.
- **Upstream repo updates:** Suman and Swarvanu are landing profile-UI changes and merging PR #1 around Dec 4. Run `git -C GeoSearch-IR-CS410 fetch --all` before opening any PR branch.
- **Sandbox boundary for `~/.cs410/venv`:** Running `~/.cs410/venv/bin/python` or `source ~/.cs410/venv/bin/activate` accesses files outside the `MCS-UIUC` workspace and requires sandbox bypass when running via `run_command`.

---

### 7. Next Steps (Ordered)

1. **Run a Data Quality Audit (read-only script, save output under `MyDisk-GeoSearch-IR-CS410/docs/research/`):**
   - Inspect `GeoSearch-IR-CS410/src/resources/restaurant_reviews.csv`, `data/restaurants.jsonl`, `src/resources/restaurant_reviews.geojson`, and `src/scripts/prepare_lucene_docs.py`.
   - Quantify:
     - Exact count and percentage of rows with `b"..."` / `b'...'` byte-string literals in `name`, `address`, `city`, `review`, and `contents` (and identify the upstream cause in `prepare_lucene_docs.py` or the source CSV).
     - Missing/null/unknown rates for each attribute tested by `evaluation/topics.tsv` (`OutdoorSeating`, `GoodForKids`, `RestaurantsTakeOut`, `RestaurantsDelivery`, `RestaurantsReservations`) and how many venues have reviews mentioning an amenity even when the structured attribute is missing/null.
     - Duplicate `business_id`, duplicate `(name, address)`, missing coordinates, and literal `\n` escapes.
     - Ground-truth topic coverage: for each of the 25 topics in `evaluation/topics.tsv`, count total in-radius venues matching `label` and `label + attribute` at 3 mi (`main`) and 10 / 20 / 25 mi (`food_profile_based_eval`).

2. **Run Quantitative & Qualitative Failure-Case Analysis (both `main` and `origin/food_profile_based_eval`):**
   - Load `evaluation/results/metrics.json`, `runs.json`, and `proxy_qrels.json` on `main`, plus `git show origin/food_profile_based_eval:evaluation/results/profiles/all_profiles.json` (and per-profile `runs.json`/`qrels.json`).
   - Identify the worst-performing topics and the largest drops where `hybrid` loses to `radius_bm25` (e.g., `LV03`, `LV04`, and others).
   - Inspect the actual top-10 ranked restaurants and their review text/labels/distances for the top 5–6 failure cases to categorize failure modes (e.g., review cross-mentions of other cuisines, missing amenity metadata causing false-negative proxy grade 1 vs. 2, min-max BM25 score distortion overriding proximity, coarse Yelp category labels).
   - Document the two evaluation-methodology limitations quantitatively: (a) distance-blind proxy rubric inside the radius on both branches, and (b) single-system top-10 pooling in `origin/food_profile_based_eval:evaluation/run_profiles.py` (showing how pool size = 10 forces artificial recall/MAP inflation compared to multi-system pooling).

3. **Run Read-Only Improvement Benchmarks (back up "propose improvements" with numbers):**
   - Write a standalone experiment script (in `MyDisk-GeoSearch-IR-CS410/` or scratch—do **not** modify `GeoSearch-IR-CS410` `main` yet) that uses the existing Lucene index (`geosearch_work/index`) and R-tree via `~/.cs410/venv` to compare:
     - **BM25 normalization:** Current `min-max` over `candidate_limit=50` vs. `score / max_score` vs. Reciprocal Rank Fusion (RRF) — inspect both aggregate MAP@10/NDCG@10 and concrete distance-vs-relevance shifts on `pizza` and the 25 topics (including average distance of top-k results).
     - **Distance decay scale & weights:** Sensitivity across decay scales (e.g., 1 mi, 3 mi, 5 mi vs. profile radius) and `(bm25_weight, spatial_weight)` pairs, noting whether `scale = radius` (25 mi for `foodie`) flattens spatial differentiation.
     - **BM25 `(k1, b)` tuning** (optional if fast—currently `k1=0.9, b=0.4` in `src/text/bm25_search.py:16`) and whether cleaning `b"..."` literals affects tokenization/display.
     - **Distance-aware graded proxy check:** Show how hybrid vs. `radius_bm25` looks if closer relevant venues receive higher ideal utility, illustrating why independent human grading is essential.

4. **Draft the Evaluation & Results Analysis Report:**
   - Write a clean, structured markdown report in `MyDisk-GeoSearch-IR-CS410/docs/misc/evaluation_analysis_draft.md` (ready to move into `GeoSearch-IR-CS410/docs/` on a feature branch PR later) containing:
     1. Data Quality Audit & Cleaning Recommendations
     2. Retrieval Evaluation Results (summary of `main` and 3-profile results)
     3. Per-Topic Failure-Case Analysis (concrete examples with venue names, distances, labels, and root causes)
     4. Evaluation Methodology Critique (proxy-grade bias, single-system pooling caveat, why human grading is needed)
     5. Proposed Improvements with Experimental Evidence (normalization fix, byte-string cleanup, decay/pooling fixes)
     6. **Placeholder section/table** for Independent Human Relevance Grading (`evaluation/score_human.py` output once teammates confirm which pool to grade).

5. **Prepare PR & Presentation Inputs (only after teammates reply / `git fetch`):**
   - Pull latest `main` (after PR #1 and Suman's check-in), create a feature branch on `GeoSearch-IR-CS410`, add the finalized analysis doc + any approved fixes (e.g., `b"..."` cleanup, normalization fix if team agrees) + completed human-graded `judging_pool.tsv` and `score_human.py` results, and open a PR.
   - Contribute Isaac's bullets for the required **work-division slide** (Campuswire #401) and coordinate on the Dec 10 tutorial video submission.

---

### 8. Must-Knows for the New Thread
- **Activating the environment:** Always run Python commands inside `GeoSearch-IR-CS410` after `source /Users/isaacsimms/.cs410/venv/bin/activate` (which sets `JAVA_HOME` for Pyserini/Lucene). Because `~/.cs410/` is outside the workspace, commands invoking it need sandbox bypass.
- **Workspace search caveat:** `GeoSearch-IR-CS410/` is now in `MCS-UIUC/.gitignore`, so ignore-aware search tools run from `MCS-UIUC` will skip it unless explicitly targeted at the `GeoSearch-IR-CS410` path.
- **No direct commits to `GeoSearch-IR-CS410` `main`:** Team convention is feature branch + squash-merge PR. Keep exploratory scripts and drafts inside `MyDisk-GeoSearch-IR-CS410/` until Isaac asks to apply changes to `GeoSearch-IR-CS410`.
- **No global pip installs:** If any extra package is ever needed, install into `/Users/isaacsimms/.cs410/venv/bin/pip` with `--no-cache-dir` only (and confirm first).
- **Course grading context (`grading_criteria.txt`):** Project = 30% of course grade; software code + documentation = 65% (45% code, 20% docs covering usage + implementation); tutorial presentation = 20% (due **Thu Dec 10, 2026**, targeting weekend Dec 5–6). All members need visible, substantive contributions.

---

### 9. Relevant Artifacts
- `GeoSearch-IR-CS410/README.md` — current team roles (Isaac at lines 40–45), setup, benchmark table.
- `GeoSearch-IR-CS410/src/search/hybrid_search.py` — core hybrid ranker; `_normalize_bm25_scores` at lines 235–244.
- `GeoSearch-IR-CS410/src/scripts/prepare_lucene_docs.py` — builds `data/restaurants.jsonl` from CSV.
- `GeoSearch-IR-CS410/src/text/bm25_search.py` — Lucene indexing (`k1=0.9, b=0.4`) and `TermInSetQuery` docid filtering.
- `GeoSearch-IR-CS410/evaluation/run.py`, `evaluation/score_human.py`, `evaluation/topics.tsv` — `main` 25-topic eval harness.
- `GeoSearch-IR-CS410/evaluation/results/{metrics.json,runs.json,proxy_qrels.json,judging_pool.tsv}` — `main` benchmark artifacts (ungraded `human_grade` column).
- `origin/food_profile_based_eval:evaluation/{run_profiles.py,report.py}` and `evaluation/results/profiles/` — Swarvanu's 3-profile eval branch (not yet merged to `main`).
- `GeoSearch-IR-CS410/geosearch_work/index` — locally built 13,144-doc Lucene index (gitignored, ready to query).
- `MyDisk-GeoSearch-IR-CS410/docs/recaps/2026-12-04-geosearch-ir-onboarding-and-setup.md` — companion recap of this thread.
- `Programming/Remove-Environment.md` — documents `~/.cs410/` layout and cleanup procedure.
