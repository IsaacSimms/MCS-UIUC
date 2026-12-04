# GeoSearch-IR Catch-Up, Role Scoping, and Local Setup

**Date:** 2026-12-04
**Type:** onboarding
**Environment / Systems:** macOS (arm64), Python 3.12.16, Temurin JDK 21 (`~/.cs410/`), Pyserini 2.4.0, Lucene, Flask 3.1.3, `rtree` 1.4.1, `geopy` 2.5.0, `simplekml` 1.3.6
**People / Teams:** Isaac Simms (`isimms2`), Taeyang Song (`taeyang4`), Swarvanu Sanyal (`ssanyal4`), Suman Mookherjee (`sumanm2`) — CS 410 Fall 2026

## TL;DR
Reviewed team chat and git history for `GeoSearch-IR-CS410` to clarify Isaac's remaining evaluation role ahead of the Dec 10 deadline, stood up and verified the full local runtime inside the existing `~/.cs410/` course environment, scaffolded a companion docs tree under `MyDisk-GeoSearch-IR-CS410/docs/`, and ignored the nested project repo in `MCS-UIUC/.gitignore`.

## Context & Goal
Isaac needed to catch up on the CS 410 group project (`taeyang-uiuc/GeoSearch-IR-CS410`), determine what part of his evaluation role remained open after teammates stepped in, get the local environment running cleanly using the existing CS 410 MP environment, and prepare concrete next steps for an agent-assisted analysis pass.

## Key Points Explored
- **Role evolution:** `algo_and_work_distribution.md` originally assigned Isaac evaluation dataset prep and evaluation. Because the Dec 10 deadline approached, Taeyang built the 25-topic evaluation harness on `main` (`evaluation/run.py`, `evaluation/topics.tsv`, `evaluation/score_human.py`) and Swarvanu added a 3-profile evaluation (`lazy`/`moderate`/`foodie`) plus PDF report on `origin/food_profile_based_eval` (`evaluation/run_profiles.py`, `evaluation/report.py`). In commit `da1b84c`, Taeyang explicitly kept Isaac's role in `README.md` as: cleaning/preparing evaluation data, assessing results for strengths/failure cases, and proposing improvements.
- **Open gaps in evaluation:**
  - Independent human relevance grading is still pending on both `main` (`evaluation/results/judging_pool.tsv`, 753 pairs, 3-mile radius) and `origin/food_profile_based_eval` (three 250-pair profile sheets at 10/20/25-mile radii).
  - Data quality issue spotted in live output and `judging_pool.tsv`: raw Python byte-string literals appear in venue names/addresses (e.g., `b"Ming's Table"`, `b"Giovanni's Hole In The Wall"`).
  - Ranking issue spotted in `src/search/hybrid_search.py` (`_normalize_bm25_scores`): min-max normalization over top candidates stretched a 0.046 BM25 spread (`1.734–1.780`) across `[0, 1]` in the `pizza` smoke test, letting a 16 km restaurant (*Bistro Pizza*) outrank restaurants 300 m (*Social Life Pizza*) and 623 m (*Di Fara Pizza*) away.
  - Evaluation methodology caveats: `main`'s proxy rubric ignores distance within 3 miles; `origin/food_profile_based_eval` pools only each profile's top 10 (single-system pool, inflating MAP@10) and also uses a distance-blind proxy rubric inside the radius.
- **Environment reuse:** `Programming/Remove-Environment.md` confirmed that all CS 410 MP dependencies (Temurin JDK 21 + Python 3.12 venv with Pyserini, pandas, Flask, matplotlib) live self-contained in `~/.cs410/`.
- **Cloud agent vs. local execution & nested Git repo:** A cloud agent cannot access both the untracked nested repo (`GeoSearch-IR-CS410`) and `MyDisk-GeoSearch-IR-CS410` or the prebuilt `~/.cs410/` environment. Leaving `GeoSearch-IR-CS410` unignored inside `MCS-UIUC` risked accidentally staging a broken gitlink.

## Decisions & Outcomes
- **Installed missing geo packages in `~/.cs410/venv`:** Ran `/Users/isaacsimms/.cs410/venv/bin/pip install --no-cache-dir rtree geopy simplekml` (`rtree==1.4.1`, `geopy==2.5.0`, `geographiclib==2.1`, `simplekml==1.3.6`). Nothing was installed globally, preserving single-command cleanup (`rm -rf ~/.cs410`).
- **Built Lucene BM25 index:** Ran `python -m src.text.bm25_search --build-only` with `~/.cs410/venv` active; indexed all 13,144 documents at `GeoSearch-IR-CS410/geosearch_work/index` (gitignored).
- **Verified tests and live pipeline:**
  - `python -m unittest discover -s tests -v` — 8/8 passed.
  - `python -m src.scripts.run_hybrid_query --query pizza --latitude 36.12 --longitude -115.17 --json` — succeeded end-to-end with Pyserini 2.4.0 + JDK 21 + R-tree.
- **Drafted team check-in message:** Advised confirming availability for the weekend recording and asking whether to grade `food_profile_based_eval` (once merged) or `main` before bulk-grading rows.
- **Scaffolded personal docs tree:** Created `MyDisk-GeoSearch-IR-CS410/docs/{artifacts,recaps,handoffs,checks,research,misc}/` with `.gitkeep` files.
- **Updated parent `.gitignore`:** Added `Text Information Systems - CS410/Programming/GeoSearch-IR-CS410/` to `MCS-UIUC/.gitignore`; verified via `git status` that `GeoSearch-IR-CS410/` is ignored while `MyDisk-GeoSearch-IR-CS410/` stays trackable.

## Open Questions / Next Steps
- Await teammate confirmation on which branch/judging pool (`food_profile_based_eval` vs. `main`) to use for independent human relevance grading and what weekend time works for the tutorial video recording.
- Execute the evaluation work outlined in the companion handoff doc: data quality audit, per-topic failure-case analysis, read-only normalization/ranking improvement benchmarks, and draft evaluation writeup.

## Artifacts
- `MCS-UIUC/.gitignore` — updated to ignore nested `GeoSearch-IR-CS410/` repo.
- `MyDisk-GeoSearch-IR-CS410/docs/` — scaffolded six-leaf docs tree (`artifacts`, `recaps`, `handoffs`, `checks`, `research`, `misc`).
- `MyDisk-GeoSearch-IR-CS410/docs/handoffs/2026-12-04-geosearch-ir-evaluation-analysis.md` — forward-looking implementation handoff for the next session.
- `GeoSearch-IR-CS410/geosearch_work/index` — locally built 13,144-doc Lucene index (gitignored).
- `GeoSearch-IR-CS410/README.md`, `algo_and_work_distribution.md`, `grading_criteria.txt`, `evaluation/run.py`, `evaluation/score_human.py`, `src/search/hybrid_search.py` — inspected (unmodified).
