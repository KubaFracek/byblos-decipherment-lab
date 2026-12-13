"""Experiment 01: Scale-Matched Script Typology Fingerprinting & Calibrated Decipherment Benchmark (Stage B)."""
from __future__ import annotations

import json
import math
import pathlib
import random
import re
import sys
from collections import Counter, defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

import byblos_analysis as ba
from ocbi_corpus import load_ocbi, ELAMICON_PATH
import comparanda as comp

EXP_DIR = pathlib.Path(__file__).resolve().parent
SEED = 20261213


def get_byblos_streams():
    """Return clean phonographic Byblos sign streams (excluding damaged, lacuna, word dividers, and terminal tally runs)."""
    inscriptions, tables, _, _ = load_ocbi()
    by_id = {ins.record_id: ins for ins in inscriptions}

    def extract_stream(ins, strip_tally=True):
        toks = []
        for ln in ins.lines:
            line_toks = [t.syl9_group for t in ln if not t.is_damaged and not t.is_lacuna and not t.is_word_divider]
            # Strip terminal tally runs of >=4 identical signs (e.g., c15 E19x7, e3 E19x5, q2 x7)
            if strip_tally and len(line_toks) >= 4:
                run = 1
                while run < len(line_toks) and line_toks[-1 - run] == line_toks[-1]:
                    run += 1
                if run >= 4:
                    line_toks = line_toks[:-run]
            toks.extend(line_toks)
        return toks

    d_ocbi = extract_stream(by_id["d"])
    c_ocbi = extract_stream(by_id["c"])
    dunand_all = []
    for ins in inscriptions:
        if ins.tier in ("dunand_1945", "dunand_1978") and not ins.is_variant_duplicate:
            dunand_all.extend(extract_stream(ins))

    # Also legacy Dunand raw d
    dm = ba.mask(ba.d, "d")
    d_dunand = [x for r in dm for x in r if not x.startswith("?")]

    # Extract epigraphic word-divider segment lengths (between syl9_001 dividers within unbroken line spans)
    div_word_lens = []
    div_examples = []
    for ins in inscriptions:
        if ins.tier not in ("dunand_1945", "dunand_1978", "geas_bybl_extra") or ins.is_variant_duplicate:
            continue
        for li, ln in enumerate(ins.lines, 1):
            # Only look at lines containing at least one word divider
            if not any(t.is_word_divider for t in ln):
                continue
            # Split by divider; keep segments bounded on BOTH sides by divider or clean line edge (no damaged/lacuna adjacent)
            segs = []
            cur = []
            cur_clean_left = True
            for tok in ln:
                if tok.is_word_divider:
                    if cur and cur_clean_left:
                        segs.append((len(cur), [x.syl9_group for x in cur], True))
                    cur = []
                    cur_clean_left = True
                elif tok.is_damaged or tok.is_lacuna:
                    cur = []
                    cur_clean_left = False
                else:
                    cur.append(tok)
            if cur and cur_clean_left:
                # Line-end segment: only include if not broken
                segs.append((len(cur), [x.syl9_group for x in cur], False))
            for length, s9s, strict_bounded in segs:
                if strict_bounded or ins.record_id in ("b", "i"):
                    div_word_lens.append(length)
                    div_examples.append((ins.record_id, li, length, s9s))

    return {
        "d_dunand": d_dunand,
        "d_ocbi_syl9": d_ocbi,
        "cd_ocbi_syl9": c_ocbi + d_ocbi,
        "dunand_all_syl9": dunand_all,
        "divider_word_lens": div_word_lens,
        "divider_examples": div_examples,
    }


