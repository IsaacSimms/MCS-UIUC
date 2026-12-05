# PR Summary: Data Cleaning & BM25 Corpus Prep (`isaac/data-cleaning-prep`)

## Summary

Cleans the derived corpus and geographic artifacts of `GeoSearch-IR-CS410` deterministically in the preprocessing scripts—leaving the raw source CSV (`src/resources/restaurant_reviews.csv`) untouched—in two isolated commits on `isaac/data-cleaning-prep` (branched from `main` @ `cee61da`):

1. **Commit 1 (`1a29e9b`) — Tier 1 Display & Format Cleanup:**
   - Added [`src/text_cleaning.py`](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Text%20Information%20Systems%20-%20CS410/Programming/GeoSearch-IR-CS410/src/text_cleaning.py) with `decode_byte_literal`, `format_address`, and `clean_review_text`.
   - Decodes wrapped Python byte literals (`b"..."` / `b'...'`) via `ast.literal_eval(...).decode("utf-8")` with graceful fallback, AND decodes unwrapped UTF-8 `\x..` hex escapes left over in the CSV (e.g., `Montr\xc3\xa9al` → `Montréal`, `B\xc3\xa2ton Rouge` → `Bâton Rouge`, `caf\xc3\xa9` → `café`) plus the single unwrapped `\'` escape (`Rudy\'s` → `Rudy's`).
   - Fixes `"nan, City, State"` addresses when street `address` is empty/NaN (`format_address` emits `"City, State"`).
   - Normalizes literal `\n` escapes in `review` to whitespace in `data/restaurants.jsonl`.
   - Wired into `src/scripts/prepare_lucene_docs.py` and `src/geo/create_geojson_from_pose.py` (with repo-root `sys.path` guard so direct `python src/geo/create_geojson_from_pose.py` execution works from repo root), preserving all 13,144 `business_id`s, coordinates, and GeoJSON `SCALAR_ATTRS` boolean types.
   - Regenerated `data/restaurants.jsonl`, `src/resources/restaurant_reviews.geojson`, and `src/resources/restaurant_reviews.kml`.

2. **Commit 2 (`a7f74f0`) — Tier 2 BM25 `contents` Representation Cleanup (Gate Passed):**
   - Updated `build_contents()` in `src/scripts/prepare_lucene_docs.py` to include cleaned venue `name`, emit `RestaurantsDelivery` when `True`, emit positive-only phrases for boolean amenities (`OutdoorSeating`, `RestaurantsGoodForGroups`, `GoodForKids`, `RestaurantsTakeOut`, `RestaurantsReservations`, `RestaurantsDelivery`, `valet` parking), remove `"<amenity>: no."` boilerplate that collapsed IDF, and preserve the `True` / `False` / `None` distinction via `parse_bool_attr()` without silently coercing missing attributes to `"no"`.
   - Left non-boolean defaults (`price: unknown.`, `noise: unknown.`, fallback `ambience: casual.`) untouched since none of the 25 evaluated topics query those fields.
   - Passed the 25-topic benchmark gate decisively (see below) and regenerated `data/restaurants.jsonl`.

---

## Verified Before / After Data-Quality Counts

Raw CSV (`src/resources/restaurant_reviews.csv`): **13,144 rows** — **untouched** (`git diff main -- src/resources/restaurant_reviews.csv` is empty).

| Artifact & Defect | Before | After |
|---|---:|---:|
| `restaurants.jsonl` — total documents (`business_id` parity) | 13,144 | 13,144 |
| `restaurants.jsonl` — `b"..."` byte-literal `name` | 2,534 | **0** |
| `restaurants.jsonl` — `b"..."` byte-literal street `address` | 27 | **0** |
| `restaurants.jsonl` — `"nan, ..."` missing-street `address` | 43 | **0** |
| `restaurants.jsonl` — raw `\x..` UTF-8 hex escapes (`name` / `address` / `contents`) | 190 / 637* / 1,654+ | **0 / 0 / 0** |
| `restaurants.jsonl` — literal `\n` sequences in `contents` | 11,785 | **0** |
| `restaurant_reviews.geojson` — total features | 13,144 | 13,144 |
| `restaurant_reviews.geojson` — `b"..."` byte literals (`name` / `address` / `city`) | 2,534 / 36 / 2 | **0 / 0 / 0** |
| `restaurant_reviews.geojson` — raw `\x..` hex escapes (`name` / `address` / `city`) | 190 / 75 / 577 | **0 / 0 / 0** |
| `restaurant_reviews.kml` — total placemarks | 13,144 | 13,144 |
| `restaurant_reviews.kml` — `b"..."` names / raw `\x..` escapes | present | **0 / 0** |

*\*Across the CSV, raw `\x..` escapes occurred both inside `b"..."` literals (11 names, 3 addresses, 1 city) and in rows whose `b'...'` wrapper had been stripped upstream (179 names, 72 addresses, 576 cities — e.g. `Montr\xc3\xa9al` — plus 1,654 reviews).*

---

## Verified Tier 2 Benchmark Comparison (25-Topic Proxy Eval)

Baseline snapshot: [`baseline_metrics_pre_cleaning.json`](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Text%20Information%20Systems%20-%20CS410/Programming/MyDisk-GeoSearch-IR-CS410/docs/research/baseline_metrics_pre_cleaning.json)  
Tier 2 isolated output: [`tier2_eval_output/metrics.json`](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Text%20Information%20Systems%20-%20CS410/Programming/MyDisk-GeoSearch-IR-CS410/docs/research/tier2_eval_output/metrics.json)  
Full per-topic breakdown: [`tier2_vs_baseline_deltas.md`](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Text%20Information%20Systems%20-%20CS410/Programming/MyDisk-GeoSearch-IR-CS410/docs/research/tier2_vs_baseline_deltas.md)

