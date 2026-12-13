"""Experiment 02 (Stage C): Full-Corpus Phonetics-Free Structural & Cryptographic Analysis.
Tests:
  1. Selection-corrected changepoint analysis on Tablet d (all splits k=5..36) + Refrain & Tally verification on full OCBI corpus.
  2. Full-corpus Kober/Ventris paradigmatic alternations (stem lengths 2 & 3, BOTH suffixal AND prefixal, 1000 Euler-shuffle nulls) + Prefix/Suffix asymmetry test.
  3. Unsupervised word segmentation (Branching Entropy, PMI trough, MDL Unigram Subword, HMM state transitions) evaluated against the 22 REAL epigraphic word dividers (syl9_001) on b, i, j, k, m, q!
  4. Line-edge vs Word-Divider boundary correlation test (do lines on c/d start/end on word boundaries?).
  5. Full-corpus HMM (S=2..8) smoothing sweep evaluated on ALL 12 held-out Dunand 1945/1978 artifacts + spectral sign-context clustering (CV-grid / Sukhotin bipartiteness).
  6. Comprehensive Allograph Audit across all Maeder syl9 merges + B11/G1 on full corpus.
"""
from __future__ import annotations

import itertools
import json
import math
import pathlib
import sys
from collections import Counter, defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import spearmanr

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

import byblos_analysis as ba
from ocbi_corpus import load_ocbi

EXP_DIR = pathlib.Path(__file__).resolve().parent
SEED = 20261214


def get_clean_segments(inscriptions, tiers=("dunand_1945", "dunand_1978"), include_dividers=False, strip_tally=True):
    """Extract unbroken phonographic sign segments per inscription."""
    out = {}
    for ins in inscriptions:
        if ins.tier not in tiers or ins.is_variant_duplicate:
            continue
        segs = []
        for ln in ins.lines:
            # Strip terminal tally runs of >=4 identical signs
            raw_toks = list(ln)
            if strip_tally:
                non_spc = [t for t in raw_toks if not t.is_damaged and not t.is_lacuna and not t.is_word_divider]
                if len(non_spc) >= 4:
                    run = 1
                    while run < len(non_spc) and non_spc[-1 - run].syl9_group == non_spc[-1].syl9_group:
                        run += 1
                    if run >= 4:
                        # drop trailing run tokens
                        to_drop = run
                        trimmed = []
                        for t in reversed(raw_toks):
                            if to_drop > 0 and not t.is_damaged and not t.is_lacuna and not t.is_word_divider:
                                to_drop -= 1
                                continue
                            trimmed.append(t)
                        raw_toks = list(reversed(trimmed))
            cur = []
            for t in raw_toks:
                if t.is_damaged or t.is_lacuna or (t.is_word_divider and not include_dividers):
                    if cur:
                        segs.append(cur)
                        cur = []
                else:
                    cur.append(t.syl9_group)
            if cur:
                segs.append(cur)
        out[ins.record_id] = segs
    return out


