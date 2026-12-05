"""Read-only IR evaluation analysis and BM25 normalization benchmark for GeoSearch-IR.

Reads GeoSearch-IR-CS410 (on branch isaac/data-cleaning-prep) and MyDisk-GeoSearch-IR-CS410
inputs without mutating any file inside GeoSearch-IR-CS410, and writes verified structured
outputs to MyDisk-GeoSearch-IR-CS410/docs/research/evaluation_analysis_data.json.
"""

from __future__ import annotations

import csv
import json
import math
import re
import statistics
import subprocess
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(
    "/Users/isaacsimms/Desktop/repos/MCS-UIUC/Text Information Systems - CS410/Programming/GeoSearch-IR-CS410"
)
MYDISK_ROOT = Path(
    "/Users/isaacsimms/Desktop/repos/MCS-UIUC/Text Information Systems - CS410/Programming/MyDisk-GeoSearch-IR-CS410"
)
OUTPUT_JSON = MYDISK_ROOT / "docs/research/evaluation_analysis_data.json"

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.geo.create_geo_index import build_rtree
from src.search.adapters import (
    load_jsonl_metadata,
    pyserini_filtered_bm25_search,
    rtree_candidate_provider,
)
from src.search.hybrid_search import (
    BM25Hit,
    _coerce_bm25_hits,
    _exact_radius_candidates,
    _normalize_bm25_scores,
    exponential_distance_decay,
    haversine_meters,
    search_restaurants,
)
from src.text.bm25_search import open_searcher

MILES_TO_METERS = 1609.344
RADIUS_3MI = 3 * MILES_TO_METERS
DECAY_5MI = 5 * MILES_TO_METERS
DEPTH = 10

PROFILE_RADII_MILES = {
    "lazy": 10,
    "moderate": 20,
    "foodie": 25,
}

STRUGGLING_CANDIDATES = ["PH05", "CH01", "PI01", "LV04", "PI05", "TO04", "TO03"]
STRONG_CANDIDATES = ["LV02", "PH04", "PI03", "TO01", "LV01", "CH02", "LV05", "TO02", "PH01"]

STOPWORDS = {"a", "an", "and", "for", "in", "of", "on", "or", "restaurant", "the", "with"}


def git_rev_short(ref: str) -> str:
    return subprocess.check_output(
        ["git", "-C", str(REPO_ROOT), "rev-parse", "--short", ref],
        text=True,
    ).strip()


def read_topics() -> list[dict[str, str]]:
    with (REPO_ROOT / "evaluation/topics.tsv").open(encoding="utf-8") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def load_jsonl_full(path: Path) -> dict[str, dict[str, Any]]:
    rows: dict[str, dict[str, Any]] = {}
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            if not line.strip():
                continue
            obj = json.loads(line)
            rows[str(obj["id"])] = obj
    return rows


def load_geojson_venues(path: Path) -> dict[str, dict[str, Any]]:
    features = json.loads(path.read_text(encoding="utf-8"))["features"]
    venues: dict[str, dict[str, Any]] = {}
    for feat in features:
        props = dict(feat["properties"])
        coords = feat["geometry"]["coordinates"]
        props["lon"] = float(coords[0])
        props["lat"] = float(coords[1])
        venues[str(props["business_id"])] = props
    return venues


def grade_venue(topic: dict[str, str], venue: dict[str, Any], distance_m: float, radius_m: float) -> int:
    labels = {label.strip().lower() for label in (venue.get("label") or "").split(",")}
    if distance_m > radius_m or topic["label"] not in labels:
        return 0
    attribute = topic["attribute"]
    return 2 if not attribute or venue.get(attribute) is True else 1


def ap_ndcg(ids: list[str], grades: dict[str, int], depth: int = DEPTH) -> tuple[float, float]:
    relevant = sum(value > 0 for value in grades.values())
    hits = 0
    precision_sum = 0.0
    for rank, docid in enumerate(ids[:depth], 1):
        if grades.get(docid, 0) > 0:
            hits += 1
            precision_sum += hits / rank

    def dcg(values: list[int]) -> float:
        return sum(
            (2 ** value - 1) / math.log2(rank + 1)
            for rank, value in enumerate(values[:depth], 1)
        )

    ideal = dcg(sorted(grades.values(), reverse=True))
    ap = precision_sum / relevant if relevant else 0.0
    ndcg = dcg([grades.get(docid, 0) for docid in ids[:depth]]) / ideal if ideal else 0.0
    return ap, ndcg


def distance_weighted_ndcg(
    ids: list[str],
    grades: dict[str, int],
    distances: dict[str, float],
    radius_m: float,
    depth: int = DEPTH,
) -> float:
    """Graded NDCG@10 where each relevant venue's gain is weighted by exp(-distance / radius)."""

    def gain(docid: str) -> float:
        g = grades.get(docid, 0)
        if g <= 0:
            return 0.0
        return (2 ** g - 1) * math.exp(-distances[docid] / radius_m)

    def dcg(gains: list[float]) -> float:
        return sum(val / math.log2(rank + 1) for rank, val in enumerate(gains[:depth], 1))

    all_gains = sorted((gain(docid) for docid in grades), reverse=True)
    ideal = dcg(all_gains)
    if ideal == 0.0:
        return 0.0
    return dcg([gain(docid) for docid in ids[:depth]]) / ideal


def make_lexical_excerpt(query: str, contents: str, max_len: int = 160) -> str:
    tokens = [
        tok
        for tok in re.findall(r"[a-z0-9]+", query.lower())
        if tok not in STOPWORDS and len(tok) > 1
    ]
    if not tokens:
        tokens = re.findall(r"[a-z0-9]+", query.lower())
    lower = contents.lower()
    matched = [tok for tok in tokens if tok in lower]
    first_pos = None
    for tok in matched:
        idx = lower.find(tok)
        if idx != -1 and (first_pos is None or idx < first_pos):
            first_pos = idx
    if first_pos is None:
        snippet = contents[:max_len].strip()
    else:
        start = max(0, first_pos - 45)
        end = min(len(contents), start + max_len)
        snippet = contents[start:end].strip()
        if start > 0:
            snippet = "..." + snippet
        if end < len(contents):
            snippet = snippet + "..."
    return f"matched={matched}: {snippet}"


