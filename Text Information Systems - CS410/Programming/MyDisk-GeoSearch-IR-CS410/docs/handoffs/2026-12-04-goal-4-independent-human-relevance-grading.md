# Implementation — Thread Handoff Document

> **Handoff Mode: Implementation**
> **Receiving agent job: Resume and continue**

---

### 1. Thread Purpose
Execute **Goal 4 (Independent Human Relevance Grading)** of Isaac Simms's (`isimms2`) CS 410 `GeoSearch-IR-CS410` evaluation workstream (due **Thu Dec 10, 2026**). Once teammates merge their open PRs into `main` (and data cleaning is settled), help Isaac efficiently complete human relevance judgments on the canonical `judging_pool.tsv` sheet(s), score the saved runs with `evaluation/score_human.py` (or the profile equivalent), and compare proxy vs. human MAP@10 and NDCG@10 for the final report and PR.

---

### 2. Stack & Environment
- **OS / Hardware:** macOS arm64.
- **Course Runtime (`~/.cs410/`):**
  - Python `3.12.16` venv: `/Users/isaacsimms/.cs410/venv` (`source /Users/isaacsimms/.cs410/venv/bin/activate` exports `JAVA_HOME`).
  - Note: `evaluation/score_human.py` uses Python stdlib only (`csv`, `json`, `math`, `statistics`, `pathlib`) — no Lucene/Pyserini needed to score completed TSVs.
- **Project Repo:** `/Users/isaacsimms/Desktop/repos/MCS-UIUC/Text Information Systems - CS410/Programming/GeoSearch-IR-CS410`
- **Personal Docs / Output Repo:** `/Users/isaacsimms/Desktop/repos/MCS-UIUC/Text Information Systems - CS410/Programming/MyDisk-GeoSearch-IR-CS410`

---

### 3A. What Was Accomplished
1. Confirmed independent human relevance grading is explicitly marked *"pending"* in `README.md` (lines 38, 126, 149) on both `main` and `origin/food_profile_based_eval`.
2. Confirmed team alignment from Friday Dec 4 chat:
   - Taeyang (`Fri 6:29 am`): Merge all open PRs and separate branches into `main` first, then run evaluation once everything is merged.
   - Swarvanu (`Fri 7:16 am`): Confirmed he will merge `food_profile_based_eval` into `main` shortly after a quick test and asked Isaac to own the overall evaluation of the merged work.
3. Identified the two judging-pool layouts in the repo:
   - `main`: `evaluation/results/judging_pool.tsv` — **753 rows** across 25 topics (3-mile radius, 4-system Cranfield pool, system names/ranks omitted), scored directly by `python -m evaluation.score_human <completed.tsv>`.
   - `origin/food_profile_based_eval`: three profile sheets at `evaluation/results/profiles/{lazy,moderate,foodie}/judging_pool.tsv` (**250 rows each**, 750 total across 10/20/25-mile radii).

---

### 4A. Current State
- **Blocked until upstream merges & data-cleaning decision land on `main`:**
  1. Run `git fetch origin` in `GeoSearch-IR-CS410` to confirm whether `food_profile_based_eval` and Suman's profile UI PR are merged into `origin/main`.
  2. Check whether Isaac's data-cleaning branch (`isaac/data-cleaning-prep`) updated `evaluation/results/` (if Tier 2 `build_contents()` changes were adopted, the judging pool must be regenerated *before* grading so `runs.json` matches the pool).
- **No human grades have been filled yet** — intentionally deferred to avoid wasting manual effort on stale sheets.

---

### 5. Key Decisions & Rationale

| Decision | Rationale |
|----------|-----------|
| Do **not** start bulk human grading until `origin/main` has teammates' merges and data-cleaning pool status is settled | Grading 750+ rows on a pre-merge or pre-cleaning pool wastes hours if rankings change. |
| Keep human grades genuinely independent (blind to system names/ranks and scoring weights) | Taeyang and Swarvanu both explicitly emphasized avoiding evaluation bias; `judging_pool.tsv` is already blinded by design. |
| Grade with clear, documented rubric rules (accounting for cuisine match, requested amenity in metadata OR review text, and practical proximity) | Directly fixes the two main flaws of the automated proxy rubric (distance-blindness inside radius and false-negative missing amenity metadata). |

---