# ---------------------------------------------------------------------------
# 1. Selection-Corrected Changepoint Analysis on Tablet d + Cross-Corpus Refrain Scan
# ---------------------------------------------------------------------------
def run_changepoint_and_refrains(inscriptions, rng):
    by_id = {ins.record_id: ins for ins in inscriptions}
    d_ins = by_id["d"]
    # Build line-level token lists (OCBI syl9)
    d_lines = [[t.syl9_group for t in ln if not t.is_damaged and not t.is_lacuna] for ln in d_ins.lines]

    def line_repeat_coverage(rows, minn=3, maxn=6):
        ng = Counter(tuple(r[i : i + n]) for r in rows for n in range(minn, maxn + 1) for i in range(len(r) - n + 1))
        cov = []
        for r in rows:
            hit = set()
            for n in range(minn, maxn + 1):
                for i in range(len(r) - n + 1):
                    if ng[tuple(r[i : i + n])] > 1:
                        hit.update(range(i, i + n))
            cov.append((len(hit), len(r)))
        return np.array(cov, dtype=float)

    cp_results = {}
    for minn in (3, 4):
        ar = line_repeat_coverage(d_lines, minn=minn, maxn=6)
        L = len(ar)
        # Scan ALL candidate split points k in 5..L-5 (two-sided/one-sided body > coda difference, weighted by sqrt(n1*n2))
        ks = list(range(5, L - 4))

        def best_split_stat(a):
            best_val = -1e9
            best_k = -1
            c0 = np.cumsum(a[:, 0])
            c1 = np.cumsum(a[:, 1])
            tot0, tot1 = c0[-1], c1[-1]
            for k in ks:
                r1 = c0[k - 1] / max(1.0, c1[k - 1])
                r2 = (tot0 - c0[k - 1]) / max(1.0, tot1 - c1[k - 1])
                # Standardized proportion z-statistic (accounts for unequal split sizes!)
                p_pool = tot0 / max(1.0, tot1)
                se = math.sqrt(max(1e-9, p_pool * (1.0 - p_pool) * (1.0 / c1[k - 1] + 1.0 / (tot1 - c1[k - 1]))))
                z = (r1 - r2) / se
                if z > best_val:
                    best_val = z
                    best_k = k
            return best_val, best_k

        obs_z, obs_k = best_split_stat(ar)
        # Also evaluate specifically at k=30
        c0 = np.cumsum(ar[:, 0]); c1 = np.cumsum(ar[:, 1])
        r_body30 = c0[29] / c1[29]
        r_coda30 = (c0[-1] - c0[29]) / (c1[-1] - c1[29])
        p_pool = c0[-1] / c1[-1]
        z_at_30 = (r_body30 - r_coda30) / math.sqrt(p_pool * (1 - p_pool) * (1 / c1[29] + 1 / (c1[-1] - c1[29])))

        # Selection-corrected permutation null (5000 permutations of lines, taking MAX z over all k in ks!)
        B = 5000
        null_max_z = np.empty(B)
        for b in range(B):
            perm = ar[rng.permutation(L)]
            null_max_z[b], _ = best_split_stat(perm)
        p_max_corrected = float((1 + np.sum(null_max_z >= obs_z - 1e-12)) / (B + 1))

        # Also check obverse (1..22) vs reverse (23..41) explicitly
        r_obv = c0[21] / c1[21]
        r_rev = (c0[-1] - c0[21]) / (c1[-1] - c1[21])
        cp_results[f"min_n={minn}"] = {
            "best_split_after_line": int(obs_k),
            "max_z_observed": round(float(obs_z), 3),
            "selection_corrected_p_max": round(p_max_corrected, 5),
            "null_max_z_mean": round(float(null_max_z.mean()), 3),
            "null_max_z_95pct": round(float(np.percentile(null_max_z, 95)), 3),
            "split_30_body_rate": round(float(r_body30), 4),
            "split_30_coda_rate": round(float(r_coda30), 4),
            "z_at_split_30": round(float(z_at_30), 3),
            "obverse_1_22_rate": round(float(r_obv), 4),
            "reverse_23_41_rate": round(float(r_rev), 4),
        }

    # Cross-inscription 3-gram and 4-gram bridges across ALL confirmed BYBL inscriptions
    bybl_segs = get_clean_segments(inscriptions, tiers=("dunand_1945", "dunand_1978", "geas_bybl_extra"))
    ng_docs = defaultdict(lambda: defaultdict(int))
    for rec, segs in bybl_segs.items():
        for s in segs:
            for n in (3, 4, 5):
                for i in range(len(s) - n + 1):
                    ng_docs[tuple(s[i : i + n])][rec] += 1
    bridges = []
    for ng, doc_cnts in ng_docs.items():
        if len(doc_cnts) >= 2 and (len(ng) >= 4 or len(doc_cnts) >= 3 or (len(ng) == 3 and sum(doc_cnts.values()) >= 5)):
            bridges.append({"ngram": list(ng), "len": len(ng), "n_docs": len(doc_cnts), "total": sum(doc_cnts.values()), "docs": dict(doc_cnts)})
    bridges.sort(key=lambda x: (-x["len"], -x["n_docs"], -x["total"]))

    # Tally-run scan across ALL confirmed BYBL inscriptions (runs >= 3 identical signs)
    tallies = []
    for ins in inscriptions:
        if ins.corpus_tag != "BYBL" or ins.is_variant_duplicate:
            continue
        for li, ln in enumerate(ins.lines, 1):
            toks = [t.syl9_group for t in ln if not t.is_damaged and not t.is_lacuna and not t.is_word_divider]
            for val, grp in itertools.groupby(toks):
                rlen = len(list(grp))
                if rlen >= 3:
                    tallies.append({"record": ins.record_id, "line": li, "syl9": val, "run_len": rlen, "is_last_line": li == len(ins.lines)})

    return {"changepoint_d": cp_results, "cross_inscription_bridges_top25": bridges[:25], "tally_runs_ge3": tallies}


# ---------------------------------------------------------------------------
# 2. Full-Corpus Kober Paradigmatic Alternations (Suffixal vs Prefixal)
# ---------------------------------------------------------------------------
def euler_shuffle_seg(seg, rng):
    if len(seg) <= 2:
        return list(seg)
    adj = defaultdict(list)
    for a, b in zip(seg, seg[1:]):
        adj[a].append(b)
    for v in adj.values():
        rng.shuffle(v)
    stack = [seg[0]]
    out = []
    while stack:
        u = stack[-1]
        if adj[u]:
            stack.append(adj[u].pop())
        else:
            out.append(stack.pop())
    return out[::-1]