def compute_topic_coverage_and_metrics(
    topics: list[dict[str, str]],
    venues: dict[str, dict[str, Any]],
    main_metrics: dict[str, Any],
    tier2_metrics: dict[str, Any],
    all_profiles: dict[str, Any],
) -> dict[str, Any]:
    radii = {"3mi": RADIUS_3MI}
    for pname, miles in PROFILE_RADII_MILES.items():
        radii[f"{miles}mi"] = miles * MILES_TO_METERS

    per_topic_rows = []
    for topic in topics:
        qid = topic["id"]
        lat, lon = float(topic["latitude"]), float(topic["longitude"])
        target_label = topic["label"]
        target_attr = topic["attribute"]

        coverage: dict[str, dict[str, int]] = {
            key: {"in_radius": 0, "label_match": 0, "label_and_attr_match": 0}
            for key in radii
        }
        for venue in venues.values():
            dist = haversine_meters(lat, lon, venue["lat"], venue["lon"])
            if dist > radii["25mi"]:
                continue
            labels = {l.strip().lower() for l in (venue.get("label") or "").split(",")}
            has_label = target_label in labels
            has_attr = (not target_attr) or (venue.get(target_attr) is True)
            for key, r_m in radii.items():
                if dist <= r_m:
                    coverage[key]["in_radius"] += 1
                    if has_label:
                        coverage[key]["label_match"] += 1
                        if has_attr:
                            coverage[key]["label_and_attr_match"] += 1

        row = {
            "id": qid,
            "query": topic["query"],
            "latitude": lat,
            "longitude": lon,
            "label": target_label,
            "attribute": target_attr or None,
            "coverage": coverage,
            "main": main_metrics["per_topic"][qid],
            "tier2": tier2_metrics["per_topic"][qid],
            "profiles": {
                pname: all_profiles[pname]["per_topic"][qid]
                for pname in ("lazy", "moderate", "foodie")
            },
        }
        per_topic_rows.append(row)

    total_venues = len(venues)
    closed_count = sum(1 for v in venues.values() if v.get("is_open") == 0)
    amenity_missing = {}
    for attr in (
        "OutdoorSeating",
        "RestaurantsDelivery",
        "RestaurantsReservations",
        "GoodForKids",
        "RestaurantsTakeOut",
    ):
        missing = sum(1 for v in venues.values() if v.get(attr) is None)
        amenity_missing[attr] = {
            "missing_count": missing,
            "missing_pct": round(100.0 * missing / total_venues, 2),
        }

    return {
        "corpus_summary": {
            "total_venues": total_venues,
            "closed_count": closed_count,
            "closed_pct": round(100.0 * closed_count / total_venues, 2),
            "amenity_missing": amenity_missing,
        },
        "aggregates": {
            "main": main_metrics["summary"],
            "tier2": tier2_metrics["summary"],
            "profiles": {
                pname: all_profiles[pname]["summary"]
                for pname in ("lazy", "moderate", "foodie")
            },
        },
        "topics": per_topic_rows,
    }


def _rerank_candidates(
    hits: list[BM25Hit],
    candidates_by_id: dict[str, tuple[dict[str, Any], float]],
    decay_fn,
    norm_mode: str,
    bm25_weight: float = 0.75,
    spatial_weight: float = 0.25,
    top_k: int = DEPTH,
) -> list[dict[str, Any]]:
    if not hits:
        return []
    if norm_mode == "min_max":
        norm_map = _normalize_bm25_scores(hits)
    elif norm_mode == "max_ratio":
        max_score = max(hit.score for hit in hits)
        if max_score <= 0:
            norm_map = {hit.restaurant_id: 1.0 for hit in hits}
        else:
            norm_map = {hit.restaurant_id: hit.score / max_score for hit in hits}
    else:
        raise ValueError(f"Unknown norm_mode: {norm_mode}")

    rows = []
    for hit in hits:
        cand, dist_m = candidates_by_id[hit.restaurant_id]
        spatial_score = decay_fn(dist_m)
        norm_bm25 = norm_map[hit.restaurant_id]
        final_score = bm25_weight * norm_bm25 + spatial_weight * spatial_score
        rows.append(
            {
                "restaurant_id": hit.restaurant_id,
                "name": str(cand.get("name", "")),
                "address": str(cand.get("address", "")),
                "distance_m": dist_m,
                "bm25_score": hit.score,
                "norm_bm25": norm_bm25,
                "spatial_score": spatial_score,
                "final_score": final_score,
            }
        )
    ranked = sorted(
        rows,
        key=lambda r: (
            -r["final_score"],
            -r["bm25_score"],
            r["distance_m"],
            r["restaurant_id"],
        ),
    )[:top_k]
    for idx, row in enumerate(ranked, 1):
        row["rank"] = idx
    return ranked


