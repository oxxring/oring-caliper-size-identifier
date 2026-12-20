#!/usr/bin/env python3
"""
OXXRING Multi-Standard O-Ring Caliper Size Identifier (AS568 / BS 1806 / ISO 3601 / JIS B2401).

Zero-dependency Python 3 library & CLI for reverse-identifying unknown O-rings from vernier
caliper measurements (ID + CS or OD + CS), with optional worn-seal compression recovery and
ISO 3601-1 Class B dimensional tolerance checks.

License: MIT
Reference: https://oxxring.com/pages/size-guide
"""

from __future__ import annotations

import argparse
import json
import math
import pathlib
from typing import Any, Dict, List, Optional

DATA_DIR = pathlib.Path(__file__).resolve().parent.parent / "data"


def iso3601_class_b_tolerances(id_mm: float, cs_mm: float) -> Dict[str, float]:
    """Return ISO 3601-1 Class B nominal tolerance limits (+/- mm) for ID and CS."""
    if cs_mm <= 1.80:
        tol_cs = 0.08
    elif cs_mm <= 2.65:
        tol_cs = 0.09
    elif cs_mm <= 3.55:
        tol_cs = 0.10
    elif cs_mm <= 5.33:
        tol_cs = 0.13
    elif cs_mm <= 7.00:
        tol_cs = 0.15
    else:
        tol_cs = 0.18

    tol_id = round(max(0.12, ((id_mm ** 0.95) * 0.009) + 0.11), 2)
    return {"tol_id_mm": tol_id, "tol_cs_mm": tol_cs}


def load_catalog() -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []

    as568 = json.loads((DATA_DIR / "as568_dimensions_si.json").read_text(encoding="utf-8"))
    for r in as568["rows"]:
        dash = r["dash"]
        bs_alias = f"BS-{dash}" if dash.isdigit() and 4 <= int(dash) <= 475 else None
        rows.append({
            "designation": r["designation"],
            "standard": "AS568",
            "bs1806_equivalent": bs_alias,
            "id_mm": float(r["id_mm"]),
            "cs_mm": float(r["cs_mm"]),
            "od_mm": float(r["od_mm"]),
            "lookup_url": "https://oxxring.com/collections/as568-o-rings",
        })

    metric = json.loads((DATA_DIR / "iso3601_metric_common_si.json").read_text(encoding="utf-8"))
    for r in metric["rows"]:
        rows.append({
            "designation": r["designation"],
            "standard": "ISO 3601 Metric",
            "bs1806_equivalent": None,
            "id_mm": float(r["id_mm"]),
            "cs_mm": float(r["cs_mm"]),
            "od_mm": float(r["od_mm"]),
            "lookup_url": "https://oxxring.com/collections/din-iso-metric-o-rings",
        })

    jis = json.loads((DATA_DIR / "jis_b2401_common_si.json").read_text(encoding="utf-8"))
    for r in jis["rows"]:
        rows.append({
            "designation": r["designation"],
            "standard": "JIS B2401",
            "bs1806_equivalent": None,
            "id_mm": float(r["id_mm"]),
            "cs_mm": float(r["cs_mm"]),
            "od_mm": float(r["od_mm"]),
            "lookup_url": "https://oxxring.com/pages/size-guide",
        })

    return rows