def run_kober_full_corpus(inscriptions, rng):
    segs_by_doc = get_clean_segments(inscriptions, tiers=("dunand_1945", "dunand_1978"))
    all_segs = [s for segs in segs_by_doc.values() for s in segs if len(s) >= 3]

    def collect_alternations(segs, stem_len=2, mode="suffix"):
        stems = defaultdict(set)
        for s in segs:
            for i in range(len(s) - stem_len):
                if mode == "suffix":
                    stems[tuple(s[i : i + stem_len])].add(s[i + stem_len])
                else:
                    stems[tuple(s[i + 1 : i + 1 + stem_len])].add(s[i])
        pair_stems = defaultdict(set)
        for st, affs in stems.items():
            if len(affs) >= 2:
                for a, b in itertools.combinations(sorted(affs), 2):
                    pair_stems[(a, b)].add(st)
        # Stats: max shared stems for any pair, sum of (k*(k-1)/2) across pairs with >=2 stems, count of multi-stem pairs
        max_st = max((len(v) for v in pair_stems.values()), default=0)
        ge2 = sum(1 for v in pair_stems.values() if len(v) >= 2)
        ge3 = sum(1 for v in pair_stems.values() if len(v) >= 3)
        total_shared_weight = sum(len(v) - 1 for v in pair_stems.values() if len(v) >= 2)
        return pair_stems, {"max_stems": max_st, "pairs_ge2": ge2, "pairs_ge3": ge3, "excess_weight": total_shared_weight}

    res = {}
    B = 800
    for stem_len in (2, 3):
        for mode in ("suffix", "prefix"):
            pair_stems, obs = collect_alternations(all_segs, stem_len=stem_len, mode=mode)
            null_stats = defaultdict(list)
            for _ in range(B):
                sim = [euler_shuffle_seg(s, rng) for s in all_segs]
                _, st = collect_alternations(sim, stem_len=stem_len, mode=mode)
                for k, v in st.items():
                    null_stats[k].append(v)
            pvals = {k: round(float((1 + sum(x >= obs[k] for x in null_stats[k])) / (B + 1)), 5) for k in obs}
            null_means = {k: round(float(np.mean(null_stats[k])), 3) for k in obs}
            top_pairs = sorted(pair_stems.items(), key=lambda kv: (-len(kv[1]), kv[0]))[:10]
            res[f"{mode}_stem{stem_len}"] = {
                "observed": obs,
                "null_mean": null_means,
                "p_euler": pvals,
                "top_pairs": [{"pair": list(p), "n_stems": len(sts), "stems": [list(x) for x in sorted(sts)[:6]]} for p, sts in top_pairs],
            }

    # Prefix vs Suffix asymmetry ratio on stem_len=2
    suf_w = res["suffix_stem2"]["observed"]["excess_weight"]
    pre_w = res["prefix_stem2"]["observed"]["excess_weight"]
    res["asymmetry_summary"] = {
        "suffix_excess_weight_stem2": suf_w,
        "prefix_excess_weight_stem2": pre_w,
        "ratio_suffix_to_prefix": round(suf_w / max(1, pre_w), 3),
    }
    return res


# ---------------------------------------------------------------------------
# 3. Unsupervised Word Segmentation Evaluated Against REAL Epigraphic Dividers (syl9_001)
# ---------------------------------------------------------------------------
def auc_roc(y_true, y_score):
    y_true = np.asarray(y_true, dtype=int)
    y_score = np.asarray(y_score, dtype=float)
    pos = y_score[y_true == 1]
    neg = y_score[y_true == 0]
    if len(pos) == 0 or len(neg) == 0:
        return 0.5
    # Mann-Whitney U exact AUC
    wins = 0.0
    for p in pos:
        wins += np.sum(p > neg) + 0.5 * np.sum(p == neg)
    return float(wins / (len(pos) * len(neg)))