def benchmark_bm25_normalization(
    topics: list[dict[str, str]],
    venues: dict[str, dict[str, Any]],
    spatial_candidates,
    filtered_bm25,
    tier2_runs: dict[str, Any],
    tier2_qrels: dict[str, Any],
    tier2_metrics: dict[str, Any],
) -> dict[str, Any]:
    decay_5mi = exponential_distance_decay(DECAY_5MI)

    # 1. Pizza case study at 36.12, -115.17 (default run_hybrid_query radius = 25 mi, candidate_limit = 50, top_k = 10)
    pizza_lat, pizza_lon = 36.12, -115.17
    pizza_radius_m = 25.0 * MILES_TO_METERS
    pizza_cands = _exact_radius_candidates(
        spatial_candidates(pizza_lat, pizza_lon, pizza_radius_m),
        pizza_lat,
        pizza_lon,
        pizza_radius_m,
    )
    pizza_allowed = set(pizza_cands)
    pizza_hits = _coerce_bm25_hits(
        filtered_bm25("pizza", pizza_allowed, 50),
        pizza_allowed,
    )
    pizza_scores = [h.score for h in pizza_hits]
    pizza_min, pizza_max = min(pizza_scores), max(pizza_scores)
    pizza_spread_pct = (pizza_max - pizza_min) / pizza_max * 100.0 if pizza_max else 0.0

    pizza_minmax = _rerank_candidates(pizza_hits, pizza_cands, decay_5mi, "min_max", top_k=10)
    pizza_maxratio = _rerank_candidates(pizza_hits, pizza_cands, decay_5mi, "max_ratio", top_k=10)

    # Sanity check against search_restaurants directly
    direct_pizza = search_restaurants(
        "pizza",
        pizza_lat,
        pizza_lon,
        pizza_radius_m,
        spatial_candidates=spatial_candidates,
        bm25_search=filtered_bm25,
        distance_decay=decay_5mi,
        candidate_limit=50,
        top_k=10,
        bm25_weight=0.75,
        spatial_weight=0.25,
    )
    assert [r.restaurant_id for r in direct_pizza.hybrid_ranking] == [
        r["restaurant_id"] for r in pizza_minmax
    ], "pizza min-max rerank diverged from search_restaurants"

    for row_list in (pizza_minmax, pizza_maxratio):
        for row in row_list:
            v = venues.get(row["restaurant_id"], {})
            row["is_open"] = v.get("is_open")
            row["label"] = v.get("label")

    pizza_case_study = {
        "query": "pizza",
        "latitude": pizza_lat,
        "longitude": pizza_lon,
        "radius_miles": 25.0,
        "decay_scale_miles": 5.0,
        "candidate_limit": 50,
        "bm25_weight": 0.75,
        "spatial_weight": 0.25,
        "in_radius_venues": len(pizza_cands),
        "candidate_bm25_min": pizza_min,
        "candidate_bm25_max": pizza_max,
        "candidate_bm25_spread_pct": pizza_spread_pct,
        "min_max_top10": pizza_minmax,
        "max_ratio_top10": pizza_maxratio,
        "min_max_top5_mean_dist_m": statistics.mean(r["distance_m"] for r in pizza_minmax[:5]),
        "max_ratio_top5_mean_dist_m": statistics.mean(r["distance_m"] for r in pizza_maxratio[:5]),
        "min_max_top10_mean_dist_m": statistics.mean(r["distance_m"] for r in pizza_minmax),
        "max_ratio_top10_mean_dist_m": statistics.mean(r["distance_m"] for r in pizza_maxratio),
    }

    # 2. Full 25-topic 3-mile benchmark
    live_topic_rankings: dict[str, dict[str, Any]] = {}
    parity_hybrid_ap = []
    parity_hybrid_ndcg = []
    parity_rbm25_ap = []
    parity_rbm25_ndcg = []

    methods = ("radius_bm25", "hybrid_minmax", "hybrid_maxratio")
    per_topic_bench: dict[str, dict[str, Any]] = {}
    pool_added_by_maxratio = 0

    for topic in topics:
        qid = topic["id"]
        lat, lon = float(topic["latitude"]), float(topic["longitude"])
        cands = _exact_radius_candidates(
            spatial_candidates(lat, lon, RADIUS_3MI),
            lat,
            lon,
            RADIUS_3MI,
        )
        allowed = set(cands)
        hits = _coerce_bm25_hits(filtered_bm25(topic["query"], allowed, 50), allowed)

        minmax_norm = _normalize_bm25_scores(hits) if hits else {}
        max_score = max((h.score for h in hits), default=1.0)
        maxratio_norm = {
            h.restaurant_id: (h.score / max_score if max_score > 0 else 1.0) for h in hits
        }

        rbm25_rows = []
        for idx, hit in enumerate(hits[:DEPTH], 1):
            cand, dist_m = cands[hit.restaurant_id]
            sp = decay_5mi(dist_m)
            rbm25_rows.append(
                {
                    "rank": idx,
                    "restaurant_id": hit.restaurant_id,
                    "name": str(cand.get("name", "")),
                    "address": str(cand.get("address", "")),
                    "distance_m": dist_m,
                    "bm25_score": hit.score,
                    "norm_bm25_minmax": minmax_norm[hit.restaurant_id],
                    "norm_bm25_maxratio": maxratio_norm[hit.restaurant_id],
                    "spatial_score": sp,
                    "final_score": 0.75 * minmax_norm[hit.restaurant_id] + 0.25 * sp,
                    "final_score_maxratio": 0.75 * maxratio_norm[hit.restaurant_id] + 0.25 * sp,
                }
            )

        minmax_rows = _rerank_candidates(hits, cands, decay_5mi, "min_max", top_k=DEPTH)
        maxratio_rows = _rerank_candidates(hits, cands, decay_5mi, "max_ratio", top_k=DEPTH)

        # Verify live parity with tier2_eval_output runs & metrics on the exact Tier 2 4-system pool
        rbm25_ids = [r["restaurant_id"] for r in rbm25_rows]
        minmax_ids = [r["restaurant_id"] for r in minmax_rows]
        maxratio_ids = [r["restaurant_id"] for r in maxratio_rows]

        t2_grades = tier2_qrels[qid]
        p_rbm25_ap, p_rbm25_ndcg = ap_ndcg(rbm25_ids, t2_grades)
        p_hyb_ap, p_hyb_ndcg = ap_ndcg(minmax_ids, t2_grades)
        parity_rbm25_ap.append(p_rbm25_ap)
        parity_rbm25_ndcg.append(p_rbm25_ndcg)
        parity_hybrid_ap.append(p_hyb_ap)
        parity_hybrid_ndcg.append(p_hyb_ndcg)

        # Build fair shared union pool (Tier 2 4-system pool U hybrid_maxratio top-10)
        shared_pool_ids = set(t2_grades.keys()) | set(rbm25_ids) | set(minmax_ids) | set(maxratio_ids)
        new_ids = shared_pool_ids - set(t2_grades.keys())
        pool_added_by_maxratio += len(new_ids)

        shared_grades: dict[str, int] = {}
        shared_dists: dict[str, float] = {}
        for docid in shared_pool_ids:
            v = venues[docid]
            d = haversine_meters(lat, lon, v["lat"], v["lon"])
            shared_dists[docid] = d
            shared_grades[docid] = grade_venue(topic, v, d, RADIUS_3MI)

        # Annotate live rows with proxy_grade and metadata
        for rlist in (rbm25_rows, minmax_rows, maxratio_rows):
            for r in rlist:
                v = venues[r["restaurant_id"]]
                r["proxy_grade"] = shared_grades[r["restaurant_id"]]
                r["is_open"] = v.get("is_open")
                r["label"] = v.get("label")
                r["target_attribute_value"] = v.get(topic["attribute"]) if topic["attribute"] else None

        live_topic_rankings[qid] = {
            "candidate_count": len(hits),
            "candidate_bm25_min": min((h.score for h in hits), default=0.0),
            "candidate_bm25_max": max((h.score for h in hits), default=0.0),
            "candidate_bm25_spread_pct": (
                (max(h.score for h in hits) - min(h.score for h in hits))
                / max(h.score for h in hits)
                * 100.0
                if hits and max(h.score for h in hits) > 0
                else 0.0
            ),
            "radius_bm25": rbm25_rows,
            "hybrid_minmax": minmax_rows,
            "hybrid_maxratio": maxratio_rows,
        }

        id_map = {
            "radius_bm25": rbm25_ids,
            "hybrid_minmax": minmax_ids,
            "hybrid_maxratio": maxratio_ids,
        }
        topic_eval: dict[str, Any] = {"new_pool_docs_from_maxratio": len(new_ids)}
        for mname, ids in id_map.items():
            ap, ndcg = ap_ndcg(ids, shared_grades)
            dw_ndcg = distance_weighted_ndcg(ids, shared_grades, shared_dists, RADIUS_3MI)
            dists = [shared_dists[docid] for docid in ids]
            topic_eval[mname] = {
                "ap_at_10": ap,
                "ndcg_at_10": ndcg,
                "dw_ndcg_at_10": dw_ndcg,
                "mean_dist_m": statistics.mean(dists) if dists else 0.0,
                "median_dist_m": statistics.median(dists) if dists else 0.0,
            }
        per_topic_bench[qid] = topic_eval

    # Automated parity check against tier2_eval_output/metrics.json
    live_hyb_map = statistics.mean(parity_hybrid_ap)
    live_hyb_ndcg = statistics.mean(parity_hybrid_ndcg)
    t2_hyb_map = tier2_metrics["summary"]["hybrid"]["map_at_10"]
    t2_hyb_ndcg = tier2_metrics["summary"]["hybrid"]["ndcg_at_10"]
    assert abs(live_hyb_map - t2_hyb_map) < 1e-4, f"Live hybrid MAP mismatch: {live_hyb_map} vs {t2_hyb_map}"
    assert abs(live_hyb_ndcg - t2_hyb_ndcg) < 1e-4, f"Live hybrid NDCG mismatch: {live_hyb_ndcg} vs {t2_hyb_ndcg}"

    # Aggregate 3-way comparison
    summary_bench: dict[str, Any] = {}
    for mname in methods:
        all_slot_dists = [
            row["distance_m"]
            for qid in per_topic_bench
            for row in live_topic_rankings[qid][mname]
        ]
        summary_bench[mname] = {
            "map_at_10": statistics.mean(per_topic_bench[q][mname]["ap_at_10"] for q in per_topic_bench),
            "ndcg_at_10": statistics.mean(per_topic_bench[q][mname]["ndcg_at_10"] for q in per_topic_bench),
            "dw_ndcg_at_10": statistics.mean(per_topic_bench[q][mname]["dw_ndcg_at_10"] for q in per_topic_bench),
            "mean_top10_dist_m": statistics.mean(per_topic_bench[q][mname]["mean_dist_m"] for q in per_topic_bench),
            "median_topic_mean_dist_m": statistics.median(per_topic_bench[q][mname]["mean_dist_m"] for q in per_topic_bench),
            "median_slot_dist_m": statistics.median(all_slot_dists),
        }

    def wtl(m_a: str, m_b: str, metric: str, lower_is_better: bool = False) -> dict[str, int]:
        w = t = l = 0
        for q in per_topic_bench:
            va = per_topic_bench[q][m_a][metric]
            vb = per_topic_bench[q][m_b][metric]
            diff = vb - va if lower_is_better else va - vb
            if abs(diff) < 1e-9:
                t += 1
            elif diff > 0:
                w += 1
            else:
                l += 1
        return {"win": w, "tie": t, "loss": l}

    wtl_summary = {
        "maxratio_vs_minmax": {
            "ap_at_10": wtl("hybrid_maxratio", "hybrid_minmax", "ap_at_10"),
            "ndcg_at_10": wtl("hybrid_maxratio", "hybrid_minmax", "ndcg_at_10"),
            "dw_ndcg_at_10": wtl("hybrid_maxratio", "hybrid_minmax", "dw_ndcg_at_10"),
            "mean_dist_m": wtl("hybrid_maxratio", "hybrid_minmax", "mean_dist_m", lower_is_better=True),
        },
        "maxratio_vs_radius_bm25": {
            "ap_at_10": wtl("hybrid_maxratio", "radius_bm25", "ap_at_10"),
            "ndcg_at_10": wtl("hybrid_maxratio", "radius_bm25", "ndcg_at_10"),
            "dw_ndcg_at_10": wtl("hybrid_maxratio", "radius_bm25", "dw_ndcg_at_10"),
            "mean_dist_m": wtl("hybrid_maxratio", "radius_bm25", "mean_dist_m", lower_is_better=True),
        },
        "minmax_vs_radius_bm25": {
            "ap_at_10": wtl("hybrid_minmax", "radius_bm25", "ap_at_10"),
            "ndcg_at_10": wtl("hybrid_minmax", "radius_bm25", "ndcg_at_10"),
            "dw_ndcg_at_10": wtl("hybrid_minmax", "radius_bm25", "dw_ndcg_at_10"),
            "mean_dist_m": wtl("hybrid_minmax", "radius_bm25", "mean_dist_m", lower_is_better=True),
        },
    }

    return {
        "pizza_case_study": pizza_case_study,
        "suite_25_topics": {
            "pool_docs_added_by_maxratio": pool_added_by_maxratio,
            "parity_check_vs_tier2_4sys_pool": {
                "live_hybrid_map_at_10": live_hyb_map,
                "tier2_hybrid_map_at_10": t2_hyb_map,
                "live_hybrid_ndcg_at_10": live_hyb_ndcg,
                "tier2_hybrid_ndcg_at_10": t2_hyb_ndcg,
                "live_radius_bm25_map_at_10": statistics.mean(parity_rbm25_ap),
                "live_radius_bm25_ndcg_at_10": statistics.mean(parity_rbm25_ndcg),
            },
            "summary": summary_bench,
            "wtl": wtl_summary,
            "per_topic": per_topic_bench,
        },
        "live_topic_rankings": live_topic_rankings,
    }