def extract_linear_elamite_canonical():
    """Extract canonical phonetic sign stream of Linear Elamite using OCLEI character-picker groups in elamicon.js."""
    txt = ELAMICON_PATH.read_text(encoding="utf-8")
    le_slice = txt[: txt.find('b:"BYBL"')]
    # Parse OCLEI character picker groups from the first grouping block
    # Each line in OCLEI typegroups / phonetic groups maps PUA variants to a phonetic label
    m = re.search(r'h:"Phonetic values",av:oe\("((?:[^"\\]|\\.)*)"\)', le_slice)
    pua_to_grp = {}
    if m:
        dec = json.loads('"' + m.group(1) + '"')
        for gi, ln in enumerate(dec.strip().splitlines(), 1):
            for ch in ln:
                cp = ord(ch)
                if 0xE000 <= cp <= 0xF8FF:
                    pua_to_grp[f"LE_{cp:04X}"] = f"LE_G{gi:02d}"
    seqs = comp.load_linear_elamite_sequences()
    flat = [pua_to_grp.get(tok, tok) for s in seqs for tok in s]
    # Keep only grouped tokens if mapping succeeded
    if pua_to_grp:
        flat = [t for t in flat if t.startswith("LE_G")]
    return flat


def make_allograph_stream(words, k_variants=3, mode="random", rng=None):
    """Inflate an abjad stream by splitting each consonant into k_variants allographs.
    mode='random': uniform random graphic variants per token.
    mode='positional': word-initial vs medial vs final allograph (Arabic-like contextual variants).
    """
    out = []
    for w in words:
        L = len(w)
        for i, ch in enumerate(w):
            if mode == "random":
                v = int(rng.integers(k_variants))
            elif mode == "positional":
                if L == 1:
                    v = 0
                elif i == 0:
                    v = 0
                elif i == L - 1:
                    v = min(2, k_variants - 1)
                else:
                    v = 1
            else:
                v = 0
            out.append(f"{ch}_{v}")
    return out


def make_synthetic_semitic_cv(words, rng):
    """Simulate a realistic 3-vowel (a, i, u) + bare-coda Northwest Semitic C(V) syllabary from authentic words."""
    # Semitic vowel priors conditioned roughly on position (stem vowel a/i/u, final case/ending u/a/i or coda)
    vowels = ["a", "i", "u", "0"]
    out = []
    for w in words:
        L = len(w)
        for i, ch in enumerate(w):
            if i == L - 1:
                v = rng.choice(vowels, p=[0.28, 0.22, 0.25, 0.25])
            elif i == 0:
                v = rng.choice(["a", "i", "u"], p=[0.50, 0.28, 0.22])
            else:
                v = rng.choice(vowels, p=[0.42, 0.25, 0.18, 0.15])
            out.append(f"{ch}{v}")
    return out


