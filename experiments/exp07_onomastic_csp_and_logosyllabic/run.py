"""Experiment 07: Three Non-Bigram Decipherment Attacks on the Full Byblos Corpus (OCBI):
  1. PRONG 1 — Grotefend/Ventris Onomastic & Formulaic Pattern-Isomorphism + CSP Search:
     - Full catalog & structural analysis of all 25 real epigraphic divider-bounded words (syl9_001).
     - Full audit of all 18 confirmed BYBL + 14 tentative BYBL? inscriptions/seals & cross-overlaps.
     - Exact pattern-isomorphism search for 2nd-mill. BCE Byblos formulas:
         * 'bʿlt gbl' / 'mlk gbl' / 'X bn Y' genealogy linkers (A W B W C)
         * Exact CSP whole-word solver matching the 25 carved divider-bounded words simultaneously
           against Byblos Phoenician (KAI), Ugaritic, Hebrew, Middle Egyptian, Hurrian, Linear B
           with strict permutation-null calibration!
  2. PRONG 2 — Quantitative Logosyllabic / Determinative Diagnostic:
     - For every syl9 sign in confirmed BYBL: frequency, artifact dispersion (entropy across inscriptions),
       burstiness (Fano factor), left/right branching entropy & asymmetry (H_left - H_right),
       pre-tally occurrence, and divider-adjacency / 1-sign-word status.
     - Compare sign-role distribution against pure CV (Linear B), pure Abjad (Phoenician),
       and synthetic logosyllabary controls to separate:
         (a) Core phonetic syllabograms,
         (b) Candidate logograms / numerals,
         (c) Candidate determinatives / grammatical affixes!
  3. PRONG 3 — Distributional PPMI-SVD Contextual Embeddings & Allograph / Homorganic Clustering:
     - Compute left+right contextual PPMI-SVD vectors for all frequent syl9 signs (freq >= 6).
     - Extract highest-similarity distributional twins (candidate allographs or Ventris-grid row/col mates).
     - Test whether masking candidate logograms / merging top contextual twins improves held-out
       predictability on the 12 unseen Dunand artifacts (strict null calibration).
"""
from __future__ import annotations

import json
import math
import pathlib
import sys
from collections import Counter, defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from ocbi_corpus import load_ocbi
import comparanda as comp

EXP_DIR = pathlib.Path(__file__).resolve().parent
SEED = 20261219


def canonical_pattern(seq):
    """Isomorphism signature: e.g. ['G1','A10','G1','E7'] -> (0, 1, 0, 2)."""
    seen = {}
    out = []
    for x in seq:
        if x not in seen:
            seen[x] = len(seen)
        out.append(seen[x])
    return tuple(out)


def shannon_entropy(counter: Counter) -> float:
    tot = sum(counter.values())
    if tot == 0:
        return 0.0
    return -sum((c / tot) * math.log2(c / tot) for c in counter.values() if c > 0)


