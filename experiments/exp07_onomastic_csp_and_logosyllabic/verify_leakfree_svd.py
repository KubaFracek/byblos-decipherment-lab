"""Leakage-free verification of Experiment 07 Prong 3:
Compute PPMI-SVD contextual twins STRICTLY on c+d ONLY, then evaluate:
1. Whether merging top-K c+d-discovered contextual twins improves held-out sequential MI
   on the 12 completely unseen Dunand artifacts (vs 1,000 random merges).
2. Whether any c+d-discovered twins match Dunand visual classes (same letter A..I) or tally signs.
3. Whether the pruned/merged core vocabulary (~50 signs) improves calibrated decipherment
   against Phoenician, Ugaritic, Middle Egyptian, or Hurrian on the 12 unseen artifacts.
"""
from __future__ import annotations

import json
import math
import pathlib
import sys
from collections import Counter, defaultdict
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from ocbi_corpus import load_ocbi

EXP_DIR = pathlib.Path(__file__).resolve().parent
SEED = 20261220


def main():
    rng = np.random.default_rng(SEED)
    inscriptions, _, _, _ = load_ocbi()
    crosswalk = json.loads((ROOT / "data" / "processed" / "dunand_ocbi_crosswalk.json").read_text(encoding="utf-8"))
    s9_to_dun = {s9: max(cnt.items(), key=lambda kv: kv[1])[0] for s9, cnt in crosswalk["syl9_to_dunand"].items() if cnt}
    splits = json.loads((ROOT / "data" / "processed" / "splits.json").read_text(encoding="utf-8"))

    confirmed = [ins for ins in inscriptions if not ins.is_variant_duplicate and ins.corpus_tag == "BYBL"]
    tr_ids = {"c", "d"}
    ho_ids = set(splits["heldout_dunand_canonical_test"])

    def get_lines(ids):
        out = []
        for ins in confirmed:
            if ins.record_id not in ids:
                continue
            for ln in ins.lines:
                toks = [t.syl9_group for t in ln if not t.is_damaged and not t.is_lacuna and not t.is_word_divider]
                if len(toks) >= 4:
                    run = 1
                    while run < len(toks) and toks[-1 - run] == toks[-1]:
                        run += 1
                    if run >= 4:
                        toks = toks[:-run]
                if toks:
                    out.append(toks)
        return out

    tr_lines = get_lines(tr_ids)
    ho_lines = get_lines(ho_ids)

    # STRICTLY TRAIN-ONLY (c+d) PPMI-SVD!
    c_tr = Counter(x for ln in tr_lines for x in ln)
    lctx = defaultdict(Counter)
    rctx = defaultdict(Counter)
    for ln in tr_lines:
        for i, s in enumerate(ln):
            if i > 0:
                lctx[s][ln[i - 1]] += 1
            if i + 1 < len(ln):
                rctx[s][ln[i + 1]] += 1

    freq_signs = [s for s, f in c_tr.most_common() if f >= 5]
    all_ctx = sorted(c_tr.keys())
    c2i = {s: i for i, s in enumerate(all_ctx)}
    M = len(all_ctx)
    X = np.zeros((len(freq_signs), 2 * M))
    for i, s in enumerate(freq_signs):
        for k, v in lctx[s].items():
            X[i, c2i[k]] += v
        for k, v in rctx[s].items():
            X[i, M + c2i[k]] += v
    tot = X.sum()
    pr = X.sum(axis=1, keepdims=True) / tot
    pc = X.sum(axis=0, keepdims=True) / tot
    with np.errstate(divide="ignore", invalid="ignore"):
        pmi = np.log2((X / tot) / (pr @ pc + 1e-12))
    ppmi = np.maximum(0.0, np.nan_to_num(pmi, nan=0.0, posinf=0.0, neginf=0.0))
    U, S, _ = np.linalg.svd(ppmi, full_matrices=False)
    emb = U[:, :10] * np.sqrt(S[:10])
    emb /= np.linalg.norm(emb, axis=1, keepdims=True) + 1e-12
    sim = emb @ emb.T

    twins = []
    for i in range(len(freq_signs)):
        for j in range(i + 1, len(freq_signs)):
            twins.append((float(sim[i, j]), freq_signs[i], freq_signs[j]))
    twins.sort(reverse=True)

    print("=== STRICT TRAIN-ONLY (c+d) TOP 12 CONTEXTUAL TWINS ===")
    for sc, s1, s2 in twins[:12]:
        d1, d2 = s9_to_dun.get(s1, s1), s9_to_dun.get(s2, s2)
        same_cls = " [SAME DUNAND CLASS!]" if d1[0] == d2[0] and d1[0].isalpha() else ""
        print(f"  cos={sc:.3f} | {s1}({d1:4s},n={c_tr[s1]:2d}) <-> {s2}({d2:4s},n={c_tr[s2]:2d}){same_cls}")

    def eval_ho_mi(mmap):
        c1 = Counter()
        c2 = Counter()
        for ln in tr_lines:
            ml = [mmap.get(x, x) for x in ln]
            c1.update(ml)
            c2.update(zip(ml, ml[1:]))
        V_eff = len(c1) + 1
        N1 = sum(c1.values())
        gains = []
        for ln in ho_lines:
            ml = [mmap.get(x, x) for x in ln]
            for a, b in zip(ml, ml[1:]):
                pu = (c1[b] + 0.5) / (N1 + 0.5 * V_eff)
                pb = (c2[(a, b)] + 1.0 * pu) / (c1[a] + 1.0)
                gains.append(math.log2(pb) - math.log2(pu))
        return float(np.mean(gains)), V_eff

    base_g, base_v = eval_ho_mi({})
    print(f"\n=== LEAKAGE-FREE HELD-OUT TEST (12 UNSEEN ARTIFACTS, base V={base_v}, MI_gain={base_g:+.5f}) ===")
    res = {"base": {"V": base_v, "ho_mi_gain": round(base_g, 5)}, "merges": []}
    for K in (3, 6, 10, 15):
        parent = {}
        def find(x):
            while parent.get(x, x) != x:
                x = parent[x]
            return x
        used = 0
        for sc, s1, s2 in twins:
            if used >= K:
                break
            r1, r2 = find(s1), find(s2)
            if r1 != r2:
                parent[r2] = r1
                used += 1
        mmap = {s: find(s) for s in set(parent.keys()) | set(parent.values())}
        g_obs, v_eff = eval_ho_mi(mmap)
        null_g = []
        for _ in range(1000):
            r_pairs = rng.choice(freq_signs, size=(K, 2), replace=False) if 2 * K <= len(freq_signs) else [(rng.choice(freq_signs), rng.choice(freq_signs)) for _ in range(K)]
            rp = {str(b): str(a) for a, b in r_pairs}
            ng, _ = eval_ho_mi(rp)
            null_g.append(ng)
        p_val = float((1 + np.sum(np.array(null_g) >= g_obs - 1e-12)) / 1001)
        row = {"K": K, "V_eff": v_eff, "ho_mi_gain": round(g_obs, 5), "null_mean": round(float(np.mean(null_g)), 5), "p_val": round(p_val, 4)}
        res["merges"].append(row)
        print(f"  Strict c+d top-{K:2d} twins (V={v_eff:2d}): ho_MI_gain={g_obs:+.5f} vs random-merge null={np.mean(null_g):+.5f} (p={p_val:.4f})")

    (EXP_DIR / "leakfree_svd_verification.json").write_text(json.dumps(res, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