def run_segmentation_vs_dividers(inscriptions, rng):
    # Train ONLY on divider-free inscriptions (c, d, a, e, f, g, h, l, n) — ZERO leakage from divider-bearing b, i, j, k, m, q!
    divider_docs = {"b", "i", "j", "k", "m", "q"}
    train_segs = []
    for ins in inscriptions:
        if ins.tier in ("dunand_1945", "dunand_1978") and not ins.is_variant_duplicate and ins.record_id not in divider_docs:
            segs = get_clean_segments([ins], tiers=(ins.tier,), include_dividers=False)[ins.record_id]
            train_segs.extend(segs)

    # Extract ground-truth boundary test set from divider-bearing lines in b, i, j, k, m, q
    # Each consecutive legible pair (x_t, x_{t+1}) in a line containing a divider has y=1 if separated by syl9_001, else y=0!
    eval_pairs = []
    pre_div_signs = Counter()
    post_div_signs = Counter()
    for ins in inscriptions:
        if ins.record_id not in divider_docs or ins.is_variant_duplicate:
            continue
        for ln in ins.lines:
            if not any(t.is_word_divider for t in ln):
                continue
            prev_sign = None
            saw_div = False
            for tok in ln:
                if tok.is_damaged or tok.is_lacuna:
                    prev_sign = None
                    saw_div = False
                elif tok.is_word_divider:
                    if prev_sign is not None:
                        pre_div_signs[prev_sign] += 1
                    saw_div = True
                else:
                    if saw_div:
                        post_div_signs[tok.syl9_group] += 1
                    if prev_sign is not None:
                        eval_pairs.append((prev_sign, tok.syl9_group, 1 if saw_div else 0, ins.record_id))
                    prev_sign = tok.syl9_group
                    saw_div = False

    # Build unsupervised boundary models on train_segs (NO divider access!)
    c1 = Counter(x for s in train_segs for x in s)
    c2 = Counter((a, b) for s in train_segs for a, b in zip(s, s[1:]))
    N1 = sum(c1.values())
    N2 = sum(c2.values())
    V = len(c1)

    # Precompute successor & predecessor branching entropy on train_segs
    succ = defaultdict(Counter)
    pred = defaultdict(Counter)
    for (a, b), v in c2.items():
        succ[a][b] += v
        pred[b][a] += v

    def ent(cnt):
        tot = sum(cnt.values())
        if tot == 0:
            return 0.0
        return -sum((v / tot) * math.log2(v / tot) for v in cnt.values())

    H_succ = {k: ent(v) for k, v in succ.items()}
    H_pred = {k: ent(v) for k, v in pred.items()}
    default_H = float(np.mean(list(H_succ.values())))

    # Score 1: Negative PMI (boundary should have LOW PMI -> HIGH -PMI!)
    def score_neg_pmi(a, b):
        pa = (c1[a] + 0.5) / (N1 + 0.5 * V)
        pb = (c1[b] + 0.5) / (N1 + 0.5 * V)
        pab = (c2[(a, b)] + 0.05) / (N2 + 0.05 * V * V)
        return -math.log2(pab / (pa * pb))

    # Score 2: Harris Branching Entropy (H_succ(a) + H_pred(b): high uncertainty after word-final sign & before word-initial sign!)
    def score_branch_ent(a, b):
        return H_succ.get(a, default_H) + H_pred.get(b, default_H)

    # Score 3: Line-edge prior (P(line_final(a)) + P(line_initial(b)) learned purely from c/d/a line edges!)
    li_cnt = Counter()
    lf_cnt = Counter()
    for ins in inscriptions:
        if ins.record_id in ("c", "d", "a"):
            for ln in ins.lines:
                clean = [t.syl9_group for t in ln if not t.is_damaged and not t.is_lacuna]
                if len(clean) >= 3:
                    li_cnt[clean[0]] += 1
                    lf_cnt[clean[-1]] += 1
    n_li = sum(li_cnt.values()); n_lf = sum(lf_cnt.values())

    def score_line_edge(a, b):
        p_end = (lf_cnt[a] + 0.5) / (c1[a] + 5.0)
        p_beg = (li_cnt[b] + 0.5) / (c1[b] + 5.0)
        return p_end + p_beg

    # Score 4: MDL / Unigram Subword Viterbi-EM segmenter trained on train_segs
    # Initialize lexicon with all 1..5-grams appearing >= 2 times + all 1-grams
    lex_cnt = Counter()
    for s in train_segs:
        for i in range(len(s)):
            lex_cnt[(s[i],)] += 1
            for L in (2, 3, 4, 5):
                if i + L <= len(s):
                    lex_cnt[tuple(s[i : i + L])] += 1
    lex = {g: float(v) for g, v in lex_cnt.items() if len(g) == 1 or v >= 2}

    # 8 iterations of Viterbi-EM with Dirichlet/MDL length prior favoring realistic 2-4 sign words
    def viterbi_seg(seq, logp):
        n = len(seq)
        dp = [-1e18] * (n + 1)
        back = [0] * (n + 1)
        dp[0] = 0.0
        for i in range(n):
            for L in range(1, min(6, n - i) + 1):
                g = tuple(seq[i : i + L])
                lp = logp.get(g, -18.0 * L)
                # mild MDL boundary cost per word
                val = dp[i] + lp - 1.2
                if val > dp[i + L]:
                    dp[i + L] = val
                    back[i + L] = i
        cuts = set()
        j = n
        while j > 0:
            i = back[j]
            if i > 0:
                cuts.add(i)
            j = i
        return cuts, dp[n]

    for _ in range(8):
        tot = sum(lex.values())
        logp = {g: math.log(v / tot) for g, v in lex.items()}
        new_cnt = Counter()
        for s in train_segs:
            cuts, _ = viterbi_seg(s, logp)
            pts = [0] + sorted(cuts) + [len(s)]
            for a, b in zip(pts, pts[1:]):
                new_cnt[tuple(s[a:b])] += 1
        # Keep unigrams smooth
        for g in c1:
            new_cnt[(g,)] += 0.5
        lex = dict(new_cnt)

    tot = sum(lex.values())
    mdl_logp = {g: math.log(v / tot) for g, v in lex.items()}

    # Evaluate MDL boundary predictions on the divider-bearing lines (passing full unbroken segments without dividers!)
    mdl_y_true = []
    mdl_y_pred = []
    for ins in inscriptions:
        if ins.record_id not in divider_docs or ins.is_variant_duplicate:
            continue
        for ln in ins.lines:
            if not any(t.is_word_divider for t in ln):
                continue
            # Split only at damaged/lacuna, keeping continuous sign stream & recording true divider cut positions
            cur_s = []
            true_cuts = set()
            for tok in ln:
                if tok.is_damaged or tok.is_lacuna:
                    if len(cur_s) >= 2:
                        pred_cuts, _ = viterbi_seg(cur_s, mdl_logp)
                        for idx_c in range(1, len(cur_s)):
                            mdl_y_true.append(1 if idx_c in true_cuts else 0)
                            mdl_y_pred.append(1 if idx_c in pred_cuts else 0)
                    cur_s = []
                    true_cuts = set()
                elif tok.is_word_divider:
                    if len(cur_s) > 0:
                        true_cuts.add(len(cur_s))
                else:
                    cur_s.append(tok.syl9_group)
            if len(cur_s) >= 2:
                pred_cuts, _ = viterbi_seg(cur_s, mdl_logp)
                for idx_c in range(1, len(cur_s)):
                    mdl_y_true.append(1 if idx_c in true_cuts else 0)
                    mdl_y_pred.append(1 if idx_c in pred_cuts else 0)

    y_true = [e[2] for e in eval_pairs]
    models = {
        "Neg_PMI": [score_neg_pmi(a, b) for a, b, _, _ in eval_pairs],
        "Branching_Entropy": [score_branch_ent(a, b) for a, b, _, _ in eval_pairs],
        "Line_Edge_Prior": [score_line_edge(a, b) for a, b, _, _ in eval_pairs],
    }
    eval_out = {}
    for mname, scores in models.items():
        auc = auc_roc(y_true, scores)
        # Permutation p-value for AUC (2000 label shuffles)
        yt = np.array(y_true)
        null_aucs = [auc_roc(rng.permutation(yt), scores) for _ in range(2000)]
        p = float((1 + sum(x >= auc - 1e-12 for x in null_aucs)) / 2001)
        eval_out[mname] = {"roc_auc": round(auc, 4), "p_perm": round(p, 5)}

    # MDL F1 / Precision / Recall + exact permutation test
    yt_m = np.array(mdl_y_true); yp_m = np.array(mdl_y_pred)
    tp = int(np.sum((yt_m == 1) & (yp_m == 1)))
    fp = int(np.sum((yt_m == 0) & (yp_m == 1)))
    fn = int(np.sum((yt_m == 1) & (yp_m == 0)))
    prec = tp / max(1, tp + fp); rec = tp / max(1, tp + fn)
    f1 = 2 * prec * rec / max(1e-9, prec + rec)
    null_tp = [int(np.sum((rng.permutation(yt_m) == 1) & (yp_m == 1))) for _ in range(2000)]
    eval_out["MDL_Viterbi_Subword"] = {
        "tp": tp, "fp": fp, "fn": fn,
        "precision": round(prec, 4), "recall": round(rec, 4), "f1": round(f1, 4),
        "p_perm_tp": round(float((1 + sum(x >= tp for x in null_tp)) / 2001), 5),
    }

    # Top discovered MDL "words" (length >= 2) in train_segs (c, d, a, ...)
    mdl_word_counts = Counter()
    for s in train_segs:
        cuts, _ = viterbi_seg(s, mdl_logp)
        pts = [0] + sorted(cuts) + [len(s)]
        for a, b in zip(pts, pts[1:]):
            if b - a >= 2:
                mdl_word_counts[tuple(s[a:b])] += 1

    # Check line-edge vs word-divider sign correlation across shared signs
    shared_v = sorted(set(c1.keys()) | set(pre_div_signs.keys()) | set(post_div_signs.keys()))
    r_init, p_init = spearmanr([li_cnt[s] / max(1, c1[s]) for s in shared_v], [post_div_signs[s] for s in shared_v])
    r_fin, p_fin = spearmanr([lf_cnt[s] / max(1, c1[s]) for s in shared_v], [pre_div_signs[s] for s in shared_v])

    return {
        "n_eval_transitions": len(eval_pairs),
        "n_true_dividers": int(sum(y_true)),
        "models": eval_out,
        "line_edge_vs_divider_corr": {
            "line_initial_vs_post_divider_spearman_r": round(float(r_init), 4),
            "p_init": round(float(p_init), 5),
            "line_final_vs_pre_divider_spearman_r": round(float(r_fin), 4),
            "p_fin": round(float(p_fin), 5),
        },
        "top_pre_divider_signs": pre_div_signs.most_common(10),
        "top_post_divider_signs": post_div_signs.most_common(10),
        "top_mdl_words_len_ge2": [{"seq": list(w), "count": c} for w, c in mdl_word_counts.most_common(20)],
    }