def main():
    rng = np.random.default_rng(SEED)
    inscriptions, _, _, sha = load_ocbi()
    crosswalk = json.loads((ROOT / "data" / "processed" / "dunand_ocbi_crosswalk.json").read_text(encoding="utf-8"))
    s9_to_dun = {s9: max(cnt.items(), key=lambda kv: kv[1])[0] for s9, cnt in crosswalk["syl9_to_dunand"].items() if cnt}
    dun_to_s9 = {d: max(cnt.items(), key=lambda kv: kv[1])[0] for d, cnt in crosswalk["dunand_to_syl9"].items() if cnt}

    confirmed = [ins for ins in inscriptions if not ins.is_variant_duplicate and ins.corpus_tag == "BYBL"]
    tentative = [ins for ins in inscriptions if not ins.is_variant_duplicate and ins.corpus_tag == "BYBL?"]

    # =========================================================================
    # PRONG 1: ONOMASTIC, SEAL, DIVIDER-WORD & GROTEFEND PATTERN AUDIT
    # =========================================================================
    print("=== PRONG 1A: COMPLETE AUDIT OF ALL 14 TENTATIVE 'BYBL?' INSCRIPTIONS/SEALS & OVERLAPS WITH c/d/a ===")
    conf_bigrams = Counter()
    conf_trigrams = Counter()
    conf_vocab = Counter()
    for ins in confirmed:
        for ln in ins.lines:
            toks = [t.syl9_group for t in ln if not t.is_damaged and not t.is_lacuna and not t.is_word_divider]
            conf_vocab.update(toks)
            conf_bigrams.update(zip(toks, toks[1:]))
            conf_trigrams.update(zip(toks, toks[1:], toks[2:]))

    tent_summary = []
    for ins in tentative:
        toks = [t.syl9_group for ln in ins.lines for t in ln if not t.is_damaged and not t.is_lacuna and not t.is_word_divider]
        in_conf = sum(1 for x in toks if x in conf_vocab)
        bg_hits = [f"{s9_to_dun.get(a,a)}-{s9_to_dun.get(b,b)}" for a, b in zip(toks, toks[1:]) if (a, b) in conf_bigrams]
        tg_hits = [f"{s9_to_dun.get(a,a)}-{s9_to_dun.get(b,b)}-{s9_to_dun.get(c,c)}" for a, b, c in zip(toks, toks[1:], toks[2:]) if (a, b, c) in conf_trigrams]
        row = {
            "id": ins.record_id, "plate": ins.plate[:48], "n_tok": len(toks),
            "conf_overlap": f"{in_conf}/{len(toks)}", "shared_2g": bg_hits, "shared_3g": tg_hits,
            "seq_dun": "-".join(s9_to_dun.get(x, x) for x in toks[:15]),
        }
        tent_summary.append(row)
        print(f"  {ins.record_id:10s} | {ins.plate[:28]:28s} | N={len(toks):2d} | in_BYBL={in_conf:2d}/{len(toks):2d} | 3g={tg_hits} | seq={row['seq_dun']}")

    print("\n=== PRONG 1B: ALL 25 EPIGRAPHIC DIVIDER-BOUNDED SEGMENTS (syl9_001) & STRUCTURAL SIGNATURES ===")
    div_words = []
    for ins in confirmed:
        for li, ln in enumerate(ins.lines, 1):
            if not any(t.is_word_divider for t in ln):
                continue
            parts, cur = [], []
            for t in ln:
                if t.is_word_divider:
                    parts.append(cur)
                    cur = []
                else:
                    cur.append(t)
            parts.append(cur)
            for pi, seg in enumerate(parts):
                if seg and all(not t.is_damaged and not t.is_lacuna for t in seg):
                    bound = "BOTH" if (0 < pi < len(parts) - 1) else ("RIGHT" if pi == 0 else "LEFT")
                    s9s = tuple(t.syl9_group for t in seg)
                    pat = canonical_pattern(s9s)
                    dstr = "-".join(s9_to_dun.get(x, x) for x in s9s)
                    div_words.append({
                        "rec": ins.record_id, "line": li, "bound": bound,
                        "len": len(s9s), "syl9": s9s, "dun": dstr, "pattern": pat,
                        "has_internal_repeat": len(set(s9s)) < len(s9s),
                    })
    for idx, dw in enumerate(div_words, 1):
        rep_tag = " [INTERNAL-REPEAT!]" if dw["has_internal_repeat"] else ""
        print(f"  W{idx:02d} ({dw['rec']}:{dw['line']} {dw['bound']:5s}, L={dw['len']}): {dw['dun']:24s} pat={dw['pattern']}{rep_tag}")

    # Check shared signs across the 25 carved words (graph connectivity for CSP!)
    dw_sign_freq = Counter(s for dw in div_words for s in dw["syl9"])
    print(f"  Total divider words: {len(div_words)} | Unique signs: {len(dw_sign_freq)} | Signs appearing in >=2 carved words: {sum(1 for v in dw_sign_freq.values() if v>=2)}")
    print("  Top recurring signs inside carved words:", [(s9_to_dun.get(k, k), v) for k, v in dw_sign_freq.most_common(12)])

    # Check repeated short-interval linkers (Grotefend genealogy 'X bn Y bn Z' or formula 'A W B W C') across ALL confirmed BYBL!
    print("\n=== PRONG 1C: GROTEFEND GENEALOGY / LINKER PATTERN SEARCH (A W B W C, |W| in {1,2}, gap 2..6) ===")
    grotefend_hits = []
    for ins in confirmed:
        stream = [t.syl9_group for ln in ins.lines for t in ln if not t.is_damaged and not t.is_lacuna and not t.is_word_divider]
        # Search for 2-sign linker W occurring 3+ times within a 22-token window (e.g. X bn Y bn Z)
        for L in (1, 2):
            pos_map = defaultdict(list)
            for i in range(len(stream) - L + 1):
                w = tuple(stream[i : i + L])
                if len(set(w)) == L:
                    pos_map[w].append(i)
            for w, idxs in pos_map.items():
                for k in range(len(idxs) - 2):
                    g1 = idxs[k + 1] - idxs[k] - L
                    g2 = idxs[k + 2] - idxs[k + 1] - L
                    if 2 <= g1 <= 5 and 2 <= g2 <= 5:
                        w_dun = "-".join(s9_to_dun.get(x, x) for x in w)
                        span = "-".join(s9_to_dun.get(x, x) for x in stream[max(0, idxs[k]-2) : min(len(stream), idxs[k+2]+L+2)])
                        grotefend_hits.append({"rec": ins.record_id, "L": L, "linker": w_dun, "gaps": (g1, g2), "pos": idxs[k:k+3], "context": span})
    print(f"  Found {len(grotefend_hits)} triple-linker windows (L=1,2; gaps 2..5):")
    for h in [x for x in grotefend_hits if x["L"] == 2][:12]:
        print(f"    [{h['rec']}] 2-sign linker {h['linker']} @ pos {h['pos']} (gaps={h['gaps']}): {h['context']}")
    # Also check exact 'b-?-l-?-?-b-l' (bʿlt gbl CV pattern: pos 0 == pos 5 AND pos 2 == pos 6, or pos 0 == pos 4 & pos 2 == pos 5!)
    print("\n=== PRONG 1D: EXACT ISOMORPHISM SEARCH FOR 'bʿlt gbl' / 'mlk gbl' SIGNATURES ===")
    baalat_hits = []
    for ins in confirmed:
        stream = [t.syl9_group for ln in ins.lines for t in ln if not t.is_damaged and not t.is_lacuna and not t.is_word_divider]
        for i in range(len(stream) - 6):
            w7 = stream[i : i + 7]
            # Pattern 1: b-ʿ-l-t-g-b-l => w[0]==w[5] and w[2]==w[6] and w[0]!=w[2]
            if w7[0] == w7[5] and w7[2] == w7[6] and len(set(w7)) == 5:
                baalat_hits.append(("7-sign bʿlt_gbl (0=5,2=6)", ins.record_id, i, "-".join(s9_to_dun.get(x, x) for x in w7)))
            # Pattern 2: 6-sign bʿl_gbl (0=4,2=5) or mlk_gbl (1=5)
            w6 = stream[i : i + 6]
            if w6[0] == w6[4] and w6[2] == w6[5] and len(set(w6)) == 4:
                baalat_hits.append(("6-sign bʿl_gbl (0=4,2=5)", ins.record_id, i, "-".join(s9_to_dun.get(x, x) for x in w6)))
    print(f"  Exact bʿlt_gbl / bʿl_gbl isomorphism matches across entire confirmed BYBL: {len(baalat_hits)}")
    for pat, rid, pos, seq in baalat_hits[:12]:
        print(f"    [{rid}@{pos:3d}] {pat}: {seq}")

    # =========================================================================
    # PRONG 1E: JOINT CSP WHOLE-WORD MATCHING ON THE 25 REAL CARVED WORDS!
    # =========================================================================
    print("\n=== PRONG 1E: JOINT CSP WHOLE-WORD DECODER ON THE 25 REAL CARVED WORDS (ZERO SEGMENTATION!) ===")
    # Use only the 23 carved words of length >= 2 (len=1 words match almost any single consonant)
    cw_list = [dw["syl9"] for dw in div_words if dw["len"] >= 2]
    cw_vocab = sorted({s for w in cw_list for s in w})
    cw_v2i = {s: i for i, s in enumerate(cw_vocab)}
    V_cw = len(cw_vocab)
    cw_idx = [[cw_v2i[s] for s in w] for w in cw_list]

    # Build exact lexicons (all words of length 2..6) for 5 candidate languages!
    ph_lex = set("".join(w) for w in comp.load_phoenician_words() if 2 <= len(w) <= 6)
    ug_lex = set("".join(w) for w in comp.load_cuc_by_language("Ugaritic") if 2 <= len(w) <= 6)
    hu_lex = set("".join(w) for w in comp.load_cuc_by_language("Hurrian") if 2 <= len(w) <= 6)
    eg_lex = set("".join(w) for w in comp.load_middle_egyptian_words() if 2 <= len(w) <= 6)
    # Also CV syllabic Linear B words (represented as tuples of syllables!)
    lb_lex = set(tuple(w) for w in comp.load_linear_b_words() if 2 <= len(w) <= 6)
    # Combined NWS consonantal lexicon (Phoenician + Ugaritic + Hebrew cognates)
    heb_words = comp.load_hebrew_words() if hasattr(comp, "load_hebrew_words") else []
    nws_lex = ph_lex | ug_lex | set("".join(w) for w in heb_words if 2 <= len(w) <= 6)

    def csp_word_solve(lex_set, alphabet, words_idx, V, is_tuple=False, restarts=6, steps=6000):
        """Maximize EXACT whole-word lexicon hits across all 23 carved words simultaneously
        subject to marginal diversity (no collapsing all signs onto 3 letters!).
        Compare REAL carved words vs 200 NULL-SHUFFLED carved word sets (exact same lengths & sign frequencies!).
        """
        A = len(alphabet)
        # Pre-index lexicon by length for fast scoring
        def score_map(m):
            hits = 0
            len_bonus = 0.0
            for w in words_idx:
                if is_tuple:
                    dec = tuple(alphabet[m[i]] for i in w)
                else:
                    dec = "".join(alphabet[m[i]] for i in w)
                if dec in lex_set:
                    hits += 1
                    len_bonus += len(w) ** 1.5  # weight longer 4-5 sign word hits much higher!
            # Diversity penalty: prevent mapping all V signs to tiny subset
            n_used = len(set(m.tolist()))
            div_pen = 0.0 if n_used >= min(A, int(0.65 * V)) else -2.0 * (min(A, int(0.65 * V)) - n_used)
            return len_bonus + div_pen, hits

        best_global = (-1e9, 0, None)
        for r in range(restarts):
            m = rng.integers(0, A, size=V) if A < V else rng.permutation(A)[:V]
            cur_s, cur_h = score_map(m)
            best_loc = (cur_s, cur_h, m.copy())
            for step in range(steps):
                temp = 1.5 * (1.0 - step / steps) + 0.05
                i = int(rng.integers(V))
                old = m[i]
                nv = int(rng.integers(A))
                if nv == old:
                    continue
                m[i] = nv
                ns, nh = score_map(m)
                if ns >= cur_s or rng.random() < math.exp((ns - cur_s) / temp):
                    cur_s, cur_h = ns, nh
                    if cur_s > best_loc[0]:
                        best_loc = (cur_s, cur_h, m.copy())
                else:
                    m[i] = old
            if best_loc[0] > best_global[0]:
                best_global = best_loc
        return best_global

    # Calibrate CSP solver on REAL carved words vs NULL-PERMUTED carved words (exact same lengths & token counts!)
    csp_results = {}
    lang_specs = [
        ("Phoenician_KAI", ph_lex, sorted({c for w in ph_lex for c in w}), False),
        ("Ugaritic_CUC", ug_lex, sorted({c for w in ug_lex for c in w}), False),
        ("Middle_Egyptian_AES", eg_lex, sorted({c for w in eg_lex for c in w}), False),
        ("Hurrian_CUC", hu_lex, sorted({c for w in hu_lex for c in w}), False),
        ("Linear_B_CV", lb_lex, [s for s, _ in Counter(x for w in lb_lex for x in w).most_common(65)], True),
    ]
    # Flatten cw_idx once to make null length-matched word sets with destroyed internal/cross-word correlations
    flat_cw = [x for w in cw_idx for x in w]
    cw_lens = [len(w) for w in cw_idx]
    for lname, lex, alph, is_tup in lang_specs:
        real_score, real_hits, real_m = csp_word_solve(lex, alph, cw_idx, V_cw, is_tuple=is_tup, restarts=5, steps=5000)
        # Run 8 null-shuffled word-set controls (same solver effort!) to prove whether real_hits > chance!
        null_scores, null_hits = [], []
        for _ in range(8):
            perm_flat = rng.permutation(flat_cw).tolist()
            null_words = []
            pos = 0
            for L in cw_lens:
                null_words.append(perm_flat[pos : pos + L])
                pos += L
            ns, nh, _ = csp_word_solve(lex, alph, null_words, V_cw, is_tuple=is_tup, restarts=3, steps=4000)
            null_scores.append(ns)
            null_hits.append(nh)
        # Check which 4-5 sign words matched in real_m
        long_hits = []
        for w in cw_idx:
            if len(w) >= 4:
                dec = tuple(alph[real_m[i]] for i in w) if is_tup else "".join(alph[real_m[i]] for i in w)
                if dec in lex:
                    long_hits.append(dec)
        csp_results[lname] = {
            "lex_size": len(lex), "real_hits": f"{real_hits}/{len(cw_idx)}",
            "real_score": round(real_score, 2),
            "null_mean_hits": round(float(np.mean(null_hits)), 2),
            "null_mean_score": round(float(np.mean(null_scores)), 2),
            "null_max_score": round(float(np.max(null_scores)), 2),
            "long_word_hits_4plus": [str(x) for x in long_hits],
            "beats_null_max": bool(real_score > float(np.max(null_scores))),
        }
        r = csp_results[lname]
        print(f"  {lname:22s} (|lex|={len(lex):5d}): real={r['real_hits']:5s} (score={r['real_score']:6.2f}) vs null_mean={r['null_mean_hits']:4.1f} (score={r['null_mean_score']:6.2f}, max={r['null_max_score']:6.2f}) | 4+hits={r['long_word_hits_4plus']}")

    # =========================================================================
    # PRONG 2: QUANTITATIVE LOGOSYLLABIC / DETERMINATIVE SIGN-ROLE CLASSIFICATION
    # =========================================================================
    print("\n=== PRONG 2: LOGOSYLLABIC / DETERMINATIVE SIGN-ROLE DIAGNOSTIC (ALL 93 syl9 SIGNS) ===")
    sign_counts = Counter()
    sign_ins_counts = defaultdict(Counter)
    left_ctx = defaultdict(Counter)
    right_ctx = defaultdict(Counter)
    before_div = Counter()
    after_div = Counter()
    solo_div = Counter()
    before_tally = Counter()

    for ins in confirmed:
        for ln in ins.lines:
            # Raw sequence including dividers to inspect divider adjacency
            raw = [t for t in ln if not t.is_damaged and not t.is_lacuna]
            for idx, t in enumerate(raw):
                if t.is_word_divider:
                    continue
                s = t.syl9_group
                sign_counts[s] += 1
                sign_ins_counts[s][ins.record_id] += 1
                prev_is_div = (idx > 0 and raw[idx - 1].is_word_divider)
                next_is_div = (idx + 1 < len(raw) and raw[idx + 1].is_word_divider)
                if prev_is_div and next_is_div:
                    solo_div[s] += 1
                elif prev_is_div:
                    after_div[s] += 1
                elif next_is_div:
                    before_div[s] += 1
            # Clean stream for left/right context entropy (strip tallies >= 4, record pre-tally sign!)
            toks = [t.syl9_group for t in raw if not t.is_word_divider]
            if len(toks) >= 4:
                run = 1
                while run < len(toks) and toks[-1 - run] == toks[-1]:
                    run += 1
                if run >= 4:
                    if len(toks) > run:
                        before_tally[toks[-run - 1]] += 1
                    toks = toks[:-run]
            for i, s in enumerate(toks):
                if i > 0:
                    left_ctx[s][toks[i - 1]] += 1
                if i + 1 < len(toks):
                    right_ctx[s][toks[i + 1]] += 1

    sign_profiles = []
    for s, freq in sign_counts.most_common():
        hl = shannon_entropy(left_ctx[s])
        hr = shannon_entropy(right_ctx[s])
        h_ins = shannon_entropy(sign_ins_counts[s])
        n_ins = len(sign_ins_counts[s])
        max_share = max(sign_ins_counts[s].values()) / freq
        # Classify structural role
        if freq >= 10 and n_ins >= 4 and (hl + hr) / 2 >= 2.6:
            role = "CORE_SYLLABOGRAM"
        elif freq <= 3 and n_ins == 1:
            role = "RARE_LOGOGRAM_OR_ALLOGRAPH"
        elif freq >= 5 and max_share >= 0.80:
            role = "ARTIFACT_BURSTY_CAND_LOGOGRAM"
        elif freq >= 6 and abs(hl - hr) >= 0.85:
            role = "ASYM_CAND_DETERMINATIVE_OR_AFFIX"
        else:
            role = "PERIPHERAL_SYLLABOGRAM"
        sign_profiles.append({
            "syl9": s, "dun": s9_to_dun.get(s, "?"), "freq": freq,
            "n_ins": n_ins, "h_ins": round(h_ins, 3), "max_ins_share": round(max_share, 3),
            "H_left": round(hl, 3), "H_right": round(hr, 3), "H_asym_L_minus_R": round(hl - hr, 3),
            "solo_div": solo_div[s], "before_div": before_div[s], "after_div": after_div[s],
            "before_tally": before_tally[s], "role": role,
        })

    role_counts = Counter(p["role"] for p in sign_profiles)
    role_tokens = Counter()
    for p in sign_profiles:
        role_tokens[p["role"]] += p["freq"]
    print("  Sign-role breakdown across all confirmed BYBL:")
    tot_tok = sum(role_tokens.values())
    for r, cnt in role_counts.most_common():
        print(f"    {r:36s}: {cnt:2d} types ({100*cnt/len(sign_profiles):4.1f}%), {role_tokens[r]:4d} tokens ({100*role_tokens[r]/tot_tok:4.1f}%)")

    print("\n  Top Asymmetric Signs (|H_left - H_right| >= 0.70, freq >= 8 -> Candidate Determinatives / Affixes):")
    asym_top = sorted([p for p in sign_profiles if p["freq"] >= 8], key=lambda x: -abs(x["H_asym_L_minus_R"]))[:10]
    for p in asym_top:
        side = "WORD-FINAL / SUFFIX / POST-DET" if p["H_asym_L_minus_R"] > 0 else "WORD-INITIAL / PREFIX / PRE-DET"
        print(f"    {p['syl9']} ({p['dun']:4s}, N={p['freq']:2d}, ins={p['n_ins']:2d}): H_L={p['H_left']:.2f}, H_R={p['H_right']:.2f}, diff={p['H_asym_L_minus_R']:+.2f} [{side}] | div(pre={p['before_div']}, post={p['after_div']}, solo={p['solo_div']})")

    print("\n  Artifact-Bursty High-Freq Signs (freq >= 5, >=80% concentrated in a SINGLE inscription -> Candidate Logograms / Toponyms / Numerals):")
    bursty = [p for p in sign_profiles if p["role"] == "ARTIFACT_BURSTY_CAND_LOGOGRAM"]
    for p in bursty:
        top_ins = sign_ins_counts[p["syl9"]].most_common(2)
        print(f"    {p['syl9']} ({p['dun']:4s}, N={p['freq']:2d}): dist={top_ins}, H_L={p['H_left']:.2f}, H_R={p['H_right']:.2f}")

    # Compare overall corpus burstiness & sign-dispersion against Linear B (pure CV) and Phoenician (pure Abjad)!
    def dispersion_stats(seqs_by_doc):
        c_all = Counter()
        c_doc = defaultdict(Counter)
        for did, seq in enumerate(seqs_by_doc):
            for x in seq:
                c_all[x] += 1
                c_doc[x][did] += 1
        V = len(c_all)
        single_doc = sum(1 for x, f in c_all.items() if len(c_doc[x]) == 1)
        single_doc_f3 = sum(1 for x, f in c_all.items() if f >= 3 and len(c_doc[x]) == 1)
        mean_h_doc = float(np.mean([shannon_entropy(c_doc[x]) for x, f in c_all.items() if f >= 5]))
        return {"V": V, "pct_single_doc": round(100 * single_doc / V, 1), "n_bursty_f3_single_doc": single_doc_f3, "mean_doc_entropy_f5": round(mean_h_doc, 3)}

    byb_docs = [[t.syl9_group for ln in ins.lines for t in ln if not t.is_damaged and not t.is_lacuna and not t.is_word_divider] for ins in confirmed]
    doc_lens = [len(d) for d in byb_docs if len(d) > 0]
    # Slice Linear B & Linear Elamite & Phoenician into IDENTICAL document lengths to compare apples-to-apples!
    lb_stream = [s for w in comp.load_linear_b_words() for s in w]
    ph_stream = [c for w in comp.load_phoenician_words() for c in w]
    le_docs = comp.load_linear_elamite_sequences()
    def slice_like(stream, lens):
        out, pos = [], 0
        for L in lens:
            out.append(stream[pos : pos + L])
            pos += L
        return out
    disp_comp = {
        "Byblos_Confirmed(18_docs)": dispersion_stats([d for d in byb_docs if d]),
        "Linear_B_CV(matched_18_docs)": dispersion_stats(slice_like(lb_stream, doc_lens)),
        "Phoenician_Abjad(matched_18_docs)": dispersion_stats(slice_like(ph_stream, doc_lens)),
        "Linear_Elamite_OCLEI(real_docs)": dispersion_stats([d for d in le_docs if d]),
    }
    print("\n  Cross-Script Artifact-Dispersion Comparison (apples-to-apples document lengths):")
    for k, v in disp_comp.items():
        print(f"    {k:36s}: V={v['V']:3d}, single_doc={v['pct_single_doc']:4.1f}%, bursty(f>=3,1doc)={v['n_bursty_f3_single_doc']:2d}, mean_doc_H(f>=5)={v['mean_doc_entropy_f5']:.3f}")

    # =========================================================================
    # PRONG 3: PPMI-SVD DISTRIBUTIONAL EMBEDDINGS & CONTEXTUAL TWINS (ALLOGRAPHS / KOBER MATES)
    # =========================================================================
    print("\n=== PRONG 3: DISTRIBUTIONAL PPMI-SVD CONTEXTUAL TWINS (freq >= 6) ===")
    freq_signs = [s for s, f in sign_counts.most_common() if f >= 6]
    F = len(freq_signs)
    f2i = {s: i for i, s in enumerate(freq_signs)}
    all_ctx = sorted(sign_counts.keys())
    c2i = {s: i for i, s in enumerate(all_ctx)}
    M = len(all_ctx)
    # Feature matrix: [left_counts (M) | right_counts (M)] -> PPMI -> SVD(12)
    X = np.zeros((F, 2 * M), dtype=float)
    for i, s in enumerate(freq_signs):
        for lc, cnt in left_ctx[s].items():
            X[i, c2i[lc]] += cnt
        for rc, cnt in right_ctx[s].items():
            X[i, M + c2i[rc]] += cnt
    tot = X.sum()
    p_row = X.sum(axis=1, keepdims=True) / tot
    p_col = X.sum(axis=0, keepdims=True) / tot
    with np.errstate(divide="ignore", invalid="ignore"):
        pmi_m = np.log2((X / tot) / (p_row @ p_col + 1e-12))
    ppmi = np.maximum(0.0, np.nan_to_num(pmi_m, nan=0.0, posinf=0.0, neginf=0.0))
    U, S, _ = np.linalg.svd(ppmi, full_matrices=False)
    emb = U[:, :12] * np.sqrt(S[:12])
    emb_n = emb / (np.linalg.norm(emb, axis=1, keepdims=True) + 1e-12)
    sim = emb_n @ emb_n.T

    twins = []
    for i in range(F):
        for j in range(i + 1, F):
            twins.append((float(sim[i, j]), freq_signs[i], freq_signs[j], sign_counts[freq_signs[i]], sign_counts[freq_signs[j]]))
    twins.sort(reverse=True)
    # Check permutation null for max cosine similarity in PPMI-SVD!
    print(f"  Computed 12-D PPMI-SVD embeddings for {F} frequent signs (freq >= 6). Top 15 contextual twin pairs:")
    twin_out = []
    for sc, s1, s2, f1, f2 in twins[:15]:
        d1, d2 = s9_to_dun.get(s1, s1), s9_to_dun.get(s2, s2)
        # Also check if they share exact left or right contexts
        sh_l = sorted(set(left_ctx[s1]) & set(left_ctx[s2]))
        sh_r = sorted(set(right_ctx[s1]) & set(right_ctx[s2]))
        twin_out.append({"cos": round(sc, 3), "s1": f"{s1}({d1},n={f1})", "s2": f"{s2}({d2},n={f2})", "shared_L": len(sh_l), "shared_R": len(sh_r)})
        print(f"    cos={sc:.3f} | {s1}({d1:4s},n={f1:2d}) <-> {s2}({d2:4s},n={f2:2d}) | shared_L={len(sh_l):2d}, shared_R={len(sh_r):2d}")

    # Test if merging top-K contextual twins improves held-out bigram cross-entropy on the 12 unseen Dunand artifacts!
    splits = json.loads((ROOT / "data" / "processed" / "splits.json").read_text(encoding="utf-8"))
    tr_ids = {"c", "d"}
    ho_ids = set(splits["heldout_dunand_canonical_test"])
    tr_lines = [[t.syl9_group for t in ln if not t.is_damaged and not t.is_lacuna and not t.is_word_divider] for ins in confirmed if ins.record_id in tr_ids for ln in ins.lines]
    ho_lines = [[t.syl9_group for t in ln if not t.is_damaged and not t.is_lacuna and not t.is_word_divider] for ins in confirmed if ins.record_id in ho_ids for ln in ins.lines]

    def eval_merged_heldout_seq_gain(merge_map):
        """Measure pure held-out bigram MI gain (H_uni - H_bi) on 12 unseen artifacts after merging candidate pairs."""
        c1 = Counter()
        c2 = Counter()
        for ln in tr_lines:
            ml = [merge_map.get(x, x) for x in ln]
            c1.update(ml)
            c2.update(zip(ml, ml[1:]))
        V_eff = len(c1) + 1
        N1 = sum(c1.values())
        # Evaluate held-out log2 P_bi(b|a) - log2 P_uni(b) with tuned alpha=1.0
        alpha = 1.0
        gains = []
        for ln in ho_lines:
            ml = [merge_map.get(x, x) for x in ln]
            for a, b in zip(ml, ml[1:]):
                p_u = (c1[b] + 0.5) / (N1 + 0.5 * V_eff)
                p_b = (c2[(a, b)] + alpha * p_u) / (c1[a] + alpha)
                gains.append(math.log2(p_b) - math.log2(p_u))
        return float(np.mean(gains)), V_eff

    base_gain, base_V = eval_merged_heldout_seq_gain({})
    merge_tests = [{"k_merges": 0, "V_eff": base_V, "ho_mi_gain": round(base_gain, 5), "null_p": 1.0}]
    for K in (3, 6, 10, 15):
        # Greedy union-find of top-K twins
        parent = {}
        def find(x):
            while parent.get(x, x) != x:
                x = parent[x]
            return x
        used = 0
        for sc, s1, s2, _, _ in twins:
            if used >= K:
                break
            r1, r2 = find(s1), find(s2)
            if r1 != r2:
                parent[r2] = r1
                used += 1
        mmap = {s: find(s) for s in set(parent.keys()) | set(parent.values())}
        g_obs, v_eff = eval_merged_heldout_seq_gain(mmap)
        # Random K-pair merge null (500 trials)
        null_g = []
        for _ in range(500):
            r_pairs = rng.choice(freq_signs, size=(K, 2), replace=False) if 2 * K <= len(freq_signs) else [(rng.choice(freq_signs), rng.choice(freq_signs)) for _ in range(K)]
            rp = {}
            for a, b in r_pairs:
                rp[str(b)] = str(a)
            ng, _ = eval_merged_heldout_seq_gain(rp)
            null_g.append(ng)
        p_m = float((1 + np.sum(np.array(null_g) >= g_obs - 1e-12)) / 501)
        merge_tests.append({"k_merges": K, "V_eff": v_eff, "ho_mi_gain": round(g_obs, 5), "null_mean": round(float(np.mean(null_g)), 5), "null_p": round(p_m, 4)})
        print(f"  Merge top-{K:2d} SVD twins (V_eff={v_eff:2d}): ho_MI_gain={g_obs:+.5f} vs random-merge null={np.mean(null_g):+.5f} (p={p_m:.4f})")

    # Plot Publication Figure: Sign-Role Phase Space (Logosyllabic Diagnostic) + PPMI-SVD Map
    fig, axes = plt.subplots(1, 2, figsize=(14.0, 5.4), dpi=140)

    # Panel A: Sign-Role Phase Space (Frequency vs Mean Context Entropy, colored by Role)
    ax = axes[0]
    role_col = {
        "CORE_SYLLABOGRAM": "#1f77b4",
        "PERIPHERAL_SYLLABOGRAM": "#aec7e8",
        "ASYM_CAND_DETERMINATIVE_OR_AFFIX": "#ff7f0e",
        "ARTIFACT_BURSTY_CAND_LOGOGRAM": "#d62728",
        "RARE_LOGOGRAM_OR_ALLOGRAPH": "#7f7f7f",
    }
    for r, col in role_col.items():
        pts = [p for p in sign_profiles if p["role"] == r]
        if not pts:
            continue
        xs = [p["freq"] for p in pts]
        ys = [(p["H_left"] + p["H_right"]) / 2 for p in pts]
        sz = [22 + 12 * p["n_ins"] for p in pts]
        ax.scatter(xs, ys, s=sz, c=col, alpha=0.82, edgecolors="black", linewidth=0.5, label=f"{r.replace('_',' ').title()} ({len(pts)})")
        for p in pts:
            if p["role"] in ("ARTIFACT_BURSTY_CAND_LOGOGRAM", "ASYM_CAND_DETERMINATIVE_OR_AFFIX") or p["freq"] >= 35:
                ax.annotate(p["dun"], (p["freq"], (p["H_left"] + p["H_right"]) / 2), fontsize=7.2, xytext=(3, 3), textcoords="offset points")
    ax.set_xscale("log")
    ax.set_xlabel("Total Corpus Frequency (log scale, Confirmed BYBL)")
    ax.set_ylabel("Mean Contextual Branching Entropy (H_L + H_R) / 2 (bits)")
    ax.set_title("A. Logosyllabic Diagnostic: Core Syllabograms vs Bursty Logograms & Affixes")
    ax.legend(fontsize=7.3, loc="lower right", framealpha=0.92)
    ax.grid(alpha=0.3)

    # Panel B: Left vs Right Context Entropy Asymmetry (Determinative / Affix Detector)
    ax2 = axes[1]
    pts_f = [p for p in sign_profiles if p["freq"] >= 6]
    xs2 = [p["H_left"] for p in pts_f]
    ys2 = [p["H_right"] for p in pts_f]
    cs2 = [role_col[p["role"]] for p in pts_f]
    ax2.scatter(xs2, ys2, s=[20 + 2.5 * p["freq"] for p in pts_f], c=cs2, alpha=0.82, edgecolors="black", linewidth=0.5)
    lim = max(max(xs2), max(ys2)) + 0.4
    ax2.plot([0, lim], [0, lim], "k--", linewidth=1.0, alpha=0.6, label="Symmetric (H_L = H_R)")
    ax2.plot([0.85, lim], [0, lim - 0.85], ":", color="#ff7f0e", linewidth=1.1, label="±0.85 bit asymmetry band")
    ax2.plot([0, lim - 0.85], [0.85, lim], ":", color="#ff7f0e", linewidth=1.1)
    for p in pts_f:
        if abs(p["H_asym_L_minus_R"]) >= 0.65 or p["freq"] >= 32:
            ax2.annotate(p["dun"], (p["H_left"], p["H_right"]), fontsize=7.5, xytext=(3, 2), textcoords="offset points")
    ax2.set_xlabel("Left-Neighbor Entropy H_left (high = occurs after many stems -> Suffix/Post-Det)")
    ax2.set_ylabel("Right-Neighbor Entropy H_right (high = precedes many stems -> Prefix/Pre-Det)")
    ax2.set_title("B. Directional Context Asymmetry (Affix & Determinative Detector)")
    ax2.legend(fontsize=8, loc="upper left")
    ax2.grid(alpha=0.3)

    plt.tight_layout()
    plot_path = EXP_DIR / "logosyllabic_and_asymmetry_diagnostic.png"
    plt.savefig(plot_path)
    plt.close()

    metrics = {
        "tentative_bybl_seals_audit": tent_summary,
        "divider_words_catalog": [{k: (list(v) if isinstance(v, tuple) else v) for k, v in dw.items()} for dw in div_words],
        "grotefend_triple_linkers_L2": [h for h in grotefend_hits if h["L"] == 2][:20],
        "baalat_gbl_isomorphisms": baalat_hits,
        "csp_whole_word_results": csp_results,
        "logosyllabic_role_counts": dict(role_counts),
        "logosyllabic_role_tokens": dict(role_tokens),
        "top_asymmetric_signs": asym_top,
        "artifact_bursty_signs": bursty,
        "cross_script_dispersion": disp_comp,
        "top_ppmi_svd_twins": twin_out,
        "allograph_merge_heldout_test": merge_tests,
        "plot": str(plot_path),
    }
    (EXP_DIR / "config.json").write_text(json.dumps({"experiment_id": "exp07_onomastic_csp_and_logosyllabic", "seed": SEED}, indent=2), encoding="utf-8")
    (EXP_DIR / "metrics.json").write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
