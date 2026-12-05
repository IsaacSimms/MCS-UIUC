# PR and Group Chat Messages

## PR Message

This PR covers data cleaning, BM25 document updates, evaluation analysis, refreshed benchmark outputs, and unit tests. The diff looks large because regenerated derived files (`data/restaurants.jsonl`, GeoJSON, KML, and `evaluation/results/`) are checked in. The hand-written changes are limited to `src/text_cleaning.py`, `src/scripts/prepare_lucene_docs.py`, `src/geo/create_geojson_from_pose.py`, `tests/`, `docs/evaluation_analysis.md`, and `README.md`.

- Added `src/text_cleaning.py` to decode byte literals, fix escaped UTF-8 text, and remove `nan` addresses and literal `\n` escapes across `data/restaurants.jsonl`, GeoJSON, and KML, keeping all 13,144 restaurant IDs and leaving the source CSV unchanged.
- Added `docs/evaluation_analysis.md` covering system strengths, failure cases, a live API walkthrough, methodology limits, and a BM25 normalization proposal, and regenerated the 3-mile (`evaluation/results/`) and 3-profile (`evaluation/results/profiles/`) evaluation outputs.
- Completed independent human relevance grading over the judging pool (`evaluation/score_human.py`) and added the human-graded results alongside the proxy metrics.
- Updated `README.md` with the cleaning details, refreshed profile numbers, and a link to the evaluation report, regenerated `output/pdf/GeoSearch-IR_Profile_Report.pdf`, and updated slides 6, 7, and 12 through 16 of `output/pptx/GeoSearch-IR_Tutorial.pptx` to match.
- Added cleaning tests in `tests/test_data_cleaning.py` and fixed `tests/test_webapp.py` so invalid-parameter checks validate `profile` instead of the removed `radius_miles` parameter, getting the full test suite passing again.

### BM25 Index Update (Reindex Required)

In `src/scripts/prepare_lucene_docs.py`, I added venue names and delivery to each document's BM25 `contents` and switched boolean amenities to positive-only phrases. Previously, writing `no` labels on every venue put amenity words in almost every document, which weakened BM25 IDF scoring on queries such as outdoor seating and delivery. Removing those false and missing labels raised 3-mile hybrid `NDCG@10` from `0.8347` to `0.8865` (`MAP@10` from `0.7385` to `0.7660`) and improved scores across all three user profiles (`Foodie` `NDCG@10` from `0.939` to `0.964`).

This PR leaves `src/search/` and `src/webapp/` untouched. The `score / max_score` normalization change in `docs/evaluation_analysis.md` is benchmarked as a proposal only and is not applied to `hybrid_search.py`.

Because `data/restaurants.jsonl` changed, please rebuild your local Lucene index after pulling this PR before running the CLI, web app, or evaluation scripts:

```bash
python -m src.text.bm25_search --rebuild --build-only
```

---

## Group Chat Message

Hey everyone, I just put in a PR with my data cleaning, evaluation analysis, and additional updates. The PR does cover a wide surface area but diff looks huge because of regenerated JSONL, GeoJSON, KML, and eval files, so here is the short version:

- Cleaned the derived corpus files (`data/restaurants.jsonl`, GeoJSON, and KML) to fix byte literals, escaped UTF-8 characters, `nan` addresses, and literal `\n` escapes in reviews while keeping all 13,144 restaurant IDs and leaving the raw CSV untouched.
- Added the system evaluation report in `docs/evaluation_analysis.md` and reran both the 3-mile and 3-profile evaluation benchmarks on the cleaned data.
- Completed independent human relevance grading over the judging pool and included those results alongside the proxy metrics.
- Updated `README.md`, regenerated `output/pdf/GeoSearch-IR_Profile_Report.pdf`, and updated the evaluation and example output slides in `output/pptx/GeoSearch-IR_Tutorial.pptx` so all documented numbers match the new outputs.
- Added data-cleaning unit tests (`tests/test_data_cleaning.py`) and fixed the failing web unit tests in `tests/test_webapp.py` to check invalid `profile` values instead of the old `radius_miles` parameter.

One important note on BM25: I updated how `data/restaurants.jsonl` builds its indexed text by adding venue names and delivery, and by only listing amenities a restaurant actually has. Previously, writing `no` for false or missing amenities put those words in almost every document, which hurt BM25 scoring on amenity queries. That change bumped 3-mile hybrid NDCG@10 from 0.8347 to 0.8865 and improved all three profile scores. None of the ranking or web app code in `src/search/` or `src/webapp/` changed (the `score / max_score` fix in the report is a proposal only).

Because the indexed document text changed, you will need to rebuild your local Lucene index after pulling the PR before running the app or evals:

```bash
python -m src.text.bm25_search --rebuild --build-only
```