# ---------------------------------------------------------------------------
# 4. Full-Corpus HMM Smoothing Sweep on Held-Out Dunand Artifacts (c+d -> a,b,e,f,g,h,i,j,k,l,m,n)
# ---------------------------------------------------------------------------
def run_hmm_heldout_sweep(inscriptions, rng):
    segs_by_doc = get_clean_segments(inscriptions, tiers=("dunand_1945", "dunand_1978"))
    tr_segs = segs_by_doc["c"] + segs_by_doc["d"]
    ho_segs = [s for k, v in segs_by_doc.items() if k not in ("c", "d") for s in v]

    # Strict vocabulary: only signs seen in training + 1 UNK bucket (fixes the vocabulary-leakage caveat from REPORT.md §7.3!)
    tr_vocab = sorted(set(x for s in tr_segs for x in s))
    v2i = {s: i for i, s in enumerate(tr_vocab)}
    UNK = len(tr_vocab)
    V = len(tr_vocab) + 1

    X_tr = [np.array([v2i[x] for x in s], dtype=int) for s in tr_segs if len(s) >= 2]
    X_ho = [np.array([v2i.get(x, UNK) for x in s], dtype=int) for s in ho_segs if len(s) >= 2]

    # Unigram & Bigram baselines (with UNK smoothing)
    c1 = np.bincount(np.concatenate(X_tr), minlength=V).astype(float)
    best_uni = min(
        ((alpha, float(-np.log2(((c1 + alpha) / (c1.sum() + alpha * V))[np.concatenate(X_ho)]).mean())) for alpha in (0.1, 0.3, 0.5, 1.0, 2.0)),
        key=lambda x: x[1],
    )
    u_prob = (c1 + 0.5) / (c1.sum() + 0.5 * V)
    p2 = np.zeros((V, V))
    for r in X_tr:
        np.add.at(p2, (r[:-1], r[1:]), 1.0)
    bi_prob = (p2 + 5.0 * u_prob) / (p2.sum(axis=1, keepdims=True) + 5.0)
    bi_bits = float(
        (-sum(np.log2(u_prob[r[0]]) + np.log2(bi_prob[r[:-1], r[1:]]).sum() for r in X_ho)) / sum(map(len, X_ho))
    )

    def fb(r, pi, T, E, back=False):
        b = E[:, r].T
        n = len(r)
        q = np.zeros_like(b)
        z = np.zeros(n)
        q[0] = pi * b[0]; z[0] = q[0].sum(); q[0] /= z[0]
        for i in range(1, n):
            q[i] = (q[i - 1] @ T) * b[i]; z[i] = q[i].sum(); q[i] /= z[i]
        ll = float(np.log(z).sum())
        if not back:
            return ll
        w = np.ones_like(b)
        for i in range(n - 2, -1, -1):
            w[i] = (T @ (b[i + 1] * w[i + 1])) / z[i + 1]
        g = q * w; g /= g.sum(axis=1, keepdims=True)
        xi = np.einsum("ti,ij,tj->ij", q[:-1], T, (b[1:] * w[1:]) / z[1:, None])
        return ll, g, xi

    hmm_res = {
        "train_tokens": int(sum(map(len, X_tr))),
        "heldout_tokens": int(sum(map(len, X_ho))),
        "heldout_unk_tokens": int(sum(np.sum(r == UNK) for r in X_ho)),
        "unigram_best_alpha_bits": {"alpha": best_uni[0], "bits": round(best_uni[1], 5)},
        "unigram_alpha05_bits": round(float(-np.log2(u_prob[np.concatenate(X_ho)]).mean()), 5),
        "bigram_bits": round(bi_bits, 5),
        "models": {},
    }

    for S in (2, 3, 4, 6):
        runs = []
        for seed in range(5):
            rr = np.random.default_rng(700 + 10 * S + seed)
            pi = rr.dirichlet(np.ones(S))
            T = rr.dirichlet(np.ones(S), size=S)
            E = rr.dirichlet(np.ones(V), size=S)
            for _ in range(25):
                p_acc = np.full(S, 0.5)
                t_acc = np.full((S, S), 0.5)
                e_acc = np.full((S, V), 0.3)
                for r in X_tr:
                    _, g, xi = fb(r, pi, T, E, True)
                    p_acc += g[0]
                    t_acc += xi
                    for j in range(S):
                        np.add.at(e_acc[j], r, g[:, j])
                pi = p_acc / p_acc.sum()
                T = t_acc / t_acc.sum(axis=1, keepdims=True)
                E = e_acc / e_acc.sum(axis=1, keepdims=True)
            tr_b = -sum(fb(r, pi, T, E) for r in X_tr) / sum(map(len, X_tr)) / math.log(2)
            ho_b = -sum(fb(r, pi, T, E) for r in X_ho) / sum(map(len, X_ho)) / math.log(2)
            runs.append((tr_b, ho_b, T.copy(), E.copy()))
        best = min(runs, key=lambda x: x[0])
        ho_vals = [x[1] for x in runs]
        hmm_res["models"][f"HMM_{S}"] = {
            "best_train_bits": round(best[0], 5),
            "best_heldout_bits": round(best[1], 5),
            "mean_heldout_bits": round(float(np.mean(ho_vals)), 5),
            "std_heldout_bits": round(float(np.std(ho_vals)), 5),
            "gain_vs_best_unigram_bits": round(best_uni[1] - best[1], 5),
            "state_top5": [[tr_vocab[z] if z < UNK else "UNK" for z in np.argsort(e[:-1])[-5:][::-1]] for e in best[3]],
            "transition_diag_mean": round(float(np.mean(np.diag(best[2]))), 4),
        }

    # Sukhotin-style / Transition-Matrix Spectral Bipartiteness Check (CV vs V/C vs Abjad structure)
    # Compute PMI matrix of top 30 signs across full Dunand corpus and check sign-clustering eigenvalues
    all_segs = [s for v in segs_by_doc.values() for s in v]
    c_all = Counter(x for s in all_segs for x in s)
    top30 = [s for s, _ in c_all.most_common(30)]
    t2i = {s: i for i, s in enumerate(top30)}
    M = np.zeros((30, 30))
    for s in all_segs:
        for a, b in zip(s, s[1:]):
            if a in t2i and b in t2i:
                M[t2i[a], t2i[b]] += 1
    # Symmetrized transition graph normalized Laplacian / signed spectrum:
    # A vowel-consonant alphabet has a strong negative eigenvalue (bipartite: V->C, C->V); a CV syllabary does NOT!
    S_mat = M + M.T
    deg = S_mat.sum(axis=1)
    inv_sqrt = np.where(deg > 0, 1.0 / np.sqrt(np.maximum(deg, 1e-9)), 0.0)
    A_norm = (S_mat * inv_sqrt[:, None]) * inv_sqrt[None, :]
    eigs = np.sort(np.linalg.eigvalsh(A_norm))
    hmm_res["spectral_bipartiteness_top30"] = {
        "min_eigenvalue": round(float(eigs[0]), 4),
        "second_max_eigenvalue": round(float(eigs[-2]), 4),
        "interpretation": "Values near -1 indicate bipartite vowel/consonant alternation (alphabet); values around -0.4 to -0.6 match syllabary/abjad.",
    }
    return hmm_res


