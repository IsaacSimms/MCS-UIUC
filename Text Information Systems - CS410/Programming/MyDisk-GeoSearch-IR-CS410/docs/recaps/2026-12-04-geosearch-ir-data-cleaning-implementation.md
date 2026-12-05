# GeoSearch-IR Data Cleaning & BM25 Corpus Prep Implementation

**Date:** 2026-12-04
**Type:** implementation
**Environment / Systems:** macOS arm64, `/Users/isaacsimms/.cs410/venv` (Python 3.12.16, Pyserini 2.4.0, Temurin JDK 21), `GeoSearch-IR-CS410` (local branch `isaac/data-cleaning-prep` from `main` @ `cee61da`)

## TL;DR

Executed the full data-cleaning and BM25 corpus-prep plan on local branch `isaac/data-cleaning-prep` in two TDD commits without modifying the raw source CSV (`src/resources/restaurant_reviews.csv`) or checked-in `evaluation/results/`. Tier 1 eliminated all byte-literal, unwrapped UTF-8 `\x..` hex-escape, NaN-address, and literal `\n` defects across `restaurants.jsonl`, `restaurant_reviews.geojson`, and `restaurant_reviews.kml`; Tier 2 updated `build_contents()` and decisively passed the 25-topic benchmark gate (`hybrid` MAP@10 `+0.0275`, NDCG@10 `+0.0518`, 13W/10T/2L).

## Context & Goal

Implement [geosearch-ir-data-cleaning.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Text%20Information%20Systems%20-%20CS410/Programming/MyDisk-GeoSearch-IR-CS410/docs/artifacts/geosearch-ir-data-cleaning.md) against `GeoSearch-IR-CS410`, produce the isolated benchmark comparison and PR summary artifacts under `MyDisk-GeoSearch-IR-CS410/docs/`, and verify all local runtime surfaces (unittest, Pyserini/Lucene CLI, Flask API) before any push or PR.

## Key Points Explored

- **Upstream sync:** `git fetch origin` showed `origin/main` still at `cee61da` (`origin/food_profile_based_eval` advanced to `f140c0c` but had not merged yet).
- **Unwrapped UTF-8 hex escapes discovered during CSV audit:** Beyond the wrapped `b"..."` literals (2,534 names, 36 addresses, 2 cities; 15 with `\x..`), the raw CSV also contained unwrapped `\x..` UTF-8 escapes whose `b'...'` wrapper had been stripped upstream—**179 names**, **72 addresses**, **576 cities** (e.g., `Montr\xc3\xa9al`), and **1,654 reviews** (e.g., `caf\xc3\xa9`, `d\xc3\xa9cor`)—plus 1 unwrapped `\'` (`Rudy\'s`). All decoded cleanly as UTF-8 with 0 errors.
- **Lucene CLI flag:** `python -m src.text.bm25_search --rebuild` enters an interactive prompt unless `--build-only` is passed.
- **Tier 2 scope & benchmark gate design:**
  - Non-boolean defaults (`price: unknown.`, `noise: unknown.`, fallback `ambience: casual.`) were left as-is because none of the 25 evaluation topics query those fields.
  - Gate judged on net MAP@10 and NDCG@10 gains on both `hybrid` and `radius_bm25`, positive per-topic win/loss balance, and absence of sharp single-topic regressions.

## Decisions & Outcomes

- **Commit 1 (`1a29e9b`) — Tier 1 Display & Format Cleanup:**
  - Created `src/text_cleaning.py` (`decode_byte_literal`, `format_address`, `clean_review_text`) and `tests/test_data_cleaning.py` (TDD red-green).
  - Wired into `src/scripts/prepare_lucene_docs.py` and `src/geo/create_geojson_from_pose.py` (with repo-root `sys.path` guard for direct script execution).
  - Regenerated `data/restaurants.jsonl`, `src/resources/restaurant_reviews.geojson`, and `src/resources/restaurant_reviews.kml` (all 13,144 `business_id`s and GeoJSON boolean `SCALAR_ATTRS` intact; **0** byte-literal, raw `\x..`, `"nan,"`, or literal `\n` defects).
