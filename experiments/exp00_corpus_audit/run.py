"""Experiment 00: Full Corpus Audit, Reproducibility Verification, and Dunand <-> OCBI Cross-Alignment."""
from __future__ import annotations

import hashlib
import json
import math
import pathlib
import platform
import re
import sys
from collections import Counter, defaultdict

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

import numpy as np
import scipy

import byblos_analysis as ba
from ocbi_corpus import load_ocbi, ELAMICON_PATH

EXP_DIR = pathlib.Path(__file__).resolve().parent


def entropy_and_ic(tokens):
    f = Counter(tokens)
    n = sum(f.values())
    h = -sum((v / n) * math.log2(v / n) for v in f.values())
    ic = sum(v * (v - 1) for v in f.values()) / (n * (n - 1)) if n > 1 else 0.0
    return n, len(f), h, ic


def verify_legacy_stats():
    cm = ba.mask(ba.c, "c")
    dm = ba.mask(ba.d, "d")
    c_toks = [x for r in cm for x in r if not x.startswith("?")]
    d_toks = [x for r in dm for x in r if not x.startswith("?")]
    cn, ct, ch, cic = entropy_and_ic(c_toks)
    dn, dt, dh, dic = entropy_and_ic(d_toks)
    all_types = set(c_toks) | set(d_toks)
    shared_types = set(c_toks) & set(d_toks)

    assert len(ba.c) == 15, f"Expected 15 lines in c, got {len(ba.c)}"
    assert len(ba.d) == 41, f"Expected 41 lines in d, got {len(ba.d)}"
    assert cn == 217, f"Expected 217 unmasked tokens in c, got {cn}"
    assert dn == 459, f"Expected 459 unmasked tokens in d, got {dn}"
    assert len(all_types) == 77, f"Expected 77 total types, got {len(all_types)}"
    assert len(shared_types) == 42, f"Expected 42 shared types, got {len(shared_types)}"
    assert abs(ch - 5.160485) < 1e-5
    assert abs(dh - 5.511482) < 1e-5
    assert abs(cic - 0.031618) < 1e-5
    assert abs(dic - 0.025887) < 1e-5

    d_rep = ba.stat(dm)
    assert d_rep == (217, 60, 20, 4, 2), f"Unexpected within-line d repeats: {d_rep}"

    return {
        "c": {"lines": len(ba.c), "raw_tokens": sum(map(len, ba.c)), "unmasked": cn, "types": ct, "entropy": round(ch, 6), "ic": round(cic, 6)},
        "d": {"lines": len(ba.d), "raw_tokens": sum(map(len, ba.d)), "unmasked": dn, "types": dt, "entropy": round(dh, 6), "ic": round(dic, 6)},
        "total_unmasked": cn + dn,
        "total_types": len(all_types),
        "shared_types": len(shared_types),
        "d_within_line_repeat_pairs_n2_to_6": list(d_rep),
        "all_assertions_passed": True,
    }


def align_tablet(dunand_rows, ocbi_ins, name):
    """Line-by-line comparison and exact-length alignment between Dunand (abjads) and OCBI (Maeder)."""
    assert len(dunand_rows) == len(ocbi_ins.lines), f"{name}: line count mismatch {len(dunand_rows)} vs {len(ocbi_ins.lines)}"
    aligned_pairs = []
    diffs = []
    for li, (d_row, o_toks) in enumerate(zip(dunand_rows, ocbi_ins.lines), 1):
        # Strip pure lacuna markers ('a') when checking sign slot counts, but keep 'x' (damaged sign)
        o_slots = [t for t in o_toks if not t.is_lacuna]
        o_lacunas = [i for i, t in enumerate(o_toks) if t.is_lacuna]
        if len(d_row) == len(o_slots):
            for pi, (ds, ot) in enumerate(zip(d_row, o_slots), 1):
                if ds.startswith("?") or ot.is_damaged:
                    diffs.append({
                        "tablet": name, "line": li, "pos": pi, "type": "uncertain_or_damaged",
                        "dunand": ds, "ocbi_cp": ot.codepoint, "ocbi_syl9": ot.syl9_group, "ocbi_uncertain": ot.is_uncertain,
                    })
                else:
                    aligned_pairs.append((ds, ot.codepoint, ot.syl9_group, ot.is_uncertain, f"{name}{li}:{pi}"))
        else:
            diffs.append({
                "tablet": name, "line": li, "type": "line_length_mismatch",
                "dunand_len": len(d_row), "ocbi_slots_len": len(o_slots), "ocbi_lacunas": len(o_lacunas),
                "dunand_line": d_row,
                "ocbi_line": [t.codepoint + ("?" if t.is_uncertain else "") for t in o_toks],
            })
    return aligned_pairs, diffs


