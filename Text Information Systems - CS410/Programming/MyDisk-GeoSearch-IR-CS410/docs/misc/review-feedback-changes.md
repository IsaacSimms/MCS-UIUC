# Review Feedback Changes (branch `isaac/data-cleaning-prep`, not yet committed)

This change responds to three review comments. It sits on top of commit `089c664`. None of it is committed yet.

## The review comments

1. **Subset scoring should be opt-in.** A judging sheet with only a header row ran without error and printed `{}`.
2. **The before/after comparison should use one shared pool.** The distance-only rankings were identical in all 25 topics, yet their scores changed between versions because each version was scored against its own pool.
3. **The README should qualify the profile comparison.** It also needed to say what the 65% agreement figure is based on.

## Files changed

| File | Change |
|---|---|
| `evaluation/score_human.py` | Requires complete grades by default. Adds the `--allow-subset` option. |
| `tests/test_score_human.py` | New file. Seven tests that run the scorer the same way a user does. |
| `docs/evaluation_analysis.md` | Rescores the data-cleaning before/after table against a shared pool. Adds `--allow-subset` to the human-sample command. Updates the test count. |
| `README.md` | Qualifies the profile comparison, clarifies the 65% figure, and documents `--allow-subset`. |

## 1. Subset scoring is opt-in (`evaluation/score_human.py`)

**Before:** the scorer kept only the topics that had at least one grade. An empty sheet therefore had no topics left to check, and it exited successfully with `{}`.

**After:**

- **By default,** every topic in the runs file must be fully graded. If grades are missing, the scorer stops with an error such as:

  ```
  Missing 600 judgments; 20 of 25 topics have none (pass --allow-subset to score only judged topics)
  ```

- **With `--allow-subset`,** the scorer skips topics with no grades, but each graded topic must still be complete. It prints `Scored N of M topics` to stderr, so stdout stays valid JSON.
- **With `--allow-subset` and an empty sheet,** the scorer stops with `No judged topics to score`.

The human sample covers only 5 of the 25 topics, so its command now needs the flag:

```bash
python -m evaluation.score_human evaluation/results/human_sample/judging_pool.tsv --allow-subset
```

**New tests** (`tests/test_score_human.py`). Each test writes a small judging sheet and runs file, then runs `python -m evaluation.score_human` as a separate process. The tests cover:

- a complete sheet
- an empty sheet, with and without the flag
- a sheet missing some topics, with and without the flag
- a partly graded topic under `--allow-subset`
- the profile runs format, which has one ranked list per topic

The tests were written first and failed against the old code before the fix.

## 2. Shared-pool before/after comparison (`docs/evaluation_analysis.md`)

**Why:** each version was scored against its own judging pool, so a ranking that didn't change could still get a different score. The distance-only rankings show this: they are identical in all 25 topics, but their scores moved from 0.1443 to 0.1333 NDCG@10.

**How:** the before-cleaning runs and proxy grades were taken from git, from the commit before `186f7c0`. Both versions were then scored against the union of the two pools. That union has 860 venue-topic pairs, made up of 753 before and 748 after, and no venue has conflicting grades. On this shared pool, the distance-only scores before and after are identical, as they should be.

| Method | MAP@10 before → after | NDCG@10 before → after |
|---|---|---|
| Hybrid | 0.6666 → 0.7120 (+0.0454) | 0.7930 → 0.8848 (+0.0918) |
| BM25 within radius | 0.6696 → 0.7131 (+0.0435) | 0.7997 → 0.8882 (+0.0885) |
| BM25 (unfiltered) | 0.0075 → 0.0067 | 0.0194 → 0.0240 |
| Distance only | 0.0552 → 0.0552 | 0.1332 → 0.1332 |

The old table showed NDCG@10 gains of about +0.05. On the shared pool, the gains are close to twice that. This is stronger evidence that the document changes helped.

**Hybrid per-topic results (NDCG@10):**

- **Wins, ties and losses:** 13 wins, 11 ties and 1 loss. The loss is PI01, at −0.007. The old table reported 13 wins, 10 ties and 2 losses.
- **Largest gains:** PI04 +0.481, PI02 +0.445, LV03 +0.438, PH05 +0.274 and CH03 +0.227. All five are amenity queries.

A sentence in the doc explains why the shared-pool scores are a little lower than the after-cleaning scores reported elsewhere in the analysis. The larger pool adds relevant venues, which raises the denominator.

## 3. README wording (`README.md`)

- **Profile comparison.** The old paragraph said Foodie scores highest because of its wider radius and higher BM25 weight. The new paragraph says Foodie scored highest under its own settings. Because the profiles differ in radius, ranking weights and judging pool, the comparison can't show which factor caused the difference.
- **65% agreement.** The README now says the 65% covers the 100 venues graded by hand. The other 48 venues in the pool were outside the 3-mile radius and were graded 0 by rule.
- **Grading instructions.** The README now explains the default full-coverage check and the `--allow-subset` option.

## Verification

| Check | Result |
|---|---|
| Full test suite (30 tests: 23 existing, 7 new) | All pass |
| Human sample, no flag | Fails with the missing-grades message |
| Human sample, `--allow-subset` | `Scored 5 of 25 topics`. The scores match the analysis doc (hybrid NDCG@10 0.8500, BM25 within radius 0.8354). |
| Foodie judging sheet filled with proxy grades | Reproduces `profiles/foodie/metrics.json` (MAP@10 0.9435, NDCG@10 0.9637) |
| Shared-pool rescoring | Reproduces the reviewer's numbers exactly |

**Not run:**

- the hybrid query CLI
- the web app with real searches
- `evaluation.run`
- `evaluation.run_profiles`

These need pyserini and Java 21, which this machine doesn't have. None of them imports `score_human.py`, so this change doesn't affect them.

## Open issue (not fixed here)

The profile judging sheets (`evaluation/results/profiles/*/judging_pool.tsv`) have a `proxy_grade` column but no `human_grade` column. The README's steps for grading a profile therefore crash with `KeyError: 'human_grade'`. This was broken before this change. The fix is to make `evaluation/run_profiles.py` write a `human_grade` column.

## Suggested commit message

```
Require complete human judgments by default and rescore cleaning on a shared pool

- score_human: fail on missing judgments unless --allow-subset is passed;
  report how many topics were scored in subset mode
- evaluation_analysis: compare before/after cleaning against the union pool
- README: qualify the profile comparison and the 65% agreement figure
```
