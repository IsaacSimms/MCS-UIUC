# Isaac's Presentation Prep Brief — GeoSearch-IR (CS 410)

> Personal speaking & defense brief for the Dec 5–6 tutorial recording and Dec 10 submission. All metrics are verified from `MyDisk-GeoSearch-IR-CS410/docs/research/evaluation_analysis_data.json` and `GeoSearch-IR-CS410/docs/evaluation_analysis.md` (commit `206c12d` on `isaac/data-cleaning-prep`).

---

## 1. 30-Second Elevator Summary (Narrative Arc)

"I owned evaluation data preparation, results analysis, and improvement proposals for GeoSearch-IR. First, I deterministically cleaned the derived 13,144-venue corpus and BM25 index representation — fixing byte-literal encodings and removing negative amenity boilerplate — which lifted hybrid NDCG@10 by +0.0518 across our 25-topic benchmark. Then I audited where the system still excels and fails at the restaurant level, uncovered three biases in how we measure spatial ranking, walked through live Flask `/api/search` queries, and benchmarked a drop-in BM25 normalization fix (`score / max_score`) that cuts average top-10 distance by 18.6% across all 25 topics and 85.5% on a Las Vegas `pizza` query while preserving topical accuracy."

---

## 2. Headline Numbers Cheat Sheet

### A. 25-Topic 3-Mile Benchmark (`evaluation/run.py`)

| Method | `main` (`bec7e35`) MAP / NDCG | Tier 2 (`985365c`) MAP / NDCG | Tier 2 Lift (MAP / NDCG) |
| --- | --- | --- | --- |
| `bm25` (unfiltered) | 0.0078 / 0.0196 | 0.0069 / 0.0240 | -0.0009 / +0.0044 |
| `distance` | 0.0631 / 0.1443 | 0.0588 / 0.1333 | -0.0042 / -0.0110 |
| `radius_bm25` | 0.7384 / 0.8399 | **0.7689 / 0.8899** | **+0.0304 / +0.0501** |
| **`hybrid`** | 0.7385 / 0.8347 | **0.7660 / 0.8865** | **+0.0275 / +0.0518** |

- Tier 2 `hybrid` per-topic W/T/L on NDCG@10: **13W / 10T / 2L** (biggest gains: `PI04` +0.274, `PH05` +0.274, `LV03` +0.266, `CH03` +0.209, `TO02` +0.093).
- Tier 1 cleanup zeroed out **2,534** `b"..."` names, **43** `"nan, ..."` addresses, **11,785** literal `\n` escapes, and all raw `\x..` UTF-8 escapes (e.g., `Montréal`, `café`).

### B. Methodology Bias Numbers

- **Distance-blind proxy rubric (3 mi, Tier 2):**
  - `hybrid` reduces mean top-10 distance by **209 m (-9.9%)** (`2,099 m → 1,891 m`; median slot `2,039 m → 1,802 m`).
  - `hybrid` makes **82 equal-grade closer promotions** and **0 farther promotions** across the 25 topics.
  - Yet on **12 of the 15 topics** where `hybrid` returns closer venues, proxy NDCG@10 gives **≤ 0 credit** (8 ties, 4 losses).