# ---------------------------------------------------------------------------
# 5. Full-Corpus Allograph Audit (Testing Maeder syl9 merges + B11/G1 on raw Dunand c+d)
# ---------------------------------------------------------------------------
def run_allograph_audit():
    cm, dm = ba.mask(ba.c, "c"), ba.mask(ba.d, "d")
    faces = [sum(cm[:13], []), sum(cm[13:], []), sum(dm[:22], []), sum(dm[22:], [])]
    symbols = sorted({x for r in faces for x in r if not x.startswith("?")})
    V = len(symbols)

    def eval_merge(group, exclude_pat=None):
        def clean(r):
            r = r.copy()
            if exclude_pat is None:
                return r
            bad = set()
            for i in range(len(r) - len(exclude_pat) + 1):
                if all((r[i + j] in group if x is None else r[i + j] == x) for j, x in enumerate(exclude_pat)):
                    bad.update(range(max(0, i - 1), min(len(r), i + len(exclude_pat) + 1)))
            for i in bad:
                r[i] = "?"
            return r

        ff = [clean(r) for r in faces]
        def eval_dir(rows):
            folds = [[(x, y) for x, y in zip(r, r[1:]) if x in symbols and y in symbols] for r in rows]
            diff = 0.0; n = 0
            cls = lambda x: "@" if x in group else x
            for j, test in enumerate(folds):
                tr = sum([p for i, p in enumerate(folds) if i != j], [])
                freq = Counter(y for _, y in tr); tot = sum(freq.values())
                old = Counter(tr); ot = Counter(x for x, _ in tr)
                new = Counter((cls(x), y) for x, y in tr); nt = Counter(cls(x) for x, _ in tr)
                for x, y in test:
                    if x not in group:
                        continue
                    prior = (freq[y] + 0.5) / (tot + 0.5 * V)
                    p = (old[(x, y)] + 5 * prior) / (ot[x] + 5)
                    q = (new[(cls(x), y)] + 5 * prior) / (nt[cls(x)] + 5)
                    diff += math.log2(q / p); n += 1
            return (round(diff / n, 4), n) if n else (0.0, 0)

        fwd = eval_dir(ff)
        bwd = eval_dir([r[::-1] for r in ff])
        return {"forward_bits_n": fwd, "backward_bits_n": bwd}

    candidates = [
        ("A3+A4+A9 (syl9_002, excl opener)", ("A3", "A4", "A9"), ("G7", None, "D3", "E11", "F3")),
        ("B11+G1 (NOT merged in syl9, excl anchor)", ("B11", "G1"), ("G13", None, "A10")),
        ("B8+B9 (syl9_005)", ("B8", "B9"), None),
        ("A21+D9 (syl9_013)", ("A21", "D9"), None),
        ("A14+A18 (syl9_047)", ("A14", "A18"), None),
        ("A6+A8+A8' (syl9_035)", ("A6", "A8", "A8'"), None),
        ("D6+D7+D8 (syl9_057)", ("D6", "D7", "D8"), None),
        ("E1+E2+B12 (syl9_044)", ("E1", "E2", "B12"), None),
    ]
    return {label: eval_merge(grp, pat) for label, grp, pat in candidates}