### 6. Blockers & Open Questions
- **Blocker 1 — Upstream merge confirmation:** Verify `git fetch origin` shows Swarvanu's `food_profile_based_eval` (and Suman's UI changes) merged into `origin/main`.
- **Blocker 2 — Canonical pool choice:** Confirm with Isaac (based on what landed on `main`) whether to grade:
  - `evaluation/results/judging_pool.tsv` (753 pairs, 4-system 3-mile pool — directly enables `radius_bm25` vs. `hybrid` comparison via `score_human.py`),
  - `evaluation/results/profiles/{lazy,moderate,foodie}/judging_pool.tsv` (three 250-pair profile sheets — note deduplicating shared `(topic, venue_id)` pairs across profiles reduces unique pairs to grade!), or
  - Both (deduplicated unique `(topic, venue_id)` set mapped back to each sheet's distance/profile rubric).
- **Blocker 3 — Profile scoring helper:** Check whether `evaluation/score_human.py` on merged `main` supports the 3-profile `runs.json` layout or needs a small extension / companion script to score profile human judgments.

---

### 7. Next Steps (Ordered)
1. Run `git -C "/Users/isaacsimms/Desktop/repos/MCS-UIUC/Text Information Systems - CS410/Programming/GeoSearch-IR-CS410" fetch origin` and check `git log --oneline -n 10 origin/main` + check `evaluation/results/` and `evaluation/results/profiles/` to confirm what is canonical on `main`.
2. Check if Isaac's data-cleaning plan (`MyDisk-GeoSearch-IR-CS410/docs/artifacts/geosearch-ir-data-cleaning.md`) regenerated `evaluation/results/` — if Tier 2 was adopted and `evaluation/results/` was not regenerated yet, flag that before grading.
3. Confirm with Isaac which pool(s) to grade and agree on the explicit **Human Grading Rubric** (0 = irrelevant/wrong cuisine/too far for intent; 1 = right cuisine & reasonable distance, amenity missing/unconfirmed; 2 = right cuisine, strong proximity for intent/profile, and amenity confirmed via metadata or review evidence).
4. Build a **lightweight helper workflow** (in `MyDisk-GeoSearch-IR-CS410/`) to make Isaac's manual grading fast and accurate without leaking system names or ranks:
   - Deduplicate unique `(topic, venue_id)` pairs if grading multiple sheets.
   - Surface each venue's cleaned `name`, `address`, `distance_m`, `label`, target `attribute`, and top matching review excerpts alongside the topic query (blind to rank/system).
   - Auto-check formatting, completeness (zero blank `human_grade` cells), and valid `{0, 1, 2}` values.
5. Once Isaac completes the grades, run `python -m evaluation.score_human <completed-judgments.tsv>` (and profile scoring if applicable) and generate a **Proxy vs. Human Comparison Table** (MAP@10, NDCG@10, agreement rate / Cohen's kappa, and top disagreements explaining why human grades diverge from proxy grades).
6. Save the completed judgments and comparison summary under `MyDisk-GeoSearch-IR-CS410/docs/research/` (and prepare them to plug into Goal 3's `evaluation_analysis_draft.md` and Isaac's final PR branch).

---

### 8. Must-Knows for the New Thread
- **Never fabricate or auto-fill "human" grades and pass them off as manual Isaac judgments.** You may build tooling to surface review evidence, highlight obvious out-of-radius/wrong-cuisine cases for Isaac to confirm, and validate/score his TSV, while keeping Isaac in the loop as the actual human judge.
- **Check `evaluation/score_human.py`** before scoring so the completed TSV matches its exact column names (`topic`, `venue_id`, ..., `human_grade`) and expected `runs.json` path.
- **No direct commits to `GeoSearch-IR-CS410` `main`**; keep work in `MyDisk-GeoSearch-IR-CS410/` until Isaac is ready to put the final judgments + report onto a feature branch PR.
- **Deadline:** Final project submission + Media Space tutorial video due **Thu Dec 10, 2026** (team aiming to wrap up over the Dec 5–6 weekend).

---

### 9. Relevant Artifacts
- `GeoSearch-IR-CS410/evaluation/score_human.py` — human-judgment scorer for `main`'s `runs.json`.
- `GeoSearch-IR-CS410/evaluation/results/judging_pool.tsv` — `main`'s 753-pair ungraded judging sheet.
- `origin/food_profile_based_eval:evaluation/results/profiles/{lazy,moderate,foodie}/judging_pool.tsv` — 3-profile ungraded judging sheets (250 pairs each).
- `GeoSearch-IR-CS410/data/restaurants.jsonl` & `src/resources/restaurant_reviews.geojson` — review text and structured attributes for venue evidence.
- `MyDisk-GeoSearch-IR-CS410/docs/artifacts/geosearch-ir-data-cleaning.md` — data-cleaning plan (check whether Tier 2 changed rankings before grading).
- `MyDisk-GeoSearch-IR-CS410/docs/handoffs/2026-12-04-goal-3-draft-evaluation-report.md` — report containing the placeholder section for these human-graded results.