- **Single-system top-10 pooling (`evaluation/run_profiles.py`):**
  - Pool size is **10 docs/topic** (vs. **30.1 avg / 753 total** in `main`'s 4-system Cranfield pool).
  - `lazy` (10 mi): reported `MAP = 0.8820` vs. full-corpus `0.0857` (**+0.7963** inflation); `NDCG = 0.8978` vs. `0.7291` (**+0.1687**).
  - `moderate` (20 mi): reported `MAP = 0.9293` vs. `0.0739` (**+0.8554**); `NDCG = 0.9290` vs. `0.8449` (**+0.0841**).
  - `foodie` (25 mi): reported `MAP = 0.9371` vs. `0.0736` (**+0.8635**); `NDCG = 0.9392` vs. `0.8643` (**+0.0749**).
- **Radius-coupled distance decay (`scale = radius`):**
  - At `scale = 5 mi` (`run.py`), 1 mi vs. 5 mi spatial score gap is **0.451** (`0.819` vs. `0.368`).
  - At `scale = 20 mi` (`moderate`), the gap shrinks to **0.172** (`0.951` vs. `0.779`); at `25 mi` (`foodie`), only **0.142** (`0.961` vs. `0.819`).

### C. BM25 Normalization Experiment (`min-max` vs. `score / max_score`)

- **Las Vegas `pizza` (`36.12, -115.17`, 25 mi, 5 mi decay, 50 candidates):**
  - Top-50 BM25 spread is only **4.47%** (`1.7017` to `1.7813`).
  - Top-5 mean distance: **7,689 m (`min-max`) → 1,112 m (`score / max_score`)** (**-85.5%**).
  - Top-10 mean distance: **7,763 m → 2,082 m** (**-73.2%**); open venues in top 10 jump from **6/10 → 10/10**.
- **25-topic 3-mile suite (shared 5-system union pool, Tier 2 index):**
  - `radius_bm25`: MAP `0.7217` | NDCG `0.8868` | **dw-NDCG `0.7345`** | mean dist **2,099 m** (median slot **2,039 m**)
  - `hybrid (min-max)`: MAP `0.7192` | NDCG `0.8834` | **dw-NDCG `0.7769`** | mean dist **1,891 m** (median slot **1,802 m**)
  - `hybrid (score / max_score)`: MAP `0.7199` | NDCG `0.8856` | **dw-NDCG `0.8343`** (**+0.0574** vs. min-max, 15W/7T/3L; **+0.0998** vs. RBM25, 22W/0T/3L) | mean dist **1,538 m** (**-18.6%** vs. min-max with **15W/10T/0L**; **-26.7%** vs. RBM25 with **21W/4T/0L**; median slot **1,091 m**).

### D. Live End-User UX Walkthrough (`/api/search`)

- **Closed venues (`is_open == 0`):** **28.35%** of corpus (3,726/13,144), yet **41.2%** of 25-topic `hybrid` top-10 slots (103/250) and **33.3%** of live walkthrough top-10 slots (16/48) — with **zero** closed badge in `index.html`.
- **Unknown UI badges:** **10.0%** of benchmark top-10 cards show at least one `unknown` badge (`GoodForKids` 5.6%, `OutdoorSeating` 8.0%).
- **Profile-only radius:** `/api/search` currently restricts radius to 10 / 20 / 25 mi (no walking-distance option).
- **UTF-8 & out-of-coverage pass:** `café` in Montreal returns clean accented names (`Parma Café`, `Café International`, `Café Ricardo`); Chicago returns clean HTTP 200 with 0 results.

---

## 3. Three Memorable Venue Stories to Cite Live

1. **The Strong Query + Hidden UX Gap (`PH04` & `LV02`):**
   - On `PH04` (`thai takeout`, Phoenix), only 4 Thai takeout venues exist in 3 miles; the system finds all 4 in ranks 1–4 (`NDCG@10 = 1.000`), and `hybrid` moves open `Thai Basil Signature` (505 m) ahead of `Thai Hut` (1,742 m) into #1.
   - Contrast with `LV02` (`japanese restaurant`, Las Vegas): it also gets a perfect `NDCG@10 = 1.000` (10/10 Japanese restaurants), **yet 9 of those 10 restaurants are permanently closed (`is_open == 0`)** — proving why offline metrics alone miss real user utility.
2. **The Persistent Failure (`PH05` & `CH01`):**
   - On `PH05` (`kid friendly american restaurant`, Phoenix, `NDCG = 0.274`), #1 is **`Golden Moon Palace Restaurant`** (a closed Chinese restaurant), and ranks 2–9 are `american (new)` venues including **`Renaissance Phoenix Downtown Hotel`** and **`Phoenix Art Museum`** — showing Yelp's coarse label taxonomy (`american (new)` vs. `american (traditional)`) and non-restaurant leakage.
   - On `CH01` (`american diner`, Charlotte, `NDCG = 0.414`), the rare high-IDF word `diner` pulls in Mexican and Thai restaurants (`Three Amigos` mentions a *"group of diners"*, stemmed to `diner`; `Monsoon` says *"almost like a diner, but with Thai food"*).
3. **The `pizza` Min-Max Distortion Fix:**
   - Searching `pizza` near Las Vegas (`36.12, -115.17`), all top-50 BM25 scores lie between `1.7017` and `1.7813` (a 4.47% band). `min-max` stretches that tiny 1.7% gap between **`Bistro Pizza` (16.0 km away in Henderson)** and **`Social Life Pizza` (300 m away)** into `1.000` vs. `0.622`, putting the 10-mile-away venue at #1!
   - Switching one formula to `score / max_score` puts `Social Life Pizza` (300 m) at #1, `Di Fara Pizza` (623 m) at #2, and drops mean top-5 distance from **7.7 km to 1.1 km (-85.5%)**.

---

## 4. Quick IR Terminology Refresher

- **Cranfield pooling:** Pooling the union of top-*k* outputs from multiple distinct retrieval systems before judging so every system is evaluated against the same relevance set and denominator. Single-system self-pooling breaks this because unretrieved relevant docs never enter the pool.
- **Proxy qrels vs. human qrels:** Automated labels derived from dataset metadata (`label` + boolean `attribute` + `distance <= radius`) vs. independent human relevance grades (`0/1/2` in `judging_pool.tsv` scored via `evaluation/score_human.py`).
- **Graded NDCG@10:** Normalized Discounted Cumulative Gain at depth 10 using exponential gains `(2^grade - 1) / log2(rank + 1)` divided by Ideal DCG. Rewards placing grade-2 (cuisine + amenity) above grade-1 (cuisine only) and penalizes rank-1 errors heavily.
- **Distance-weighted NDCG@10 (`dw-NDCG@10`):** Our proposed evaluation metric that scales each relevant venue's gain `(2^grade - 1)` by `exp(-distance_m / RADIUS)`, giving explicit credit when hybrid reranking promotes closer equally-relevant venues inside the search radius.
- **BM25 IDF & positive-only attributes:** Inverse Document Frequency downweights terms that appear in almost every document. Before Tier 2, emitting `"outdoor seating: no."` put `"outdoor"` and `"seating"` in nearly every venue, collapsing their IDF; positive-only phrases restored discriminative IDF.

---

## 5. Likely Grader & Teammate Q&A

**Q1: Why did `hybrid` still slightly trail `radius_bm25` on standard NDCG@10 (`0.8865` vs. `0.8899`) even after Tier 2 cleaning?**
Because proxy grading inside 3 miles is completely distance-blind: swapping a closer grade-2 venue ahead of a farther grade-2 venue gives 0 extra NDCG credit (which happened 82 times), while promoting a closer grade-0 review-noise match like `Crystal On Penn` on `PI01` directly deducts DCG. When scored with distance-weighted NDCG@10, `hybrid` decisively beats `radius_bm25` (`0.7769` vs. `0.7345`, 21W/0T/4L, and `0.8343` with `score / max_score`).

**Q2: Why are the 3-profile MAP@10 scores (`0.882`–`0.937`) so much higher than the 3-mile benchmark (`0.766`)?**
Two reasons: wider radii (10–25 mi) expose more matching restaurants, and `run_profiles.py` pools only each profile's own top 10 (`<= 10` docs/topic) instead of a multi-system pool. That caps the AP denominator at `<= 10` even when 400–850 eligible restaurants exist inside 25 miles; scoring against all in-radius corpus venues drops profile MAP@10 to `0.074–0.086` and NDCG@10 by `0.075–0.169`.

**Q3: Why didn't you remove closed restaurants (`is_open == 0`) during data cleaning?**
To preserve 100% `business_id` parity (all 13,144 rows) across teammates' branches, checked-in evaluation pools, and historical Yelp benchmarks. The right fix is at query/UI time: expose an open/closed badge in the web app and add an optional "Open only" filter toggle.

**Q4: Why does `score / max_score` beat `min-max` normalization?**
`min-max` maps the 50th candidate to `0.0` and the 1st candidate to `1.0` regardless of whether they differ by 80% or 4%, magnifying noise on common single-word queries like `pizza`. `score / max_score` keeps scores in `(0, 1]` while preserving true relative ratios, cutting mean top-10 distance by 18.6% across all 25 topics with zero distance regressions and no loss in topical NDCG@10.

**Q5: How would you fix the persistent failure cases like `PH05` and `TO03`?**
Separate structured metadata (`label`, boolean amenities) from unstructured review text into distinct Lucene fields with field boosts, and add a soft conjunction boost so venues matching both cuisine and requested amenity outrank single-term matches like `Byblos` (`TO03`). Mapping `american` queries across both `american (new)` and `american (traditional)` (or normalizing taxonomy) would also resolve `PH05`/`CH01`/`LV04`.

**Q6: Have you done human relevance judging yet?**
Not yet — `evaluation/score_human.py` and the `judging_pool.tsv` files are ready in the repo, and we document independent human grading as our top future-work item because proxy grading cannot catch taxonomy quirks (like `Phoenix Art Museum` labeled `american (new)`) or user preferences on distance and closed venues.