def identify_oring(
    measured_cs_mm: float,
    measured_id_mm: Optional[float] = None,
    measured_od_mm: Optional[float] = None,
    wear_comp_pct: float = 0.0,
    standards: Optional[List[str]] = None,
    top_k: int = 5,
) -> Dict[str, Any]:
    """Fuzzy reverse-identify standard O-ring sizes from vernier caliper readings."""
    if measured_cs_mm <= 0:
        raise ValueError("measured_cs_mm must be positive")
    if measured_id_mm is None and measured_od_mm is None:
        raise ValueError("Provide either measured_id_mm or measured_od_mm")
    if not (0.0 <= wear_comp_pct <= 20.0):
        raise ValueError("wear_comp_pct must be between 0 and 20")

    cs_eff = measured_cs_mm / (1.0 - wear_comp_pct / 100.0) if wear_comp_pct > 0 else measured_cs_mm
    if measured_id_mm is not None:
        id_eff = measured_id_mm
        input_mode = "ID_AND_CS"
    else:
        assert measured_od_mm is not None
        id_eff = measured_od_mm - 2.0 * measured_cs_mm
        input_mode = "OD_AND_CS"

    if id_eff <= 0:
        raise ValueError("Derived ID must be positive; check OD vs CS measurements")

    allowed = {s.strip().upper() for s in standards} if standards else None
    catalog = load_catalog()
    scored = []

    for item in catalog:
        std_key = item["standard"].upper()
        if allowed and not any(a in std_key for a in allowed):
            continue

        tol = iso3601_class_b_tolerances(item["id_mm"], item["cs_mm"])
        d_id = id_eff - item["id_mm"]
        d_cs = cs_eff - item["cs_mm"]

        # Weighted normalized score: CS carries 2.5x weight because caliper CS reading is stiffer than ID
        norm_id = abs(d_id) / max(tol["tol_id_mm"], 0.15)
        norm_cs = abs(d_cs) / max(tol["tol_cs_mm"], 0.08)
        weighted_score = math.sqrt((norm_id ** 2) + ((2.5 * norm_cs) ** 2))

        within_id = abs(d_id) <= tol["tol_id_mm"]
        within_cs = abs(d_cs) <= tol["tol_cs_mm"]

        if within_id and within_cs:
            confidence = "EXACT_ISO_CLASS_B"
        elif abs(d_id) <= 2.5 * tol["tol_id_mm"] and abs(d_cs) <= 2.5 * tol["tol_cs_mm"]:
            confidence = "CLOSE_WORN_OR_STRETCHED"
        else:
            confidence = "NEAREST_CANDIDATE"

        scored.append((
            weighted_score,
            {
                "designation": item["designation"],
                "standard": item["standard"],
                "bs1806_equivalent": item["bs1806_equivalent"],
                "nominal_id_mm": item["id_mm"],
                "nominal_cs_mm": item["cs_mm"],
                "nominal_od_mm": item["od_mm"],
                "delta_id_mm": round(d_id, 3),
                "delta_cs_mm": round(d_cs, 3),
                "iso3601_tol_id_mm": tol["tol_id_mm"],
                "iso3601_tol_cs_mm": tol["tol_cs_mm"],
                "within_iso_class_b": within_id and within_cs,
                "match_confidence": confidence,
                "score": round(weighted_score, 3),
                "lookup_url": item["lookup_url"],
            },
        ))

    scored.sort(key=lambda x: (x[0], abs(x[1]["delta_cs_mm"]), abs(x[1]["delta_id_mm"])))
    matches = [m for _, m in scored[:top_k]]

    return {
        "input_mode": input_mode,
        "effective_id_mm": round(id_eff, 3),
        "effective_cs_mm": round(cs_eff, 3),
        "wear_comp_pct": wear_comp_pct,
        "catalog_size_searched": len(catalog),
        "top_matches": matches,
        "size_guide_url": "https://oxxring.com/pages/size-guide",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="OXXRING O-Ring Caliper Size Identifier CLI")
    parser.add_argument("--id", type=float, default=None, help="Measured Inside Diameter (mm, or inches with --inch)")
    parser.add_argument("--od", type=float, default=None, help="Measured Outside Diameter (mm, or inches with --inch)")
    parser.add_argument("--cs", type=float, required=True, help="Measured Cross-Section (mm, or inches with --inch)")
    parser.add_argument("--inch", action="store_true", help="Interpret input dimensions in inches")
    parser.add_argument("--wear-pct", type=float, default=0.0, help="Worn/flattened cross-section recovery %% (0-10)")
    parser.add_argument("--top", type=int, default=5, help="Number of top candidates to return")
    args = parser.parse_args()

    scale = 25.4 if args.inch else 1.0
    id_mm = args.id * scale if args.id is not None else None
    od_mm = args.od * scale if args.od is not None else None
    cs_mm = args.cs * scale

    result = identify_oring(
        measured_cs_mm=cs_mm,
        measured_id_mm=id_mm,
        measured_od_mm=od_mm,
        wear_comp_pct=args.wear_pct,
        top_k=args.top,
    )
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