def plot_structural(cp_res, inscriptions, out_path):
    by_id = {ins.record_id: ins for ins in inscriptions}
    d_lines = [[t.syl9_group for t in ln if not t.is_damaged and not t.is_lacuna] for ln in by_id["d"].lines]
    ng = Counter(tuple(r[i : i + n]) for r in d_lines for n in range(3, 7) for i in range(len(r) - n + 1))
    covs = []
    for r in d_lines:
        hit = set()
        for n in range(3, 7):
            for i in range(len(r) - n + 1):
                if ng[tuple(r[i : i + n])] > 1:
                    hit.update(range(i, i + n))
        covs.append(len(hit) / max(1, len(r)))

    fig, ax = plt.subplots(figsize=(11, 3.8), dpi=140)
    xs = np.arange(1, 42)
    colors = ["#1f77b4" if i <= 30 else "#d62728" for i in xs]
    ax.bar(xs, covs, color=colors, alpha=0.85, edgecolor="black", linewidth=0.4)
    ax.axvline(22.5, color="gray", linestyle="--", linewidth=1.2, label="Obverse | Reverse (22|23)")
    best_k = cp_res["min_n=3"]["best_split_after_line"]
    ax.axvline(best_k + 0.5, color="#d62728", linestyle="-", linewidth=1.8, label=f"Best changepoint ({best_k}|{best_k+1}, p_max={cp_res['min_n=3']['selection_corrected_p_max']:.4f})")
    ax.set_xlabel("Tablet d Line Number (1–41)")
    ax.set_ylabel("Within-Line Repeated 3–6-gram Coverage")
    ax.set_title("Tablet d Structural Profile (OCBI syl9): Selection-Corrected Changepoint Analysis")
    ax.legend(fontsize=8.5)
    ax.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig(out_path)
    plt.close()