def extract_strength_and_failure_cases(
    topics: list[dict[str, str]],
    jsonl_full: dict[str, dict[str, Any]],
    coverage_data: dict[str, Any],
    live_topic_rankings: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    topic_by_id = {t["id"]: t for t in topics}
    cov_by_id = {row["id"]: row for row in coverage_data["topics"]}

    def build_case(qid: str) -> dict[str, Any]:
        topic = topic_by_id[qid]
        cov = cov_by_id[qid]
        live = live_topic_rankings[qid]

        def enrich(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
            out = []
            for r in rows:
                contents = jsonl_full[r["restaurant_id"]]["contents"]
                item = dict(r)
                item["review_excerpt"] = make_lexical_excerpt(topic["query"], contents)
                out.append(item)
            return out

        return {
            "id": qid,
            "query": topic["query"],
            "label": topic["label"],
            "attribute": topic["attribute"] or None,
            "coverage_3mi": cov["coverage"]["3mi"],
            "main_metrics": {
                "radius_bm25": cov["main"]["radius_bm25"],
                "hybrid": cov["main"]["hybrid"],
            },
            "tier2_metrics": {
                "radius_bm25": cov["tier2"]["radius_bm25"],
                "hybrid": cov["tier2"]["hybrid"],
            },
            "candidate_bm25_min": live["candidate_bm25_min"],
            "candidate_bm25_max": live["candidate_bm25_max"],
            "candidate_bm25_spread_pct": live["candidate_bm25_spread_pct"],
            "radius_bm25_top10": enrich(live["radius_bm25"]),
            "hybrid_minmax_top10": enrich(live["hybrid_minmax"]),
            "hybrid_maxratio_top10": enrich(live["hybrid_maxratio"]),
        }

    return {
        "struggling_cases": {qid: build_case(qid) for qid in STRUGGLING_CANDIDATES},
        "strong_cases": {qid: build_case(qid) for qid in STRONG_CANDIDATES},
    }


def quantify_methodology_biases(
    topics: list[dict[str, str]],
    venues: dict[str, dict[str, Any]],
    main_runs: dict[str, Any],
    main_qrels: dict[str, Any],
    main_metrics: dict[str, Any],
    tier2_runs: dict[str, Any],
    tier2_qrels: dict[str, Any],
    tier2_metrics: dict[str, Any],
    all_profiles: dict[str, Any],
) -> dict[str, Any]:
    def analyze_distance_blind(
        runs: dict[str, Any],
        qrels: dict[str, Any],
        metrics_data: dict[str, Any],
    ) -> dict[str, Any]:
        rbm25_topic_means = []
        hyb_topic_means = []
        rbm25_all_dists = []
        hyb_all_dists = []
        closer_with_nonpositive_ndcg = 0
        closer_with_negative_ndcg = 0
        closer_with_tie_ndcg = 0
        equal_grade_closer_promotions = 0
        equal_grade_farther_promotions = 0
        total_rank_swaps_same_grade = 0
        per_topic_dist = {}

        for topic in topics:
            qid = topic["id"]
            lat, lon = float(topic["latitude"]), float(topic["longitude"])
            rbm25_ids = runs[qid]["radius_bm25"][:DEPTH]
            hyb_ids = runs[qid]["hybrid"][:DEPTH]
            grades = qrels[qid]

            def dist(docid: str) -> float:
                v = venues[docid]
                return haversine_meters(lat, lon, v["lat"], v["lon"])

            r_dists = [dist(d) for d in rbm25_ids]
            h_dists = [dist(d) for d in hyb_ids]
            r_mean = statistics.mean(r_dists)
            h_mean = statistics.mean(h_dists)
            rbm25_topic_means.append(r_mean)
            hyb_topic_means.append(h_mean)
            rbm25_all_dists.extend(r_dists)
            hyb_all_dists.extend(h_dists)

            ndcg_delta = (
                metrics_data["per_topic"][qid]["hybrid"]["ndcg_at_10"]
                - metrics_data["per_topic"][qid]["radius_bm25"]["ndcg_at_10"]
            )
            if h_mean < r_mean - 1e-6:
                if ndcg_delta <= 1e-9:
                    closer_with_nonpositive_ndcg += 1
                if ndcg_delta < -1e-9:
                    closer_with_negative_ndcg += 1
                elif abs(ndcg_delta) <= 1e-9:
                    closer_with_tie_ndcg += 1

            # Compare shared docs that share the exact same positive proxy grade
            r_pos = {docid: i for i, docid in enumerate(rbm25_ids)}
            h_pos = {docid: i for i, docid in enumerate(hyb_ids)}
            shared = [d for d in rbm25_ids if d in h_pos and grades.get(d, 0) > 0]
            for i in range(len(shared)):
                for j in range(i + 1, len(shared)):
                    d1, d2 = shared[i], shared[j]
                    if grades[d1] != grades[d2]:
                        continue
                    # d1 was above d2 in radius_bm25; check if hybrid inverted them
                    if h_pos[d2] < h_pos[d1]:
                        total_rank_swaps_same_grade += 1
                        if dist(d2) < dist(d1):
                            equal_grade_closer_promotions += 1
                        elif dist(d2) > dist(d1):
                            equal_grade_farther_promotions += 1

            per_topic_dist[qid] = {
                "radius_bm25_mean_dist_m": r_mean,
                "hybrid_mean_dist_m": h_mean,
                "dist_delta_m": h_mean - r_mean,
                "ndcg_delta": ndcg_delta,
            }

        mean_r = statistics.mean(rbm25_topic_means)
        mean_h = statistics.mean(hyb_topic_means)
        return {
            "radius_bm25_mean_top10_dist_m": mean_r,
            "hybrid_mean_top10_dist_m": mean_h,
            "mean_dist_reduction_m": mean_r - mean_h,
            "mean_dist_reduction_pct": (mean_r - mean_h) / mean_r * 100.0,
            "radius_bm25_median_slot_dist_m": statistics.median(rbm25_all_dists),
            "hybrid_median_slot_dist_m": statistics.median(hyb_all_dists),
            "topics_hybrid_closer": sum(1 for v in per_topic_dist.values() if v["dist_delta_m"] < -1e-6),
            "topics_hybrid_closer_with_nonpositive_ndcg": closer_with_nonpositive_ndcg,
            "topics_hybrid_closer_with_tie_ndcg": closer_with_tie_ndcg,
            "topics_hybrid_closer_with_negative_ndcg": closer_with_negative_ndcg,
            "equal_grade_pair_inversions_total": total_rank_swaps_same_grade,
            "equal_grade_closer_promotions": equal_grade_closer_promotions,
            "equal_grade_farther_promotions": equal_grade_farther_promotions,
            "per_topic": per_topic_dist,
        }

    # Pool size comparisons: main vs tier2 vs 3 profiles
    main_pool_sizes = [len(q) for q in main_qrels.values()]
    tier2_pool_sizes = [len(q) for q in tier2_qrels.values()]

    profile_pooling: dict[str, Any] = {}
    for pname, miles in PROFILE_RADII_MILES.items():
        pdir = REPO_ROOT / "evaluation/results/profiles" / pname
        p_runs = json.loads((pdir / "runs.json").read_text(encoding="utf-8"))
        p_qrels = json.loads((pdir / "qrels.json").read_text(encoding="utf-8"))
        radius_m = miles * MILES_TO_METERS

        pool_sizes = []
        inflated_topics = []
        full_corpus_aps = []
        full_corpus_ndcgs = []
        reported_aps = []
        reported_ndcgs = []
        per_topic_pool = {}

        for topic in topics:
            qid = topic["id"]
            lat, lon = float(topic["latitude"]), float(topic["longitude"])
            ranked = p_runs[qid]
            qrel = p_qrels[qid]
            pool_sizes.append(len(qrel))
            pooled_rel = sum(1 for g in qrel.values() if g > 0)
            pooled_g2 = sum(1 for g in qrel.values() if g == 2)

            # Build full corpus proxy qrels within this profile's radius
            corpus_grades: dict[str, int] = {}
            for vid, v in venues.items():
                d = haversine_meters(lat, lon, v["lat"], v["lon"])
                if d <= radius_m:
                    g = grade_venue(topic, v, d, radius_m)
                    if g > 0:
                        corpus_grades[vid] = g
            # Ensure all ranked IDs exist in corpus_grades map (0 if irrelevant)
            for docid in ranked:
                corpus_grades.setdefault(docid, 0)

            corpus_rel = sum(1 for g in corpus_grades.values() if g > 0)
            corpus_g2 = sum(1 for g in corpus_grades.values() if g == 2)
            full_ap, full_ndcg = ap_ndcg(ranked, corpus_grades)
            rep_ap = all_profiles[pname]["per_topic"][qid]["ap_at_10"]
            rep_ndcg = all_profiles[pname]["per_topic"][qid]["ndcg_at_10"]

            reported_aps.append(rep_ap)
            reported_ndcgs.append(rep_ndcg)
            full_corpus_aps.append(full_ap)
            full_corpus_ndcgs.append(full_ndcg)

            if rep_ap - full_ap > 0.05 or rep_ndcg - full_ndcg > 0.05:
                inflated_topics.append(
                    {
                        "id": qid,
                        "query": topic["query"],
                        "pool_size": len(qrel),
                        "pooled_relevant": pooled_rel,
                        "corpus_eligible_relevant": corpus_rel,
                        "pooled_grade2": pooled_g2,
                        "corpus_eligible_grade2": corpus_g2,
                        "reported_ap": rep_ap,
                        "full_corpus_ap": full_ap,
                        "reported_ndcg": rep_ndcg,
                        "full_corpus_ndcg": full_ndcg,
                        "ap_inflation": rep_ap - full_ap,
                        "ndcg_inflation": rep_ndcg - full_ndcg,
                    }
                )

            per_topic_pool[qid] = {
                "pool_size": len(qrel),
                "pooled_relevant": pooled_rel,
                "corpus_eligible_relevant": corpus_rel,
                "reported_ap": rep_ap,
                "full_corpus_ap": full_ap,
                "reported_ndcg": rep_ndcg,
                "full_corpus_ndcg": full_ndcg,
            }

        inflated_topics.sort(key=lambda x: -x["ap_inflation"])
        profile_pooling[pname] = {
            "radius_miles": miles,
            "total_pool_pairs": sum(pool_sizes),
            "min_pool_size": min(pool_sizes),
            "mean_pool_size": statistics.mean(pool_sizes),
            "max_pool_size": max(pool_sizes),
            "reported_map_at_10": statistics.mean(reported_aps),
            "full_corpus_map_at_10": statistics.mean(full_corpus_aps),
            "map_inflation": statistics.mean(reported_aps) - statistics.mean(full_corpus_aps),
            "reported_ndcg_at_10": statistics.mean(reported_ndcgs),
            "full_corpus_ndcg_at_10": statistics.mean(full_corpus_ndcgs),
            "ndcg_inflation": statistics.mean(reported_ndcgs) - statistics.mean(full_corpus_ndcgs),
            "topics_with_ap_eq_1_0_reported": sum(1 for a in reported_aps if abs(a - 1.0) < 1e-9),
            "topics_with_ap_eq_1_0_full_corpus": sum(1 for a in full_corpus_aps if abs(a - 1.0) < 1e-9),
            "topics_inflated_gt_0_05": len(inflated_topics),
            "top_inflated_examples": inflated_topics[:8],
            "per_topic": per_topic_pool,
        }

    # Distance decay contrast across scale = 5, 10, 20, 25 mi
    decay_contrast = {}
    for scale_mi in (5, 10, 20, 25):
        vals = {
            f"{d_mi}mi": round(math.exp(-d_mi / scale_mi), 4)
            for d_mi in (1, 3, 5, 10)
        }
        vals["gap_1mi_to_5mi"] = round(vals["1mi"] - vals["5mi"], 4)
        vals["gap_1mi_to_10mi"] = round(vals["1mi"] - vals["10mi"], 4)
        decay_contrast[f"scale_{scale_mi}mi"] = vals

    return {
        "distance_blind_proxy": {
            "main": analyze_distance_blind(main_runs, main_qrels, main_metrics),
            "tier2": analyze_distance_blind(tier2_runs, tier2_qrels, tier2_metrics),
        },
        "cranfield_pool_sizes": {
            "main_4sys": {
                "total_pairs": sum(main_pool_sizes),
                "min": min(main_pool_sizes),
                "mean": statistics.mean(main_pool_sizes),
                "max": max(main_pool_sizes),
            },
            "tier2_4sys": {
                "total_pairs": sum(tier2_pool_sizes),
                "min": min(tier2_pool_sizes),
                "mean": statistics.mean(tier2_pool_sizes),
                "max": max(tier2_pool_sizes),
            },
        },
        "profile_single_system_pooling": profile_pooling,
        "distance_decay_scale_contrast": decay_contrast,
    }


def run_live_end_user_walkthrough(
    venues: dict[str, dict[str, Any]],
    live_topic_rankings: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    from src.webapp.app import app as flask_app

    client = flask_app.test_client()

    # Scenarios designed against actual Flask /api/search interface (profile-based in bec7e35)
    scenarios = [
        {
            "id": "UX1",
            "label": "Single-word cuisine (Las Vegas default)",
            "query": "pizza",
            "lat": 36.12,
            "lon": -115.17,
            "profile": "moderate",
        },
        {
            "id": "UX2",
            "label": "Dish and vibe query (Las Vegas)",
            "query": "patio brunch",
            "lat": 36.12,
            "lon": -115.17,
            "profile": "moderate",
        },
        {
            "id": "UX3",
            "label": "Accented UTF-8 query (Montreal)",
            "query": "café",
            "lat": 45.50,
            "lon": -73.57,
            "profile": "moderate",
        },
        {
            "id": "UX4",
            "label": "Multi-constraint family query (Phoenix)",
            "query": "outdoor patio pizza good for kids",
            "lat": 33.45,
            "lon": -112.07,
            "profile": "moderate",
        },
        {
            "id": "UX5",
            "label": "Sparse small-market query (Urbana-Champaign, tightest profile: lazy 10 mi)",
            "query": "thai",
            "lat": 40.11,
            "lon": -88.24,
            "profile": "lazy",
        },
        {
            "id": "UX6",
            "label": "Out-of-coverage coordinate (Chicago, IL)",
            "query": "pizza",
            "lat": 41.88,
            "lon": -87.63,
            "profile": "foodie",
        },
    ]

    walkthrough_results = []
    ux_top10_slots = 0
    ux_closed_slots = 0
    ux_unknown_kids = 0
    ux_unknown_outdoor = 0

    for sc in scenarios:
        resp = client.get(
            "/api/search",
            query_string={
                "query": sc["query"],
                "lat": sc["lat"],
                "lon": sc["lon"],
                "profile": sc["profile"],
                "top_k": 10,
                "candidate_limit": 50,
            },
        )
        payload = resp.get_json()
        hyb = payload.get("hybrid_ranking", [])
        bm25 = payload.get("bm25_ranking", [])

        top10 = hyb[:10]
        closed_in_top10 = 0
        unk_kids = 0
        unk_outdoor = 0
        top5_summary = []
        for idx, item in enumerate(top10, 1):
            v = venues.get(item["restaurant_id"], {})
            is_open = v.get("is_open")
            gfk = v.get("GoodForKids")
            out = v.get("OutdoorSeating")
            if is_open == 0:
                closed_in_top10 += 1
            if gfk is None:
                unk_kids += 1
            if out is None:
                unk_outdoor += 1
            if idx <= 5:
                top5_summary.append(
                    {
                        "rank": idx,
                        "restaurant_id": item["restaurant_id"],
                        "name": item["name"],
                        "distance_m": round(item["distance_meters"], 1),
                        "bm25_score": round(item["bm25_score"], 4),
                        "spatial_score": round(item["spatial_score"], 4),
                        "final_score": round(item["final_score"], 4),
                        "is_open": is_open,
                        "GoodForKids": gfk,
                        "OutdoorSeating": out,
                        "label": v.get("label"),
                    }
                )

        ux_top10_slots += len(top10)
        ux_closed_slots += closed_in_top10
        ux_unknown_kids += unk_kids
        ux_unknown_outdoor += unk_outdoor

        walkthrough_results.append(
            {
                **sc,
                "http_status": resp.status_code,
                "returned_profile": payload.get("profile"),
                "returned_radius_miles": payload.get("radius_miles"),
                "bm25_returned_count": len(bm25),
                "hybrid_returned_count": len(hyb),
                "top10_evaluated": len(top10),
                "top10_closed_count": closed_in_top10,
                "top10_unknown_good_for_kids": unk_kids,
                "top10_unknown_outdoor_seating": unk_outdoor,
                "top5": top5_summary,
            }
        )

    # Also verify UX quality across all 25 benchmark topics (Tier 2 live top-10)
    def summarize_suite_ux(method_key: str) -> dict[str, Any]:
        total_slots = 0
        closed_slots = 0
        unk_kids = 0
        unk_outdoor = 0
        unk_any_ui_card = 0
        for qid, entry in live_topic_rankings.items():
            for row in entry[method_key]:
                v = venues[row["restaurant_id"]]
                total_slots += 1
                if v.get("is_open") == 0:
                    closed_slots += 1
                k_unk = v.get("GoodForKids") is None
                o_unk = v.get("OutdoorSeating") is None
                if k_unk:
                    unk_kids += 1
                if o_unk:
                    unk_outdoor += 1
                if k_unk or o_unk:
                    unk_any_ui_card += 1
        return {
            "total_slots": total_slots,
            "closed_slots": closed_slots,
            "closed_pct": round(100.0 * closed_slots / total_slots, 2) if total_slots else 0.0,
            "unknown_good_for_kids": unk_kids,
            "unknown_good_for_kids_pct": round(100.0 * unk_kids / total_slots, 2) if total_slots else 0.0,
            "unknown_outdoor_seating": unk_outdoor,
            "unknown_outdoor_seating_pct": round(100.0 * unk_outdoor / total_slots, 2) if total_slots else 0.0,
            "unknown_either_card_badge": unk_any_ui_card,
            "unknown_either_card_badge_pct": round(100.0 * unk_any_ui_card / total_slots, 2) if total_slots else 0.0,
        }

    return {
        "api_notes": {
            "profile_only_radius": True,
            "supported_profiles": {"lazy": 10, "moderate": 20, "foodie": 25},
            "server_returns_candidate_limit_instead_of_top_k": True,
            "ui_displays_is_open_warning": False,
        },
        "scenarios": walkthrough_results,
        "walkthrough_aggregate": {
            "total_top10_slots": ux_top10_slots,
            "closed_slots": ux_closed_slots,
            "closed_pct": round(100.0 * ux_closed_slots / ux_top10_slots, 2) if ux_top10_slots else 0.0,
            "unknown_good_for_kids": ux_unknown_kids,
            "unknown_good_for_kids_pct": round(100.0 * ux_unknown_kids / ux_top10_slots, 2) if ux_top10_slots else 0.0,
            "unknown_outdoor_seating": ux_unknown_outdoor,
            "unknown_outdoor_seating_pct": round(100.0 * ux_unknown_outdoor / ux_top10_slots, 2) if ux_top10_slots else 0.0,
        },
        "suite_25_topics_ux_quality": {
            "radius_bm25": summarize_suite_ux("radius_bm25"),
            "hybrid_minmax": summarize_suite_ux("hybrid_minmax"),
            "hybrid_maxratio": summarize_suite_ux("hybrid_maxratio"),
        },
    }


def verify_metric_parity(
    topics: list[dict[str, str]],
    runs: dict[str, Any],
    qrels: dict[str, Any],
    metrics_json: dict[str, Any],
    label: str,
) -> None:
    for method in ("bm25", "distance", "hybrid", "radius_bm25"):
        aps = []
        ndcgs = []
        for topic in topics:
            qid = topic["id"]
            ap, ndcg = ap_ndcg(runs[qid][method], qrels[qid])
            aps.append(ap)
            ndcgs.append(ndcg)
        calc_map = statistics.mean(aps)
        calc_ndcg = statistics.mean(ndcgs)
        exp_map = metrics_json["summary"][method]["map_at_10"]
        exp_ndcg = metrics_json["summary"][method]["ndcg_at_10"]
        assert abs(calc_map - exp_map) < 1e-6, f"{label} {method} MAP mismatch: {calc_map} vs {exp_map}"
        assert abs(calc_ndcg - exp_ndcg) < 1e-6, f"{label} {method} NDCG mismatch: {calc_ndcg} vs {exp_ndcg}"


def main() -> None:
    topics = read_topics()
    assert len(topics) == 25, f"Expected 25 topics, got {len(topics)}"

    jsonl_full = load_jsonl_full(REPO_ROOT / "data/restaurants.jsonl")
    metadata = load_jsonl_metadata(REPO_ROOT / "data/restaurants.jsonl")
    venues = load_geojson_venues(REPO_ROOT / "src/resources/restaurant_reviews.geojson")

    main_metrics = json.loads((REPO_ROOT / "evaluation/results/metrics.json").read_text(encoding="utf-8"))
    main_runs = json.loads((REPO_ROOT / "evaluation/results/runs.json").read_text(encoding="utf-8"))
    main_qrels = json.loads((REPO_ROOT / "evaluation/results/proxy_qrels.json").read_text(encoding="utf-8"))

    t2_dir = MYDISK_ROOT / "docs/research/tier2_eval_output"
    tier2_metrics = json.loads((t2_dir / "metrics.json").read_text(encoding="utf-8"))
    tier2_runs = json.loads((t2_dir / "runs.json").read_text(encoding="utf-8"))
    tier2_qrels = json.loads((t2_dir / "proxy_qrels.json").read_text(encoding="utf-8"))

    all_profiles = json.loads(
        (REPO_ROOT / "evaluation/results/profiles/all_profiles.json").read_text(encoding="utf-8")
    )

    # Sanity assertion 1: verify exact recomputation of main and Tier 2 aggregates
    verify_metric_parity(topics, main_runs, main_qrels, main_metrics, "main")
    verify_metric_parity(topics, tier2_runs, tier2_qrels, tier2_metrics, "tier2")

    # Module 1: Topic coverage and metrics
    coverage_and_metrics = compute_topic_coverage_and_metrics(
        topics, venues, main_metrics, tier2_metrics, all_profiles
    )

    # Build spatial index and Lucene searcher once
    rtree_idx, rtree_rows = build_rtree(str(REPO_ROOT / "src/resources/restaurant_reviews.csv"))
    spatial_candidates = rtree_candidate_provider(rtree_idx, rtree_rows, metadata_by_id=metadata)
    lucene_searcher = open_searcher(REPO_ROOT / "geosearch_work/index")
    filtered_bm25 = pyserini_filtered_bm25_search(lucene_searcher)

    try:
        # Module 4 (run before Module 2 so live scores flow into case studies)
        norm_bench = benchmark_bm25_normalization(
            topics,
            venues,
            spatial_candidates,
            filtered_bm25,
            tier2_runs,
            tier2_qrels,
            tier2_metrics,
        )
    finally:
        lucene_searcher.close()

    # Module 2: Strength and failure cases (with live component scores)
    cases = extract_strength_and_failure_cases(
        topics,
        jsonl_full,
        coverage_and_metrics,
        norm_bench["live_topic_rankings"],
    )

    # Module 3: Quantified methodology biases
    methodology_biases = quantify_methodology_biases(
        topics,
        venues,
        main_runs,
        main_qrels,
        main_metrics,
        tier2_runs,
        tier2_qrels,
        tier2_metrics,
        all_profiles,
    )

    # Module 5: Live Flask /api/search end-user walkthrough
    live_ux = run_live_end_user_walkthrough(venues, norm_bench["live_topic_rankings"])

    # Drop duplicate bulky all-25 live rankings once cases are extracted? Keep compact version!
    norm_bench_output = {
        "pizza_case_study": norm_bench["pizza_case_study"],
        "suite_25_topics": norm_bench["suite_25_topics"],
    }

    output = {
        "provenance": {
            "repo_root": str(REPO_ROOT),
            "branch": "isaac/data-cleaning-prep",
            "commits": {
                "origin_main": git_rev_short("origin/main"),
                "origin_food_profile_based_eval": git_rev_short("origin/food_profile_based_eval"),
                "isaac_data_cleaning_prep_head": git_rev_short("HEAD"),
                "tier1_commit": git_rev_short("HEAD~1"),
                "tier2_commit": git_rev_short("HEAD"),
            },
        },
        "topic_coverage_and_metrics": coverage_and_metrics,
        "strength_and_failure_cases": cases,
        "methodology_biases": methodology_biases,
        "bm25_normalization_benchmark": norm_bench_output,
        "live_end_user_walkthrough": live_ux,
    }

    # Check for NaN before writing
    serialized = json.dumps(output, indent=2, allow_nan=False)
    OUTPUT_JSON.write_text(serialized + "\n", encoding="utf-8")

    # Verify GeoSearch-IR-CS410 working tree is untouched
    git_status = subprocess.check_output(
        ["git", "-C", str(REPO_ROOT), "status", "--porcelain"],
        text=True,
    ).strip()
    assert git_status == "", f"GeoSearch-IR-CS410 working tree modified: {git_status}"

    print("SUCCESS: Wrote", OUTPUT_JSON)
    print("Provenance commits:", json.dumps(output["provenance"]["commits"]))
    print("\n--- Normalization 25-topic summary ---")
    print(json.dumps(norm_bench_output["suite_25_topics"]["summary"], indent=2))
    print("\n--- Normalization W/T/L ---")
    print(json.dumps(norm_bench_output["suite_25_topics"]["wtl"], indent=2))
    print("\n--- Pizza case study summary ---")
    print(
        f"min={norm_bench_output['pizza_case_study']['candidate_bm25_min']:.4f}, "
        f"max={norm_bench_output['pizza_case_study']['candidate_bm25_max']:.4f}, "
        f"spread={norm_bench_output['pizza_case_study']['candidate_bm25_spread_pct']:.2f}%, "
        f"top5_mean_dist: min-max={norm_bench_output['pizza_case_study']['min_max_top5_mean_dist_m']:.0f}m vs "
        f"max-ratio={norm_bench_output['pizza_case_study']['max_ratio_top5_mean_dist_m']:.0f}m"
    )
    print("\n--- Methodology biases (distance-blind Tier 2) ---")
    db_t2 = methodology_biases["distance_blind_proxy"]["tier2"]
    print(
        json.dumps(
            {k: v for k, v in db_t2.items() if k != "per_topic"},
            indent=2,
        )
    )
    print("\n--- Profile pooling inflation ---")
    for p, info in methodology_biases["profile_single_system_pooling"].items():
        print(
            f"{p}: reported MAP={info['reported_map_at_10']:.4f} vs corpus MAP={info['full_corpus_map_at_10']:.4f} "
            f"(+{info['map_inflation']:.4f}); reported NDCG={info['reported_ndcg_at_10']:.4f} vs corpus NDCG={info['full_corpus_ndcg_at_10']:.4f} "
            f"(+{info['ndcg_inflation']:.4f})"
        )
    print("\n--- Live UX summary ---")
    print(json.dumps(live_ux["walkthrough_aggregate"], indent=2))
    print(json.dumps(live_ux["suite_25_topics_ux_quality"]["hybrid_minmax"], indent=2))


if __name__ == "__main__":
    main()
