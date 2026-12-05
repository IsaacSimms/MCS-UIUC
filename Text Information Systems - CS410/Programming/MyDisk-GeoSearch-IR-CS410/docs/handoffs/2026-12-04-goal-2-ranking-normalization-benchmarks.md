# Implementation — Thread Handoff Document

> **Handoff Mode: Implementation**
> **Receiving agent job: Resume and continue**

---

### 1. Thread Purpose
Execute **Goal 2 (Ranking / BM25 Normalization & Distance-Decay Benchmarks)** of Isaac Simms's (`isimms2`) CS 410 `GeoSearch-IR-CS410` evaluation workstream (due **Thu Dec 10, 2026**). Run reproducible, read-only local benchmarks against the existing Lucene index and R-tree to back Isaac's *"Propose improvements based on the evaluation findings"* role (`README.md` line 44) with hard numbers comparing alternative BM25 normalizations, distance-decay scales, weight sweeps, and distance-aware utility metrics.

---

### 2. Stack & Environment
- **OS / Hardware:** macOS arm64.
- **Course Runtime (`~/.cs410/`):**
  - Python `3.12.16` venv: `/Users/isaacsimms/.cs410/venv` (`source /Users/isaacsimms/.cs410/venv/bin/activate` sets `JAVA_HOME=/Users/isaacsimms/.cs410/jdk`).
  - Installed packages: `pyserini==2.4.0`, `pandas==3.1.1`, `Flask==3.1.3`, `matplotlib==3.11.2`, `numpy==2.5.5`, `scipy==1.18.1`, `scikit-learn==1.9.1`, `rtree==1.4.1`, `geopy==2.5.0`, `simplekml==1.3.6`.
- **Project Repo:** `/Users/isaacsimms/Desktop/repos/MCS-UIUC/Text Information Systems - CS410/Programming/GeoSearch-IR-CS410`
  - Prebuilt Lucene BM25 index (13,144 docs, gitignored): `GeoSearch-IR-CS410/geosearch_work/index`
- **Personal Docs / Output Repo:** `/Users/isaacsimms/Desktop/repos/MCS-UIUC/Text Information Systems - CS410/Programming/MyDisk-GeoSearch-IR-CS410`

---

### 3A. What Was Accomplished
1. Verified live hybrid search via `source ~/.cs410/venv/bin/activate && python -m src.scripts.run_hybrid_query --query 'pizza' --latitude 36.12 --longitude -115.17`.
2. Spotted a concrete ranking bug in `src/search/hybrid_search.py:235-244` (`_normalize_bm25_scores`):
   - Min-max scaling over the top candidate pool (`candidate_limit=50`) stretched a tiny **0.046** BM25 spread (`1.7335–1.7796`, ~2.5% relative difference) across the full `[0, 1]` range.
   - As a result, *Bistro Pizza* (`bm25=1.780`, **16,026 m** away, `spatial=0.136`, `final=0.784`) ranked **#1** ahead of *Social Life Pizza* (`bm25=1.746`, **300 m** away, `spatial=0.963`, `final=0.444`) and *Di Fara Pizza* (`bm25=1.734`, **623 m** away, `spatial=0.925`, `final=0.231`).
3. Verified `main` baseline metrics (`evaluation/results/metrics.json`): `hybrid` (`MAP@10=0.7385`, `NDCG@10=0.8347`) trails `radius_bm25` (`MAP@10=0.7384`, `NDCG@10=0.8399`) on NDCG@10 because the proxy rubric ignores distance within 3 miles and min-max scaling distorts narrow BM25 spreads.
4. Scoped data cleaning separately in `MyDisk-GeoSearch-IR-CS410/docs/artifacts/geosearch-ir-data-cleaning.md`.

---

### 4A. Current State
- **GeoSearch-IR-CS410:** Clean on `main`; `geosearch_work/index` is built and queryable.
- **No benchmark script or experiment table exists yet** under `MyDisk-GeoSearch-IR-CS410/docs/research/`.
- Check whether `isaac/data-cleaning-prep` has already been executed (and whether `geosearch_work/index` reflects raw or cleaned `restaurants.jsonl`) before recording which index version your benchmarks ran against.

---

### 5. Key Decisions & Rationale

| Decision | Rationale |
|----------|-----------|
| Run all ranking experiments **read-only** via standalone script in `MyDisk-GeoSearch-IR-CS410/` | Do not edit `src/search/hybrid_search.py` on `main` without team sign-off; read-only benchmarks prove improvement safely without breaking teammates' UI or tests. |
| Measure **both** IR relevance (MAP@10, NDCG@10) and **spatial quality** (mean/median top-k distance in meters, distance-weighted NDCG) | Standard distance-blind proxy qrels inside the radius structurally hide proximity gains; showing both metrics tells the true spatio-textual story. |
| Include the concrete `pizza` smoke-test case study (`36.12, -115.17`) alongside the 25-topic suite | Makes the min-max distortion immediately intuitive for the final report and tutorial presentation. |

---

