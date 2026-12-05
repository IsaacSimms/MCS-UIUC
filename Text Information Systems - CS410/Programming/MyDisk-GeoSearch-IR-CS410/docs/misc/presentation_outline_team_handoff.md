# GeoSearch-IR Tutorial Presentation Outline — Evaluation Analysis Segment (Isaac Simms)

> **Target time:** ~2.5 to 3.0 minutes (fits cleanly after the Architecture / Hybrid Search Demo and 3-Profile Evaluation Overview).
> **Supporting report in repo:** `docs/evaluation_analysis.md` (branch `isaac/data-cleaning-prep`).

---

## Speaking Outline (~2.5–3 Minutes)

### Slide 1: Evaluation Data Preparation & Corpus Cleaning (~35 sec)
- **What we fixed:** Deterministic cleaning in `prepare_lucene_docs.py` and `create_geojson_from_pose.py` (raw CSV untouched; all 13,144 venues preserved):
  - Removed 2,534 byte-literal `b"..."` names, 43 `"nan, ..."` addresses, 11,785 literal `\n` review escapes, and all raw `\x..` UTF-8 escapes (e.g., `Montréal`, `café`).
  - Improved Lucene `contents` representation: added venue names, added `RestaurantsDelivery`, and switched boolean amenities to positive-only phrases so `"<amenity>: no."` boilerplate no longer collapses BM25 IDF.
- **Measured impact (25-topic 3-mile benchmark):**
  - `hybrid`: MAP@10 `0.7385 → 0.7660` (**+0.0275**), NDCG@10 `0.8347 → 0.8865` (**+0.0518**; 13 wins, 10 ties, 2 losses).
  - Biggest wins on amenity queries (`PI04` +0.274, `PH05` +0.274, `LV03` +0.266, `CH03` +0.209).

### Slide 2: System Strengths & Persistent Failure Cases (~50 sec)
- **Where GeoSearch-IR excels:** Queries with distinct cuisine terms and clean amenities hit `NDCG@10 = 1.000` across cities — e.g., `LV02` (*japanese restaurant*), `TO01` (*japanese restaurant*), `PH04` (*thai takeout*), `PI03` (*thai restaurant*), and `TO02` (*italian dinner with reservations*).
- **Five persistent failure patterns found at the restaurant level:**
  1. **Yelp taxonomy split (`PH05`, `LV04`):** Queries for `american` match `american (new)` equally well, while the rubric expects `american (traditional)`.
  2. **Non-restaurant metadata noise (`PH05`):** Hotels and museums (e.g., *Phoenix Art Museum*, *Renaissance Phoenix Downtown Hotel*) carry `american (new)` labels.
  3. **Rare-term review noise & stemming (`CH01`, `PI01`):** `diner` stems from *"group of diners"* in Mexican/Thai reviews; incidental mentions of *"American dishes"* let a Mediterranean venue beat New American options.
  4. **Disjunctive single-term dominance (`TO03`):** A sit-down Mediterranean restaurant without takeout (*Byblos*) holds rank #1 ahead of nine takeout matches.
  5. **User-visible gaps missed by offline metrics:** Across live `/api/search` walkthroughs and the 25-topic suite, **33%–41%** of top-10 venues are permanently closed (`is_open == 0`) with no UI indicator.

### Slide 3: Evaluation Insights & Evidence-Backed Improvements (~65 sec)
- **Two evaluation methodology findings:**
  1. **Distance-blind proxy grading:** Inside the search radius, `hybrid` moves equal-grade venues closer **82 times** (0 farther) and cuts average distance by **209 m (-9.9%)**, yet receives zero extra NDCG credit for proximity.
  2. **Pooling & decay scale in profile runs:** Single-system top-10 pooling (`<= 10` docs/topic) inflates reported profile MAP@10 (`0.882–0.937`) relative to full in-radius venue pools, and setting decay scale equal to 20–25 mile radii flattens spatial differentiation.
- **Benchmarked ranking improvement (`min-max` → `score / max_score`):**
  - *Las Vegas `pizza` case study:* Top-50 BM25 scores only vary by 4.47%; replacing `min-max` with `score / max_score` drops mean top-5 distance from **7,689 m to 1,112 m (-85.5%)** (putting *Social Life Pizza* at 300 m into #1 instead of *Bistro Pizza* 16 km away).
  - *Full 25-topic 3-mile benchmark:* Preserves standard NDCG@10 (`0.8856` vs. `0.8834`), boosts distance-weighted NDCG@10 from **`0.7769 → 0.8343`** (+0.0574, 15W/7T/3L), and reduces mean top-10 distance by **18.6%** (`1,891 m → 1,538 m`, zero distance regressions).
- **Next-iteration roadmap:** Adopt `score / max_score`, add open/closed badges + short-radius option in the web UI, index structured fields separately from reviews, and run independent human grading via `evaluation/score_human.py`.

---

## Ready-to-Paste Work-Division Slide Bullets (Campuswire #401 Format)

Use directly on the Team Work Division slide alongside `README.md`:

**Isaac Simms (`isimms2`) — Evaluation Data Preparation & Results Analysis**
- Cleaned and prepared the 13,144-venue evaluation corpus and Lucene BM25 representation (eliminating byte-literal/UTF-8 encoding defects and negative amenity boilerplate, lifting hybrid NDCG@10 by +0.0518 across the 25-topic benchmark).
- Conducted system-wide evaluation analysis across the 25-topic benchmark, 3-profile harness, and live Flask `/api/search` walkthrough, documenting top-performing queries, venue-level failure modes, and evaluation methodology limitations.
- Proposed and quantitatively benchmarked ranking and UX improvements — including `score / max_score` BM25 normalization (-18.6% mean top-10 distance and +0.0574 distance-weighted NDCG@10 across 25 topics) and open/closed status visibility (`docs/evaluation_analysis.md`).
