# BM25 Search Text Change (commit `985365c`)

## The problem

Every restaurant has a block of text that BM25 searches, called `contents`. Before this change, that text listed every amenity with a yes or no:

```
outdoor seating: no. good for groups: yes. takeout: yes. reservations: no.
```

BM25 only counts words. It doesn't understand "no." So a restaurant without outdoor seating still matched the query "outdoor seating," because the words were in its text. Every restaurant had every amenity word, so those words couldn't tell restaurants apart.

## What changed

The change is in `src/scripts/prepare_lucene_docs.py`.

1. **Only list amenities the restaurant actually has.** "takeout" appears only if the restaurant offers takeout. If an amenity is "no" or unknown, it's left out.
2. **Add delivery.** Two test queries ask for delivery, but delivery wasn't in the text before.
3. **Add the restaurant's name.** Searching by name now works.

## Did it help?

Yes. Scores on the 3-mile evaluation went up:

| Method | MAP@10 before → after | NDCG@10 before → after |
|---|---|---|
| BM25 within radius | 0.738 → 0.769 | 0.840 → 0.890 |
| Hybrid (BM25 + distance) | 0.738 → 0.766 | 0.835 → 0.886 |

Several queries that ask for an amenity now score perfectly (LV03, TO02, PI04).

## Things to keep in mind

- **Part of the score gain is built in.** The automatic grades check the same amenity data that is now in the search text. Human grading is the fair check.
- **Not every query improved.** PH05 (`kid friendly american restaurant`) got worse under the Moderate profile.
- **Unknown is treated as "no."** If a restaurant's amenity data is missing, the amenity can only match through its reviews.

## What teammates need to do

Rebuild the search index, or results won't match the reported numbers:

```bash
python -m src.text.bm25_search --build-only --rebuild
```

Nothing else breaks. The web app reads amenities from the CSV, not from this text.