| Method | Baseline MAP@10 | Tier 2 MAP@10 | Delta MAP@10 | Baseline NDCG@10 | Tier 2 NDCG@10 | Delta NDCG@10 |
|---|---:|---:|---:|---:|---:|---:|
| **`hybrid`** | 0.7385 | **0.7660** | **+0.0275** | 0.8347 | **0.8865** | **+0.0518** |
| **`radius_bm25`** | 0.7384 | **0.7689** | **+0.0304** | 0.8399 | **0.8899** | **+0.0501** |
| `bm25` (unfiltered) | 0.0078 | 0.0069 | -0.0009 | 0.0196 | 0.0240 | +0.0044 |
| `distance` | 0.0631 | 0.0588 | -0.0042 | 0.1443 | 0.1333 | -0.0110 |

- **Per-topic Win / Tie / Loss (`hybrid`):** NDCG@10 **13W / 10T / 2L** (worst drop: `TO03` `-0.038`, `PI01` `-0.007`); AP@10 **11W / 10T / 4L**.
- **Per-topic Win / Tie / Loss (`radius_bm25`):** NDCG@10 **13W / 9T / 3L** (worst drop: `TO03` `-0.038`); AP@10 **10W / 9T / 6L**.
- **Notable topic gains (`hybrid`):**
  - `PI04` (*italian restaurant with outdoor seating*): AP `+0.211`, NDCG `+0.274` (`0.634 → 0.909`; `radius_bm25` NDCG `+0.485`)
  - `PH05` (*kid friendly american restaurant*): AP `0.000 → 0.086`, NDCG `0.000 → 0.274` (breaks baseline zero-collapse)
  - `LV03` (*mexican food with outdoor seating*): NDCG `+0.266` (`0.734 → 1.000`)
  - `CH03` (*kid friendly italian restaurant*): AP `+0.110`, NDCG `+0.209` (`0.729 → 0.939`)
  - `PH02` (*italian delivery*): AP `+0.184` (`0.695 → 0.878`), NDCG `+0.020`
  - `PI02` (*chinese delivery*): AP `+0.109` (`0.861 → 0.970`), NDCG `+0.026`
  - `TO02` (*italian dinner with reservations*): AP `+0.055`, NDCG `+0.093` (`0.907 → 1.000`)
- *Note on `distance` delta (`-0.0042` MAP / `-0.0110` NDCG):* `distance` returns the same nearest venues; its pooled metrics shift slightly only because Tier 2 brings additional relevant venues into the union judging pool (increasing the denominator).
- **Checked-in `evaluation/results/` status:** Intentionally **not overwritten yet** (`git diff main -- evaluation/results` is empty). Once approved (and coordinated with any incoming evaluation branch merges such as `food_profile_based_eval`), we can regenerate `evaluation/results/` with `python -m evaluation.run`.

---

## Corpus Audit Findings (Retained Intentionally)

All **13,144** `business_id`s are preserved for full parity across team branches and historical Yelp snapshot evaluations:

- **Closed venues (`is_open == 0`):** **3,726 rows (28.35%)** retained.
- **ID & near-duplicate checks:** **0** duplicate `business_id`s; **4** duplicate `(name, address, city)` groups (**9 rows** total) retained.
- **Missing / sparse `attributes`:** **231 rows** have empty or unparseable `attributes` dicts. Missing/null rates across the 5 evaluated boolean amenities:
  - `OutdoorSeating`: **1,309** (9.96%)
  - `RestaurantsDelivery`: **1,140** (8.67%)
  - `RestaurantsReservations`: **1,016** (7.73%)
  - `GoodForKids`: **903** (6.87%)
  - `RestaurantsTakeOut`: **833** (6.34%)

---

## Verification & Reproduction Commands

All checks passed locally under `/Users/isaacsimms/.cs410/venv`:

```bash
source /Users/isaacsimms/.cs410/venv/bin/activate

# 1. Regenerate derived artifacts & rebuild Lucene index
python -m src.scripts.prepare_lucene_docs --input src/resources --output data
python src/geo/create_geojson_from_pose.py
python src/geo/create_kml_from_geojson.py
python -m src.text.bm25_search --rebuild --build-only

# 2. Unit & TDD test suite (22/22 passed: 8 existing + 14 new cleaning/Tier 2 tests)
python -m unittest discover -s tests -v

# 3. CLI hybrid search smoke checks (clean apostrophe & UTF-8 accented names/addresses)
python -m src.scripts.run_hybrid_query --query 'pizza' --latitude 36.12 --longitude -115.17
python -m src.scripts.run_hybrid_query --query 'café' --latitude 45.50 --longitude -73.57

# 4. Isolated 25-topic benchmark (does not overwrite evaluation/results/)
python -m evaluation.run --output "/Users/isaacsimms/Desktop/repos/MCS-UIUC/Text Information Systems - CS410/Programming/MyDisk-GeoSearch-IR-CS410/docs/research/tier2_eval_output"
```

- **Flask test client checks:** `GET /api/restaurants` returned HTTP 200 with 13,144 items, 0 byte-literal names, 0 `\x..` escapes, and intact boolean amenity flags; `GET /api/search?query=pizza&lat=36.12&lon=-115.17` returned HTTP 200 with 50 BM25 and 50 hybrid results, all clean.

## Note for Teammates After Merge

Because Tier 2 updates `contents` in `data/restaurants.jsonl`, teammates pulling this branch should rebuild their local Lucene index before running CLI/Flask/evaluation scripts:

```bash
python -m src.text.bm25_search --rebuild --build-only
```