def main():
    legacy = verify_legacy_stats()
    inscriptions, tables, hints, sha = load_ocbi()
    by_id = {ins.record_id: ins for ins in inscriptions}

    pairs_c, diffs_c = align_tablet(ba.c, by_id["c"], "c")
    pairs_d, diffs_d = align_tablet(ba.d, by_id["d"], "d")
    all_pairs = pairs_c + pairs_d

    # Build crosswalks: Dunand -> Syl9, Syl9 -> Dunand, Dunand -> PUA
    dun_to_syl9 = defaultdict(Counter)
    syl9_to_dun = defaultdict(Counter)
    dun_to_pua = defaultdict(Counter)
    pua_to_dun = defaultdict(Counter)

    for ds, cp, s9, unc, loc in all_pairs:
        dun_to_syl9[ds][s9] += 1
        syl9_to_dun[s9][ds] += 1
        dun_to_pua[ds][cp] += 1
        pua_to_dun[cp][ds] += 1

    # Detect splits (one Dunand ID -> multiple Syl9 groups) and merges (multiple Dunand IDs -> one Syl9 group)
    dun_splits = {d: dict(cnt) for d, cnt in dun_to_syl9.items() if len(cnt) > 1}
    syl9_merges = {g: dict(cnt) for g, cnt in syl9_to_dun.items() if len(cnt) > 1}

    # Resolve Maeder's embedded sound hints to Dunand IDs via PUA and Syl9
    pua_to_syl9 = {f"U+{ord(ch):04X}": gid for ch, gid in tables["syl9"].items()}
    resolved_hints = []
    for cps, val in hints.items():
        parts = [p for p in cps.split("_") if p] if "_" in cps else re.findall(r"U\+[0-9A-F]{4}", cps)
        s9s = [pua_to_syl9.get(p, "UNGRP") for p in parts]
        duns = [dict(syl9_to_dun.get(g, {})) for g in s9s]
        resolved_hints.append({"value": val, "pua": cps, "syl9": s9s, "dunand_in_cd": duns})

    # Inspect ungrouped PUA chars in BYBL
    ungrouped = Counter()
    per_inscr_summary = []
    for ins in inscriptions:
        toks = [t for ln in ins.lines for t in ln if not t.is_damaged and not t.is_lacuna]
        dmg = sum(1 for ln in ins.lines for t in ln if t.is_damaged)
        lac = sum(1 for ln in ins.lines for t in ln if t.is_lacuna)
        unc = sum(1 for t in toks if t.is_uncertain)
        s9s = [t.syl9_group for t in toks]
        for t in toks:
            if t.syl9_group and t.syl9_group.startswith("UNGRP_"):
                ungrouped[(t.codepoint, ins.record_id)] += 1
        n, nt, h, ic = entropy_and_ic(s9s) if s9s else (0, 0, 0.0, 0.0)
        per_inscr_summary.append({
            "id": ins.record_id,
            "tag": ins.corpus_tag,
            "tier": ins.tier,
            "dir": ins.direction,
            "var_dup": ins.is_variant_duplicate,
            "lines": len(ins.lines),
            "legible": n,
            "uncertain": unc,
            "damaged": dmg,
            "lacuna": lac,
            "unique_syl9": nt,
            "entropy": round(h, 4),
            "ic": round(ic, 5),
        })

    # Check specific disputed items: A520, A5555, A8', B11 vs G1, A3/A4/A9, E19, c15, d1, d41
    special_checks = {}
    for s in ["A520", "A5555", "A8", "A8'", "B11", "G1", "A3", "A4", "A9", "E19", "G13", "A10", "G17", "E7", "E6", "B5", "E8", "H1", "B10", "D4", "D3", "E14"]:
        special_checks[s] = {
            "syl9": dict(dun_to_syl9.get(s, {})),
            "pua": dict(dun_to_pua.get(s, {})),
        }

    # Check c15 specifically in both Dunand and OCBI
    c15_dunand = ba.c[14]
    c15_ocbi = [
        {"cp": t.codepoint, "syl9": t.syl9_group, "unc": t.is_uncertain, "dmg": t.is_damaged, "lac": t.is_lacuna}
        for t in by_id["c"].lines[14]
    ]

    # Check d1 and d41 in both Dunand and OCBI
    d1_ocbi = [
        {"cp": t.codepoint, "syl9": t.syl9_group, "unc": t.is_uncertain, "dmg": t.is_damaged, "lac": t.is_lacuna}
        for t in by_id["d"].lines[0]
    ]
    d41_ocbi = [
        {"cp": t.codepoint, "syl9": t.syl9_group, "unc": t.is_uncertain, "dmg": t.is_damaged, "lac": t.is_lacuna}
        for t in by_id["d"].lines[40]
    ]

    # Check coverage of c+d Syl9 vocabulary on held-out Dunand 1945/1978 inscriptions!
    cd_syl9 = set(syl9_to_dun.keys())
    heldout_dunand = [ins for ins in inscriptions if ins.tier in ("dunand_1945", "dunand_1978") and ins.record_id not in ("c", "d") and not ins.is_variant_duplicate]
    ho_cov = {}
    total_ho_toks = 0
    total_ho_in_cd = 0
    for ins in heldout_dunand:
        toks = [t.syl9_group for ln in ins.lines for t in ln if not t.is_damaged and not t.is_lacuna]
        in_cd = sum(1 for g in toks if g in cd_syl9)
        total_ho_toks += len(toks)
        total_ho_in_cd += in_cd
        ho_cov[ins.record_id] = {"legible": len(toks), "covered_by_cd_syl9": in_cd, "coverage": round(in_cd / len(toks), 4) if toks else 0.0}

    # Check if Spatula b / i word dividers appear as a distinct PUA sign in OCBI!
    # In Vita & Zamora: b has 4 dividers on lines 1, 2, 3, 6; i has dividers; j has dividers.
    # Let's inspect top signs in b, i, j that are absent or rare in c, d!
    b_toks = Counter(t.syl9_group for ln in by_id["b"].lines for t in ln if not t.is_damaged and not t.is_lacuna)
    i_toks = Counter(t.syl9_group for ln in by_id["i"].lines for t in ln if not t.is_damaged and not t.is_lacuna)
    b_i_only = {
        g: {"b": b_toks[g], "i": i_toks[g], "cd": sum(syl9_to_dun[g].values())}
        for g in (set(b_toks) | set(i_toks))
        if (b_toks[g] >= 2 or i_toks[g] >= 3) and sum(syl9_to_dun[g].values()) <= 2
    }

    # Freeze artifact splits
    splits = {
        "description": "Frozen artifact-level splits for BYBLOS Research Lab (zero overlap of physical artifacts).",
        "explored_bronze_tablets": ["c", "d"],
        "heldout_dunand_canonical_test": [ins.record_id for ins in heldout_dunand],
        "heldout_geas_extra_bybl": [ins.record_id for ins in inscriptions if ins.tier == "geas_bybl_extra" and not ins.is_variant_duplicate],
        "tentative_non_canonical": [ins.record_id for ins in inscriptions if ins.tier == "geas_tentative" and not ins.is_variant_duplicate],
        "note": "Tablets c and d were extensively explored in Rounds 1-6 and are NOT a blind test set. Dunand 1945/1978 artifacts (a, b, e, f, g, h, i, j, k, l, m, n) were NEVER used for key optimization in Rounds 1-6 and serve as our primary held-out evaluation suite.",
    }
    (ROOT / "data" / "processed" / "splits.json").write_text(json.dumps(splits, indent=2, ensure_ascii=False), encoding="utf-8")

    # Build canonical Dunand <-> Syl9 crosswalk JSON
    crosswalk = {
        "aligned_positions_c": len(pairs_c),
        "aligned_positions_d": len(pairs_d),
        "dunand_to_syl9": {k: dict(v) for k, v in sorted(dun_to_syl9.items())},
        "syl9_to_dunand": {k: dict(v) for k, v in sorted(syl9_to_dun.items())},
        "dunand_splits_in_syl9": dun_splits,
        "syl9_merges_of_dunand": syl9_merges,
        "resolved_embedded_hints": resolved_hints,
    }
    (ROOT / "data" / "processed" / "dunand_ocbi_crosswalk.json").write_text(
        json.dumps(crosswalk, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    config = {
        "experiment_id": "exp00_corpus_audit",
        "python_version": platform.python_version(),
        "numpy_version": np.__version__,
        "scipy_version": scipy.__version__,
        "elamicon_sha256": sha,
        "abjads_dunand_sha256": hashlib.sha256((ROOT / "data" / "external" / "text-version-dunand.txt").read_bytes()).hexdigest(),
        "seed": None,
    }
    metrics = {
        "legacy_cd_verification": legacy,
        "alignment": {
            "aligned_c": len(pairs_c),
            "aligned_d": len(pairs_d),
            "num_diffs_c": len(diffs_c),
            "num_diffs_d": len(diffs_d),
            "dunand_splits_count": len(dun_splits),
            "syl9_merges_count": len(syl9_merges),
        },
        "heldout_dunand_coverage_by_cd_syl9": {
            "total_legible_tokens": total_ho_toks,
            "covered_tokens": total_ho_in_cd,
            "coverage_rate": round(total_ho_in_cd / total_ho_toks, 4),
            "per_inscription": ho_cov,
        },
        "special_sign_checks": special_checks,
        "c15_audit": {"dunand": c15_dunand, "ocbi": c15_ocbi},
        "d1_audit": {"dunand": ba.d[0], "ocbi": d1_ocbi},
        "d41_audit": {"dunand": ba.d[40], "ocbi": d41_ocbi},
        "resolved_hints": resolved_hints,
        "b_i_rare_in_cd_candidates": b_i_only,
        "ungrouped_pua_in_bybl": {f"{cp}@{rec}": cnt for (cp, rec), cnt in ungrouped.items()},
        "diffs_c": diffs_c,
        "diffs_d": diffs_d,
        "per_inscription_summary": per_inscr_summary,
    }

    (EXP_DIR / "config.json").write_text(json.dumps(config, indent=2, ensure_ascii=False), encoding="utf-8")
    (EXP_DIR / "metrics.json").write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")

    # Print key findings clearly
    print("=== EXP 00: CORPUS AUDIT COMPLETE ===")
    print("Legacy c/d exact assertions:", legacy["all_assertions_passed"])
    print(f"Aligned c: {len(pairs_c)} tokens ({len(diffs_c)} diffs); Aligned d: {len(pairs_d)} tokens ({len(diffs_d)} diffs)")
    print("Dunand signs SPLIT by OCBI Syl9:", dun_splits)
    print("Dunand signs MERGED by OCBI Syl9:", syl9_merges)
    print("\nLine-length mismatches:")
    for df in diffs_c + diffs_d:
        if df["type"] == "line_length_mismatch":
            print(" ", df["tablet"], "line", df["line"], "dunand:", df["dunand_len"], "ocbi:", df["ocbi_slots_len"], "lac:", df["ocbi_lacunas"])
            print("    D:", df["dunand_line"])
            print("    O:", df["ocbi_line"])
    print("\nTablet c line 15 (b-snt 7 audit):")
    print("  Dunand:", c15_dunand)
    print("  OCBI:  ", [(x["cp"], x["syl9"], "UNC" if x["unc"] else "", "DMG" if x["dmg"] else "", "LAC" if x["lac"] else "") for x in c15_ocbi])
    print("\nResolved Maeder embedded hints -> Dunand IDs:")
    for h in resolved_hints:
        print(" ", h)
    print(f"\nHeld-out Dunand 1945/1978 coverage by c+d Syl9 vocab: {total_ho_in_cd}/{total_ho_toks} ({100*total_ho_in_cd/total_ho_toks:.1f}%)")
    for k, v in ho_cov.items():
        print(f"  {k:20s}: {v['covered_by_cd_syl9']:3d}/{v['legible']:3d} ({100*v['coverage']:5.1f}%)")
    print("\nSpecial signs (A520, A5555, A8', B11/G1, A3/A4/A9, E19):")
    for k in ["A520", "A5555", "A8", "A8'", "B11", "G1", "A3", "A4", "A9", "E19"]:
        print(f"  {k:6s}: {special_checks[k]}")
    print("\nHigh-freq signs in b/i that are rare/absent in c/d (word divider candidates?):")
    print(" ", b_i_only)


    # Check syl9_001 occurrences across ALL inscriptions (word divider verification!)
    div_locs = defaultdict(list)
    for ins in inscriptions:
        if ins.is_variant_duplicate:
            continue
        for li, ln in enumerate(ins.lines, 1):
            for pi, tok in enumerate(ln, 1):
                if tok.syl9_group == "syl9_001":
                    div_locs[ins.record_id].append((li, pi, tok.codepoint))
    print("\nsyl9_001 (word divider candidate) occurrences across corpus:")
    for rec, locs in sorted(div_locs.items()):
        print(f"  {rec:22s}: {len(locs):2d} at lines {sorted(set(l for l,_,_ in locs))} -> {locs[:8]}")

    # Check d10 explicitly for A5555
    print("\nTablet d line 10 audit (A5555):")
    print("  Dunand:", ba.d[9])
    print("  OCBI:  ", [(t.codepoint, t.syl9_group) for t in by_id["d"].lines[9]])

    # Check ungrouped PUA in BYBL
    print("\nUngrouped PUA in BYBL:", dict(ungrouped))

    # Update metrics with divider verification
    metrics["word_divider_syl9_001_locations"] = {k: v for k, v in div_locs.items()}
    (EXP_DIR / "metrics.json").write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