def compute_typology_metrics(tokens, rng, n_shuffles=30):
    """Compute scale-matched script-typology invariants on an exact token sequence."""
    N = len(tokens)
    cnt1 = Counter(tokens)
    V = len(cnt1)
    probs1 = np.array(list(cnt1.values()), dtype=float) / N
    H1 = float(-np.sum(probs1 * np.log2(probs1)))
    H1_norm = H1 / math.log2(V) if V > 1 else 0.0
    IC = float(sum(c * (c - 1) for c in cnt1.values()) / (N * (N - 1))) if N > 1 else 0.0
    hapax_frac = sum(1 for c in cnt1.values() if c == 1) / V if V > 0 else 0.0

    # Heaps' law beta across sub-prefixes (fit log V(n) vs log n on 10 log-spaced prefix sizes)
    ns = np.unique(np.geomspace(max(25, N // 15), N, num=12).astype(int))
    vs = [len(set(tokens[:k])) for k in ns]
    heaps_beta = float(np.polyfit(np.log(ns), np.log(vs), 1)[0]) if len(ns) >= 3 else 0.0

    # Plug-in bigram MI and shuffle-bias-corrected MI (eliminates V^2 / N finite-sample bias!)
    def plug_in_mi_and_trigrams(seq):
        n2 = len(seq) - 1
        c2 = Counter(zip(seq, seq[1:]))
        p2 = np.array(list(c2.values()), dtype=float) / n2
        H_joint = float(-np.sum(p2 * np.log2(p2)))
        c1_l = Counter(seq[:-1])
        c1_r = Counter(seq[1:])
        H_l = -sum((v / n2) * math.log2(v / n2) for v in c1_l.values())
        H_r = -sum((v / n2) * math.log2(v / n2) for v in c1_r.values())
        mi = H_l + H_r - H_joint
        c3 = Counter(zip(seq, seq[1:], seq[2:]))
        rep3 = sum(v * (v - 1) // 2 for v in c3.values())
        return mi, H_joint - H_l, rep3

    mi_obs, h_cond_obs, rep3_obs = plug_in_mi_and_trigrams(tokens)
    shuf_mis = []
    shuf_rep3s = []
    arr = list(tokens)
    for _ in range(n_shuffles):
        rng.shuffle(arr)
        m_s, _, r_s = plug_in_mi_and_trigrams(arr)
        shuf_mis.append(m_s)
        shuf_rep3s.append(r_s)
    mi_corr = mi_obs - float(np.mean(shuf_mis))
    mi_norm = mi_corr / H1 if H1 > 0 else 0.0
    rep3_excess = (rep3_obs - float(np.mean(shuf_rep3s))) / max(1.0, N / 100.0)

    return {
        "N": N,
        "V": V,
        "heaps_beta": heaps_beta,
        "H1": H1,
        "H1_norm": H1_norm,
        "IC": IC,
        "hapax_frac": hapax_frac,
        "MI_raw": mi_obs,
        "MI_corr": mi_corr,
        "MI_corr_norm": mi_norm,
        "H_cond_raw": h_cond_obs,
        "rep3_excess_per100": rep3_excess,
    }


def sample_windows(stream, N, n_windows, rng):
    L = len(stream)
    if L <= N:
        return [stream[:N]]
    max_start = L - N
    starts = rng.integers(0, max_start + 1, size=n_windows)
    return [stream[s : s + N] for s in starts]


def run_typology_suite(byblos, rng):
    ph_words = comp.load_phoenician_words()
    ug_words = comp.load_cuc_by_language("Ugaritic")
    hu_words = comp.load_cuc_by_language("Hurrian")
    eg_words = comp.load_middle_egyptian_words()
    lb_words = comp.load_linear_b_words()
    ph_cv_lines, _ = comp.load_phoenician_cv_syllables()
    le_stream = extract_linear_elamite_canonical()

    # Build continuous streams
    streams = {
        "Phoenician_Abjad (22)": [c for w in ph_words for c in w],
        "Ugaritic_Abjad (30)": [c for w in ug_words[:4000] for c in w],
        "Middle_Egyptian (23)": [c for w in eg_words for c in w],
        "Hurrian_Abjad (30)": [c for w in hu_words for c in w],
        "Abjad+3xRandAllo (~66)": make_allograph_stream(ph_words, 3, "random", rng),
        "Abjad+3xPosAllo (~66)": make_allograph_stream(ph_words, 3, "positional", rng),
        "Phoenician_CV (Haelewyck)": [t for ln in ph_cv_lines for t in ln],
        "Semitic_Synth_CV (~80)": make_synthetic_semitic_cv(ph_words, rng),
        "Linear_B_CV (70)": [s for w in lb_words for s in w],
        "Linear_Elamite_Syl": le_stream,
    }
    # Add random Zipf-70 null control
    probs_zipf = np.array([1.0 / (k + 2.0) ** 1.05 for k in range(70)])
    probs_zipf /= probs_zipf.sum()
    streams["Random_Zipf70_Null"] = [f"Z{i}" for i in rng.choice(70, size=3000, p=probs_zipf)]

    results = {}
    for target_N, byb_targets in [
        (440, [("Byblos_d_OCBI_syl9", byblos["d_ocbi_syl9"][:440]), ("Byblos_d_Dunand_raw", byblos["d_dunand"][:440])]),
        (1080, [("Byblos_Full_Dunand_a_n", byblos["dunand_all_syl9"][:1080])]),
    ]:
        block = {}
        for label, seq in byb_targets:
            block[label] = {"mean": compute_typology_metrics(seq, rng, n_shuffles=80), "std": {}}
        for name, st in streams.items():
            if len(st) < target_N:
                continue
            wins = sample_windows(st, target_N, n_windows=35, rng=rng)
            ms = [compute_typology_metrics(w, rng, n_shuffles=15) for w in wins]
            keys = list(ms[0].keys())
            block[name] = {
                "mean": {k: float(np.mean([m[k] for m in ms])) for k in keys},
                "std": {k: float(np.std([m[k] for m in ms])) for k in keys},
            }
        results[f"N={target_N}"] = block

    # Word length comparison (Byblos epigraphic dividers vs reference scripts)
    word_lens = {
        "Byblos_Dividers (b,i,j,k,m,q)": byblos["divider_word_lens"],
        "Phoenician_Abjad": [len(w) for w in ph_words],
        "Ugaritic_Abjad": [len(w) for w in ug_words[:5000]],
        "Middle_Egyptian": [len(w) for w in eg_words],
        "Hurrian_Abjad": [len(w) for w in hu_words],
        "Linear_B_CV": [len(w) for w in lb_words],
    }
    wl_summary = {}
    for k, ls in word_lens.items():
        arr = np.array(ls, dtype=float)
        wl_summary[k] = {
            "n_words": len(ls),
            "mean": round(float(arr.mean()), 3),
            "std": round(float(arr.std()), 3),
            "median": round(float(np.median(arr)), 2),
            "hist_1_to_8": [int(np.sum(arr == i)) for i in range(1, 9)],
        }
    return results, wl_summary


def run_decipherment_recoverability_benchmark(rng):
    """Stage B: Calibrate decipherment accuracy & cross-artifact language discrimination at exact Byblos sizes (N_tr=450, N_te=215)."""
    ph_words = comp.load_phoenician_words()
    ug_words = comp.load_cuc_by_language("Ugaritic")
    eg_words = comp.load_middle_egyptian_words()
    lb_words = comp.load_linear_b_words()
    ph_cv_lines, _ = comp.load_phoenician_cv_syllables()

    # Build a clean 22-consonant Phoenician bigram/trigram LM on first 75% of Phoenician corpus; hold out last 25%
    ph_flat = [c for w in ph_words for c in w]
    split = int(0.75 * len(ph_flat))
    ph_lm_train = ph_flat[:split]
    ph_held = ph_flat[split:]  # ~878 tokens

    alph = sorted(set(ph_lm_train))
    A = len(alph)
    a2i = {c: i for i, c in enumerate(alph)}

    def fit_ngram(seq, vocab_size, alpha=0.5):
        arr = np.array(seq, dtype=int)
        c1 = np.bincount(arr, minlength=vocab_size) + alpha
        lp1 = np.log2(c1 / c1.sum())
        c2 = np.full((vocab_size, vocab_size), alpha)
        np.add.at(c2, (arr[:-1], arr[1:]), 1.0)
        lp2 = np.log2(c2 / c2.sum(axis=1, keepdims=True))
        return lp1, lp2

    lp1_ph, lp2_ph = fit_ngram([a2i[c] for c in ph_lm_train], A)

    def score_seq(mapped, lp1, lp2):
        return 0.2 * float(lp1[mapped].mean()) + 0.8 * float(lp2[mapped[:-1], mapped[1:]].mean())

    def sa_solve_1to1(c_tr, c_te, V_c, lp1, lp2, restarts=8, steps=3500):
        """Simulated annealing solving a 1-to-1 / many-to-1 cipher mapping from V_c cipher signs to A target symbols."""
        best_tr = -1e9
        best_map = None
        for r in range(restarts):
            if V_c <= len(lp1):
                m = rng.choice(len(lp1), size=V_c, replace=False)
            else:
                # Many-to-one mapping: initialize balanced across target alphabet
                m = rng.integers(0, len(lp1), size=V_c)
            cur = score_seq(m[c_tr], lp1, lp2)
            b_local = (cur, m.copy())
            for step in range(steps):
                temp = 0.25 * (1.0 - step / steps) + 0.005
                m_new = m.copy()
                if V_c <= len(lp1) and rng.random() < 0.7:
                    i, j = rng.choice(V_c, 2, replace=False)
                    m_new[i], m_new[j] = m_new[j], m_new[i]
                else:
                    i = int(rng.integers(V_c))
                    m_new[i] = int(rng.integers(len(lp1)))
                nv = score_seq(m_new[c_tr], lp1, lp2)
                if nv >= cur or rng.random() < math.exp((nv - cur) / temp):
                    m = m_new
                    cur = nv
                    if cur > b_local[0]:
                        b_local = (cur, m.copy())
            if b_local[0] > best_tr:
                best_tr, best_map = b_local
        te_score = score_seq(best_map[c_te], lp1, lp2)
        # Random-key baseline on c_te (200 draws)
        nulls = [score_seq(rng.integers(0, len(lp1), size=V_c)[c_te], lp1, lp2) for _ in range(200)]
        z_te = (te_score - float(np.mean(nulls))) / max(1e-6, float(np.std(nulls)))
        return best_map, best_tr, te_score, float(np.mean(nulls)), float(z_te)

    # Test cases (all matched to Byblos d=450 train, c=215 test!)
    bench = {}

    # Case 1: True Phoenician Abjad (V=22) enciphered with secret permutation
    true_seq = [a2i[c] for c in ph_held[:665]]
    perm = rng.permutation(A)
    inv_perm = np.argsort(perm)
    ciph = perm[np.array(true_seq)]
    m_hat, tr_s, te_s, null_s, z_te = sa_solve_1to1(ciph[:450], ciph[450:665], A, lp1_ph, lp2_ph)
    tok_acc = float(np.mean(m_hat[ciph[:450]] == np.array(true_seq[:450])))
    type_acc = float(np.mean(m_hat == inv_perm))
    bench["1_True_Phoenician_Abjad_V22"] = {
        "V_cipher": A, "train_score": round(tr_s, 4), "test_score": round(te_s, 4),
        "null_test_mean": round(null_s, 4), "test_z": round(z_te, 2),
        "token_accuracy": round(tok_acc, 4), "type_accuracy": round(type_acc, 4),
    }

    # Case 2: Phoenician Abjad + 3x Random Allographs (V=66) decoded to 22 consonants (many-to-1)
    ph_held_words = ph_words[int(0.75 * len(ph_words)) :]
    allo_stream = make_allograph_stream(ph_held_words, 3, "random", rng)[:665]
    allo_vocab = sorted(set(allo_stream))
    av2i = {s: i for i, s in enumerate(allo_vocab)}
    c_allo = np.array([av2i[s] for s in allo_stream])
    true_cons = np.array([a2i[s.split("_")[0]] for s in allo_stream])
    m_hat2, tr2, te2, nu2, z2 = sa_solve_1to1(c_allo[:450], c_allo[450:665], len(allo_vocab), lp1_ph, lp2_ph, restarts=6, steps=5000)
    tok_acc2 = float(np.mean(m_hat2[c_allo[:450]] == true_cons[:450]))
    bench["2_Phoenician_Abjad_3xAllo_V66_to_22"] = {
        "V_cipher": len(allo_vocab), "train_score": round(tr2, 4), "test_score": round(te2, 4),
        "null_test_mean": round(nu2, 4), "test_z": round(z2, 2),
        "token_consonant_accuracy": round(tok_acc2, 4),
    }

    # Case 3: Phoenician CV Syllabary (V~75) decoded to 22 consonants (many-to-1, exactly mimicking Rounds 3-6!)
    cv_flat = [t for ln in ph_cv_lines for t in ln]
    cv_seg = cv_flat[:665]
    cv_vocab = sorted(set(cv_seg))
    cv2i = {s: i for i, s in enumerate(cv_vocab)}
    c_cv = np.array([cv2i[s] for s in cv_seg])
    # Extract true leading consonant of each Haelewyck CV syllable for ground-truth accuracy check
    def cv_to_ph_cons(tok):
        for pref, ch in [("sh", "š"), ("h.", "ḥ"), ("s.", "ṣ"), ("t.", "ṭ"), ("oa", "ʿ"), ("oi", "ʿ"), ("oo", "ʿ"), ("ae", "'"), ("ai", "'"), ("au", "'")]:
            if tok.startswith(pref):
                return ch
        if tok[0] in "aeiou":
            return "'"
        return tok[0] if tok[0] in a2i else "'"
    true_cv_cons = np.array([a2i[cv_to_ph_cons(s)] for s in cv_seg])
    m_hat3, tr3, te3, nu3, z3 = sa_solve_1to1(c_cv[:450], c_cv[450:665], len(cv_vocab), lp1_ph, lp2_ph, restarts=6, steps=5000)
    tok_acc3 = float(np.mean(m_hat3[c_cv[:450]] == true_cv_cons[:450]))
    bench["3_Phoenician_CV_V85_to_22_Consonants"] = {
        "V_cipher": len(cv_vocab), "train_score": round(tr3, 4), "test_score": round(te3, 4),
        "null_test_mean": round(nu3, 4), "test_z": round(z3, 2),
        "token_consonant_accuracy": round(tok_acc3, 4),
    }

    # Case 4: NEGATIVE CONTROL — Linear B Greek CV (unrelated IE language!) scored against Phoenician 22-cons LM!
    lb_flat = [s for w in lb_words for s in w][:665]
    lb_vocab = sorted(set(lb_flat))
    lb2i = {s: i for i, s in enumerate(lb_vocab)}
    c_lb = np.array([lb2i[s] for s in lb_flat])
    _, tr4, te4, nu4, z4 = sa_solve_1to1(c_lb[:450], c_lb[450:665], len(lb_vocab), lp1_ph, lp2_ph, restarts=6, steps=5000)
    bench["4_NEG_CTRL_LinearB_Greek_vs_Phoenician"] = {
        "V_cipher": len(lb_vocab), "train_score": round(tr4, 4), "test_score": round(te4, 4),
        "null_test_mean": round(nu4, 4), "test_z": round(z4, 2),
    }

    # Case 5: NEGATIVE CONTROL — Middle Egyptian (Afroasiatic, non-Semitic!) scored against Phoenician 22-cons LM!
    eg_flat = [c for w in eg_words for c in w][:665]
    eg_vocab = sorted(set(eg_flat))
    eg2i = {s: i for i, s in enumerate(eg_vocab)}
    c_eg = np.array([eg2i[s] for s in eg_flat])
    _, tr5, te5, nu5, z5 = sa_solve_1to1(c_eg[:450], c_eg[450:665], len(eg_vocab), lp1_ph, lp2_ph, restarts=6, steps=5000)
    bench["5_NEG_CTRL_MiddleEgyptian_vs_Phoenician"] = {
        "V_cipher": len(eg_vocab), "train_score": round(tr5, 4), "test_score": round(te5, 4),
        "null_test_mean": round(nu5, 4), "test_z": round(z5, 2),
    }

    # Case 6: NEGATIVE CONTROL — Random Zipf-65 sequence scored against Phoenician 22-cons LM!
    pz = np.array([1.0 / (k + 2.0) ** 1.05 for k in range(65)])
    pz /= pz.sum()
    c_rnd = rng.choice(65, size=665, p=pz)
    _, tr6, te6, nu6, z6 = sa_solve_1to1(c_rnd[:450], c_rnd[450:665], 65, lp1_ph, lp2_ph, restarts=6, steps=5000)
    bench["6_NEG_CTRL_RandomZipf65_vs_Phoenician"] = {
        "V_cipher": 65, "train_score": round(tr6, 4), "test_score": round(te6, 4),
        "null_test_mean": round(nu6, 4), "test_z": round(z6, 2),
    }

    return bench


def plot_typology(results, wl_summary, out_path):
    block = results["N=440"]
    fig, axes = plt.subplots(1, 3, figsize=(16, 5.2), dpi=140)

    # Panel 1: V(440) vs Heaps' beta
    ax = axes[0]
    for name, d in block.items():
        m = d["mean"]
        is_byb = name.startswith("Byblos")
        color = "#d62728" if is_byb else ("#1f77b4" if "Abjad" in name or "Egyptian" in name else ("#2ca02c" if "CV" in name or "Elamite" in name else "#7f7f7f"))
        marker = "*" if is_byb else ("o" if "Abjad" in name or "Egyptian" in name else ("s" if "CV" in name or "Elamite" in name else "x"))
        size = 180 if is_byb else 70
        ax.scatter(m["V"], m["heaps_beta"], c=color, marker=marker, s=size, zorder=5 if is_byb else 3)
        short = name.replace("Byblos_", "BYB:").replace("_", " ")
        ax.annotate(short, (m["V"], m["heaps_beta"]), fontsize=7.5, xytext=(4, 3), textcoords="offset points")
    ax.set_xlabel("Vocabulary Size V(N=440)")
    ax.set_ylabel("Heaps' Law Growth Exponent β")
    ax.set_title("A. Inventory Size vs Growth Rate (N=440)")
    ax.grid(alpha=0.3)

    # Panel 2: Unigram Entropy H1 vs Bias-Corrected Mutual Information MI_corr
    ax = axes[1]
    for name, d in block.items():
        m = d["mean"]
        is_byb = name.startswith("Byblos")
        color = "#d62728" if is_byb else ("#1f77b4" if "Abjad" in name or "Egyptian" in name else ("#2ca02c" if "CV" in name or "Elamite" in name else "#7f7f7f"))
        marker = "*" if is_byb else ("o" if "Abjad" in name or "Egyptian" in name else ("s" if "CV" in name or "Elamite" in name else "x"))
        size = 180 if is_byb else 70
        ax.scatter(m["H1"], m["MI_corr"], c=color, marker=marker, s=size, zorder=5 if is_byb else 3)
        short = name.replace("Byblos_", "BYB:").replace("_", " ")
        ax.annotate(short, (m["H1"], m["MI_corr"]), fontsize=7.5, xytext=(4, 3), textcoords="offset points")
    ax.set_xlabel("Unigram Entropy H1 (bits/sign)")
    ax.set_ylabel("Shuffle-Corrected Bigram MI (bits)")
    ax.set_title("B. Entropy vs True Sequential Dependency")
    ax.grid(alpha=0.3)

    # Panel 3: Word length distributions (Byblos dividers vs reference scripts)
    ax = axes[2]
    xs = np.arange(1, 9)
    for name, col, ls in [
        ("Byblos_Dividers (b,i,j,k,m,q)", "#d62728", "-"),
        ("Phoenician_Abjad", "#1f77b4", "--"),
        ("Ugaritic_Abjad", "#17becf", ":"),
        ("Linear_B_CV", "#2ca02c", "-."),
        ("Middle_Egyptian", "#9467bd", "--"),
    ]:
        h = np.array(wl_summary[name]["hist_1_to_8"], dtype=float)
        h /= max(1.0, h.sum())
        lw = 2.6 if name.startswith("Byblos") else 1.5
        ax.plot(xs, h, label=f"{name.split(' ')[0]} (μ={wl_summary[name]['mean']:.2f})", color=col, linestyle=ls, linewidth=lw, marker="o" if name.startswith("Byblos") else None)
    ax.set_xlabel("Word Length (signs between dividers)")
    ax.set_ylabel("Proportion")
    ax.set_title("C. Word Length Distribution")
    ax.legend(fontsize=7.5)
    ax.grid(alpha=0.3)

    plt.tight_layout()
    plt.savefig(out_path)
    plt.close()


def main():
    rng = np.random.default_rng(SEED)
    byblos = get_byblos_streams()
    print(f"Byblos streams: d_ocbi={len(byblos['d_ocbi_syl9'])}, d_dunand={len(byblos['d_dunand'])}, full_dunand={len(byblos['dunand_all_syl9'])}, divider_words={len(byblos['divider_word_lens'])}")

    typo_res, wl_summary = run_typology_suite(byblos, rng)
    bench_res = run_decipherment_recoverability_benchmark(rng)

    plot_path = EXP_DIR / "typology_fingerprint.png"
    plot_typology(typo_res, wl_summary, plot_path)

    # Compute standardized Euclidean distance of Byblos_d_OCBI_syl9 to each reference script at N=440
    feats = ["V", "heaps_beta", "H1", "H1_norm", "IC", "hapax_frac", "MI_corr"]
    b440 = typo_res["N=440"]
    ref_names = [k for k in b440 if not k.startswith("Byblos")]
    mat = np.array([[b440[k]["mean"][f] for f in feats] for k in ref_names])
    mu = mat.mean(axis=0)
    sd = np.maximum(mat.std(axis=0), 1e-6)
    byb_vec = (np.array([b440["Byblos_d_OCBI_syl9"]["mean"][f] for f in feats]) - mu) / sd
    dists = {}
    for i, k in enumerate(ref_names):
        v = (mat[i] - mu) / sd
        dists[k] = round(float(np.linalg.norm(byb_vec - v)), 3)
    dists_sorted = dict(sorted(dists.items(), key=lambda kv: kv[1]))

    config = {"experiment_id": "exp01_typology_benchmark", "seed": SEED, "features": feats}
    metrics = {
        "typology": typo_res,
        "nearest_script_types_N440_zdist": dists_sorted,
        "word_length_summary": wl_summary,
        "decipherment_recoverability_benchmark": bench_res,
        "plot": str(plot_path),
    }
    (EXP_DIR / "config.json").write_text(json.dumps(config, indent=2, ensure_ascii=False), encoding="utf-8")
    (EXP_DIR / "metrics.json").write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")

    print("\n=== N=440 SCRIPT TYPOLOGY TABLE ===")
    print(f"{'System':28s} | {'V':>5s} | {'beta':>5s} | {'H1':>5s} | {'IC':>6s} | {'Hapax':>5s} | {'MI_cor':>6s} | {'Rep3+':>6s}")
    print("-" * 86)
    for name, d in b440.items():
        m = d["mean"]
        print(f"{name:28s} | {m['V']:5.1f} | {m['heaps_beta']:5.3f} | {m['H1']:5.3f} | {m['IC']:6.4f} | {m['hapax_frac']:5.3f} | {m['MI_corr']:6.3f} | {m['rep3_excess_per100']:6.2f}")

    print("\n=== N=1080 FULL CORPUS TYPOLOGY TABLE ===")
    b1080 = typo_res["N=1080"]
    for name, d in b1080.items():
        m = d["mean"]
        print(f"{name:28s} | {m['V']:5.1f} | {m['heaps_beta']:5.3f} | {m['H1']:5.3f} | {m['IC']:6.4f} | {m['hapax_frac']:5.3f} | {m['MI_corr']:6.3f} | {m['rep3_excess_per100']:6.2f}")

    print("\n=== NEAREST SCRIPT TYPES TO BYBLOS d (N=440, standardized z-distance) ===")
    for k, v in dists_sorted.items():
        print(f"  {k:28s}: {v:.3f}")

    print("\n=== WORD LENGTH SUMMARY (EPIGRAPHIC DIVIDERS) ===")
    for k, v in wl_summary.items():
        print(f"  {k:30s}: n={v['n_words']:5d}, mean={v['mean']:.2f}, std={v['std']:.2f}, med={v['median']}, hist1-8={v['hist_1_to_8']}")

    print("\n=== STAGE B: CALIBRATED DECIPHERMENT RECOVERABILITY BENCHMARK (N_tr=450, N_te=215) ===")
    for k, v in bench_res.items():
        print(f"  {k:40s}: {v}")


if __name__ == "__main__":
    main()