- **Commit 2 (`a7f74f0`) — Tier 2 BM25 `contents` Cleanup (Gate Passed):**
  - Updated `build_contents()` in `src/scripts/prepare_lucene_docs.py` to include cleaned venue `name`, add positive-only `RestaurantsDelivery`, emit positive-only boolean amenity phrases without `"<amenity>: no."` boilerplate, and preserve `True`/`False`/`None` via `parse_bool_attr()`.
  - Rebuilt Lucene index and ran isolated 25-topic eval against baseline:
    - `hybrid`: MAP@10 `0.7385 → 0.7660` (`+0.0275`), NDCG@10 `0.8347 → 0.8865` (`+0.0518`); per-topic NDCG@10 **13W / 10T / 2L** (worst drop `-0.038` on `TO03`).
    - `radius_bm25`: MAP@10 `0.7384 → 0.7689` (`+0.0304`), NDCG@10 `0.8399 → 0.8899` (`+0.0501`); per-topic NDCG@10 **13W / 9T / 3L**.
    - Largest `hybrid` gains on targeted amenity queries: `PI04` (`+0.274` NDCG), `PH05` (`0.000 → 0.274` NDCG), `LV03` (`+0.266` NDCG), `CH03` (`+0.209` NDCG), `PH02` (`+0.184` AP), `PI02` (`+0.109` AP), `TO02` (`+0.093` NDCG).
- **Full local verification passed:** 22/22 unit tests (`python -m unittest discover -s tests -v`), CLI `run_hybrid_query` on `pizza` (Las Vegas) and `café` (Montreal), and Flask test client `/api/restaurants` (13,144 items, 0 dirty names) & `/api/search` (HTTP 200, 50 BM25 + 50 hybrid results). `src/resources/restaurant_reviews.csv` and `evaluation/results/` remain untouched; nothing pushed.

## Open Questions / Next Steps

- Review the local diff on `isaac/data-cleaning-prep` and `pr-data-cleaning-summary.md`, then decide whether to regenerate checked-in `evaluation/results/` before pushing and opening the PR.
- Coordinate with teammates if `food_profile_based_eval` merges to `main` first; teammates pulling Tier 2 should run `python -m src.text.bm25_search --rebuild --build-only`.

## Artifacts

- **Code & tests (`GeoSearch-IR-CS410`, branch `isaac/data-cleaning-prep`):**
  - `src/text_cleaning.py` (new, Commit `1a29e9b`)
  - `src/scripts/prepare_lucene_docs.py` (Commits `1a29e9b`, `a7f74f0`)
  - `src/geo/create_geojson_from_pose.py` (Commit `1a29e9b`)
  - `tests/test_data_cleaning.py` (new, 14 TDD tests across Commits `1a29e9b`, `a7f74f0`)
  - Regenerated derived files: `data/restaurants.jsonl`, `src/resources/restaurant_reviews.geojson`, `src/resources/restaurant_reviews.kml`
- **Docs & benchmark outputs (`MyDisk-GeoSearch-IR-CS410/docs/`):**
  - `docs/research/baseline_metrics_pre_cleaning.json` — baseline 25-topic metrics snapshot
  - `docs/research/tier2_eval_output/` — isolated Tier 2 `runs.json`, `proxy_qrels.json`, `metrics.json`, `judging_pool.tsv`
  - `docs/research/tier2_vs_baseline_comparison.json` & `docs/research/tier2_vs_baseline_deltas.md` — full aggregate & 25-topic delta tables
  - `docs/misc/pr-data-cleaning-summary.md` — ready-to-paste PR summary with verified counts, benchmark deltas, and corpus audit notes
  - `docs/artifacts/geosearch-ir-data-cleaning.md` — updated to `status: complete` with all phases checked off