### 6. Blockers & Open Questions
- **Upstream merges:** Run `git fetch origin` first to check if `evaluation/run_profiles.py` (`lazy` 10 mi, `moderate` 20 mi, `foodie` 25 mi) is merged on `main`, so you can benchmark the exact profile parameters (`scale = radius` vs. fixed decay scale) used by the team.
- **Sandbox boundary:** Running `~/.cs410/venv/bin/python` with Pyserini/JDK accesses `/Users/isaacsimms/.cs410/`, which is outside the repo workspace and requires sandbox bypass when run via terminal tools.

---

### 7. Next Steps (Ordered)
1. Check repo branch/commit state (`git -C GeoSearch-IR-CS410 status -sb && git -C GeoSearch-IR-CS410 log -n 3 --oneline`) and record the exact commit hash + whether `geosearch_work/index` is baseline or post-data-cleaning.
2. Write a standalone, read-only Python experiment script in `MyDisk-GeoSearch-IR-CS410/docs/research/run_ranking_benchmarks.py` that imports `GeoSearch-IR-CS410`'s R-tree, Lucene searcher, and `evaluation/topics.tsv` without modifying any repo files.
3. Run Experiment Suite 1 — **BM25 Normalization Comparison** (across the 25 topics at 3 mi AND across the 3 user profiles at 10/20/25 mi, plus the `pizza` case study at `36.12, -115.17`):
   - Baseline: current `min-max` normalization over `candidate_limit=50`
   - Candidate A: `score / max_score` (preserves relative BM25 ratios; prevents 2.5% spreads from mapping to `[0, 1]`)
   - Candidate B: `bm25 / (bm25 + c)` or z-score/sigmoid normalization (optional)
   - Candidate C: Reciprocal Rank Fusion (`RRF`, e.g., `k=60`) combining BM25 rank and distance rank
   - Record: `MAP@10`, `NDCG@10`, mean/median top-5 and top-10 distance (m), and concrete top-5 rankings on `pizza` and top failure topics.
4. Run Experiment Suite 2 — **Distance Decay Scale & Weight Sensitivity**:
   - Compare decay scales (`1 mi`, `2 mi`, `3 mi`, `5 mi`, and profile `radius` = 10/20/25 mi) across `(bm25_weight, spatial_weight)` pairs (`0.75/0.25`, `0.50/0.50`, `0.25/0.75`).
   - Test specifically whether setting `scale = radius` (25 mi for `foodie`) flattens spatial differentiation compared to a fixed scale (e.g., 3–5 mi).
5. Run Experiment Suite 3 — **Distance-Aware Graded Utility Check**:
   - Compute a distance-discounted graded NDCG@10 (e.g., scaling relevance gain by proximity within the radius) to show how `hybrid` vs. `radius_bm25` and `min-max` vs. `score / max_score` behave when closer relevant restaurants are actually preferred over 2.9-mile ones.
6. Optional (if fast): Check BM25 `(k1, b)` sensitivity (currently `k1=0.9, b=0.4` in `src/text/bm25_search.py:16`) using LuceneSearcher's runtime `set_bm25(k1, b)` — zero re-indexing needed!
7. Save structured results (JSON + readable markdown tables, plus optional matplotlib chart if helpful) to `MyDisk-GeoSearch-IR-CS410/docs/research/ranking_benchmarks.md` and `ranking_benchmarks.json`.

---

### 8. Must-Knows for the New Thread
- **Always activate `~/.cs410/venv`** (`source /Users/isaacsimms/.cs410/venv/bin/activate`) before running Pyserini/Lucene commands.
- **Do NOT modify `GeoSearch-IR-CS410` source files** in this thread; if a normalization improvement proves clearly superior and Isaac later wants it as a PR, that is a separate approval.
- Remember: `src/text/bm25_search.py` builds the Lucene index once, and `LuceneSearcher.set_bm25(k1, b)` can test `(k1, b)` changes at query time without rebuilding `geosearch_work/index`.
- Do not install global pip packages; `matplotlib`, `numpy`, `scipy`, `pandas`, `pyserini`, `rtree`, `geopy` are already in `~/.cs410/venv`.

---

### 9. Relevant Artifacts
- `GeoSearch-IR-CS410/src/search/hybrid_search.py` — `_normalize_bm25_scores()` (lines 235–244), `exponential_distance_decay()`, `search_restaurants()`.
- `GeoSearch-IR-CS410/src/text/bm25_search.py` — BM25 parameters (`k1=0.9, b=0.4` at line 16) and `TermInSetQuery` docid filtering.
- `GeoSearch-IR-CS410/evaluation/run.py` & `evaluation/topics.tsv` — 25-topic benchmark runner.
- `origin/food_profile_based_eval:evaluation/run_profiles.py` — 3-profile weights/radii (`lazy`, `moderate`, `foodie`).
- `MyDisk-GeoSearch-IR-CS410/docs/artifacts/geosearch-ir-data-cleaning.md` — sibling data-cleaning plan.
- `MyDisk-GeoSearch-IR-CS410/docs/handoffs/2026-12-04-goal-1-failure-case-and-methodology-analysis.md` — companion failure-case analysis.
- `MyDisk-GeoSearch-IR-CS410/docs/handoffs/2026-12-04-goal-3-draft-evaluation-report.md` — downstream report consumer.