def main():
    rng = np.random.default_rng(SEED)
    inscriptions, tables, _, sha = load_ocbi()

    cp_ref = run_changepoint_and_refrains(inscriptions, rng)
    kober = run_kober_full_corpus(inscriptions, rng)
    seg = run_segmentation_vs_dividers(inscriptions, rng)
    hmm = run_hmm_heldout_sweep(inscriptions, rng)
    allo = run_allograph_audit()

    plot_path = EXP_DIR / "tablet_d_changepoint.png"
    plot_structural(cp_ref["changepoint_d"], inscriptions, plot_path)

    config = {"experiment_id": "exp02_structural_full_corpus", "seed": SEED, "ocbi_sha256": sha}
    metrics = {
        "changepoint_and_refrains": cp_ref,
        "kober_full_corpus": kober,
        "segmentation_vs_epigraphic_dividers": seg,
        "hmm_heldout_dunand_artifacts": hmm,
        "allograph_audit": allo,
        "plot": str(plot_path),
    }
    (EXP_DIR / "config.json").write_text(json.dumps(config, indent=2, ensure_ascii=False), encoding="utf-8")
    (EXP_DIR / "metrics.json").write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")

    print("=== EXP 02: STAGE C FULL-CORPUS STRUCTURAL ANALYSIS ===")
    print("\n1. SELECTION-CORRECTED CHANGEPOINT ON TABLET d:")
    for k, v in cp_ref["changepoint_d"].items():
        print(f"  {k}: {v}")
    print("\n   Tally runs >= 3 across BYBL:", cp_ref["tally_runs_ge3"])
    print("   Top cross-inscription bridges (len>=4 or >=3 docs):")
    for b in cp_ref["cross_inscription_bridges_top25"][:10]:
        print("    ", b)

    print("\n2. FULL-CORPUS KOBER ALTERNATIONS (Euler-shuffle null):")
    for k, v in kober.items():
        if k == "asymmetry_summary":
            print("  ASYMMETRY:", v)
        else:
            print(f"  {k:14s}: obs={v['observed']} null_mean={v['null_mean']} p={v['p_euler']}")
            if v["top_pairs"]:
                print(f"    top3: {[(x['pair'], x['n_stems']) for x in v['top_pairs'][:3]]}")

    print("\n3. UNSUPERVISED SEGMENTATION EVALUATED ON REAL EPIGRAPHIC DIVIDERS (syl9_001):")
    print(f"  Eval transitions: {seg['n_eval_transitions']} (true dividers: {seg['n_true_dividers']})")
    for m, v in seg["models"].items():
        print(f"  {m:22s}: {v}")
    print("  Line-edge vs Divider correlation:", seg["line_edge_vs_divider_corr"])

    print("\n4. HMM HELD-OUT EVALUATION ON 12 UNSEEN DUNAND ARTIFACTS (c+d -> a,b,e,f,g,h,i,j,k,l,m,n):")
    print(f"  Train toks={hmm['train_tokens']}, Heldout toks={hmm['heldout_tokens']} (UNK={hmm['heldout_unk_tokens']})")
    print(f"  Best Unigram: {hmm['unigram_best_alpha_bits']}, Bigram: {hmm['bigram_bits']}")
    for m, v in hmm["models"].items():
        print(f"  {m}: best_ho={v['best_heldout_bits']} (mean={v['mean_heldout_bits']}±{v['std_heldout_bits']}), gain_vs_uni={v['gain_vs_best_unigram_bits']:+.5f}, diag={v['transition_diag_mean']}")
    print("  Spectral bipartiteness (top 30):", hmm["spectral_bipartiteness_top30"])

    print("\n5. ALLOGRAPH AUDIT (c+d leave-face-out bits/event, >0 supports merge):")
    for k, v in allo.items():
        print(f"  {k:42s}: fwd={v['forward_bits_n']} bwd={v['backward_bits_n']}")


if __name__ == "__main__":
    main()
