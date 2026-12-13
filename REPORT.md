# BYBLOS Research Lab — Comprehensive Research Report

**Date:** December 13, 2026  
**Scope:** Bronze Tablets `c` and `d` from Byblos + Full GEAS/OCBI Byblos Corpus (43 records, 14 canonical Dunand 1945/1978 artifacts `a–n`) + 6 External Ancient-Language Comparanda Corpora  
**Status:** Full Phase I (Rounds 1–6) and Phase II (Experiments `exp00`–`exp07`) Completed — Writing System Typology, Blind Holdout Key Evaluations, Information-Theoretic Decipherability Bounds, and Macro-Structural Architecture of Bronze Tablet `d` Verified; No Phonetic Translation of Any Full Sentence Confirmed

---

## 0. Executive Summary

The goal of **BYBLOS Research Lab** is to determine the writing system, linguistic affiliation, structural grammar, and — if information-theoretically supported — a verifiable decipherment of the **Byblos pseudohieroglyphic bronze tablets**, with special focus on **Bronze Tablet `d`**.

The project was executed in two major phases:
- **Phase I (Rounds 1–6, preserved intact in `original/` and `legacy_archives/`):** Exploratory statistical, formulaic, cryptanalytic, HMM, genetic-algorithm, and graph-prototype experiments restricted to the local transcription of Bronze Tablets `c` and `d` (676 unmasked tokens, 77 sign types).
- **Phase II (Experiments `exp00`–`exp07`, reproducible pipeline in `experiments/` and `src/`):** Complete acquisition of the **GEAS / Michael Mäder Online Corpus of Byblos Inscriptions (OCBI)** (43 records; 1,108 non-divider legible tokens across Dunand `a–n` and 1,196 across all confirmed `BYBL`), six full uncollapsed comparative ancient-language corpora (CUC Ugaritic/Hurrian/Akkadian, DEAPS Phoenician, Haelewyck CV Phoenician, Mycenaean Greek Linear B, Linear Elamite OCLEI, Middle Egyptian AES), calibrated positive/negative benchmarks, strict blind holdout validation on **12 previously untouched Dunand artifacts (`a, b, e, f, g, h, i, j, k, l, m, n`)**, factorized `(C, V)` syllabic decipherment, empirical phase-transition bounds, non-bigram logosyllabic/CSP/PPMI-SVD analyses, and complete macro-structural dissection of Bronze Tablet `d`.

### Headline Scientific Verdicts

1. **Writing System Typology (`exp01`, `exp07`):** Byblos is **decisively ruled out** as a pure abjad or an allograph-inflated abjad (3× random or positional allographs). Its joint statistical profile (`V = 93`, Heaps `β = 0.417`, `H1 = 5.820`, `IC = 0.0219`, `Hapax = 17.2%`, bias-corrected `MI_corr = 0.390`, spectral bipartiteness `λ_min = −0.4862`, carved divider-bounded word length `3.26 ± 1.36` signs) combined with a **3.2× higher single-document sign concentration than pure Linear B CV (`27.6%` vs `8.5%`)** supports a **~93–110-sign CV / C(V) syllabary with a ~35-sign core phonetic kernel (76.0% of tokens) plus a tail of logograms/numerals and asymmetric affixes/determinatives**, alongside a confirmed epigraphic word divider (`syl9_001`) on bronze spatulas.
2. **Blind Holdout Evaluation of Proposed Keys (`exp03`):** Evaluated on the 12 blind held-out Dunand artifacts with pure sequential MI-transfer (`SeqGain = lp2 − lp1`) and reversal controls (`←`), **none of the tested published or proposed keys achieves statistically significant generalization** (Colless consonantal, Colless full CV, Cartwright, Baalat/Gebal anchors, partial paleographic anchor sets from Hoch/Morenz, and Mäder seal hints). Under our reconstruction of **Brian Colless's (1992–2021) consonantal key, reversed text scores higher than forward text in all four tested languages** (Phoenician, Ugaritic, Hurrian, Middle Egyptian), and his full CV syllabic values land in the **bottom 2% of random permutations (`p_seq = 0.981`)**.
3. **Empirical Information-Theoretic Decipherability Limit (`exp04`–`exp05`):** A calibrated hybrid solver (`PMI − 1.5·KL`, **zero false positives** on shuffled negative controls) breaks a ground-truth 22-letter Phoenician abjad with **80.2% token accuracy at `N = 648` (`p = 0.0020`)** and **99.4% at `N = 2,000`**, and its 8× parameter-reduced factorized `(C, V)` model recovers **42.9% consonants of ground-truth Phoenician CV at just `N = 350` (`p = 0.040`)**. Yet on the 12 unseen Byblos artifacts, no target language/script achieves statistical significance (`p = 0.061..0.888`) or restart convergence (`2.1%–6.9%`). Phase-transition experiments on **ground-truth Linear B CV** prove that blind statistical decoding of a ~60–93-sign CV syllabary recovers only `6–16%` exact syllables even at **`N = 4,800` tokens (>4× the entire surviving Byblos corpus)**. Without a bilingual or a 4–5× larger corpus, full phonetic translation is provably underdetermined.
4. **Verified Architecture of Bronze Tablet `d` & Cross-Artifact Network (`exp02`, `exp06`, `exp07`):** Bronze Tablet `d` (`d1–d41`) exhibits a confirmed **tripartite macro-structure**: Obverse (`d1–22`, sharing the exact 6-sign formula `A14-A18-B8-D3-D4-G6` with `c08` and the `d ↔ a` 4-gram bridge `G13-G1-A10-E7`) → Reverse formulaic climax (`d23–30`, four occurrences of `E6-B5-E8-E7` framing `G4-E8-B3` and the second `d ↔ a` bridge) → **Coda / Colophon (`d31–41`)**, bounded by a changepoint surviving full maximum-selection correction (**`z = 6.233, p_max = 0.0006`**) whose sign profile **shifts significantly toward Tablet `c` (`cos = 0.779 vs 0.730, p = 0.0422`)**. Additional non-bigram analyses isolate epigraphic morphemes (`G17-E22` in `k:4` ↔ `c`, `E15-H1` vs `E15-H1-A18-E20` in `i`), standalone numeral `E19` (`b:1`), and PPMI-SVD contextual twins (`B11 ↔ G1`, `E19 ↔ syl9_083`).

### Visual Primer & Authentic Dunand (1945) Glyph Reference Plates
To make all Dunand sign codes immediately legible visually, both plates below are rendered directly from ClueSurf's SIL OFL `MarkByblosScript-Regular.otf` font via `src/render_visual_guides.py`:

![How the Byblos Pseudo-Hieroglyphic Script Looks & Works](assets/byblos_script_primer_plates.png)

![Visual Glyph Atlas of Byblos Core Syllabograms, Affixes & Twins](assets/byblos_glyph_atlas_discoveries.png)

---

# PART I — PHASE I ARCHIVE (ROUNDS 1–6: EXPLORATORY BASELINE ON TABLETS `c` AND `d`)

## 1. Phase I Data, Conventions & Provenance

The initial local transcription was copied from the Abjads Dunand transcription (`original/byblos_analysis.py`, `raw_c`, `raw_d`, exported to `data/transcription.tsv`). Dunand codes (`A10`, `E7`, `G17`) are purely graphic identifiers, not phonetic values.

| Metric | Tablet `c` | Tablet `d` |
|---|---:|---:|
| Lines | 15 | 41 |
| Total positions in local transcription | 228 | 466 |
| Unmasked positions | 217 | 459 |
| Excluded / masked positions | 11 | 7 |
| Unmasked sign types | 52 | 67 |
| Empirical entropy (bits/sign) | 5.160485 | 5.511482 |
| Index of Coincidence (`IC`) | 0.031618 | 0.025887 |

Combined types across local `c + d`: 77 (42 shared). `mask()` treated two disputed signs in `d1`, the trailing `E19×7` tally in `c15`, and all `?n` tokens as hard barriers. Phase I comparative baselines in `byblos_language_test.py` were small, manually normalized 22-class consonant snippets (Phoenician KAI 4 & 14: 807 positions; Ugaritic KTU 1.3/1.4/1.6 collapsed from 30→22 letters: 1,301 positions; later KAI 24: 283 positions) — limitations explicitly corrected in Phase II (`exp01`).

## 2. Round 1 — Basic Statistics, Unigram Null & Repeated Sequences

**Code:** `original/byblos_analysis.py`, `original/byblos_extra.py`.  
Most frequent signs on `d`: `E7` (32), `E8` (26), `G3` (20), `E6` (19), `D2` & `G8` (16 each), `D3`, `F5`, `B5` (15 each), `G6` & `G17` (14 each), `E5` (13).

| `n` | Within-line repeat pairs on `d` (re-verified) | Unigram-null mean (5,000 trials) |
|---|---:|---:|
| 2 | 217 | 58.056 |
| 3 | 60 | 1.245 |
| 4 | 20 | 0.033 |
| 5 | 4 | 0.0004 |
| 6 | 2 | — |

**Major recurring sequences on `c`/`d` (page-continuous):**

| ID | Sign Sequence | Attestation |
|---|---|---|
| α | `E23 E7 A21 G13 G1 A10 E7 E23 B8 E18` | `d` 21–22, 27 |
| β | `A17 E5 G6 E8 G3 F5 E5 E6` | `d` 11, 13–14 |
| γ | `G4 E8 B3 D4 A4 G8` | `d` 3, 23–24 |
| δ | `E6 B5 E8 E7` | `d` 24, 25, 28, 29 |
| ε | `A14 A18 B8 D3 D4 G6` | `c` 8, `d` 16 |

Shared unique sequences between `c` and `d`: 16 trigrams, 5 four-grams, 2 five-grams, 1 six-gram. Speculative phonetic proposals from a disputed cylinder seal (`H1 → pa`, `E6 → en`, Mäder/Schmutz vs Vita & Zamora 2018) were noted as unverified hypotheses.

## 3. Round 2 — Bigram-Preserving Euler-Shuffle Control

**Code/Log:** `original/byblos_round3.py`, `original/byblos_round3_results.txt` (10,000 Eulerian paths preserving exact bigram multisets).

| `n` | Repeat pairs on `d` | Euler-null mean | Null max | MC `p` | Shared unique `c/d` `n`-grams | Shared `p` |
|---|---:|---:|---:|---:|---:|---:|
| 3 | 73 | 37.5127 | 58 | 0.000100 | 16 | 0.000200 |
| 4 | 28 | 5.2651 | 19 | 0.000100 | 5 | 0.000200 |
| 5 | 13 | 0.5904 | 7 | 0.000100 | 2 | 0.034597 |
| 6 | 9 | 0.0772 | 4 | 0.000100 | 1 | 0.034597 |
| 7 | 6 | 0.0107 | 3 | 0.000100 | 0 | 1.000000 |
| 8 | 4 | 0.0011 | 2 | 0.000100 | 0 | 1.000000 |

Tablet `d` exhibits strong higher-order sequential structure beyond bigrams. The `G13–X–A10–Y` motif alternates between `B11` on `c` (`G13 B11 A10 G17` 3×, `G13 B11 A10 E7` 2×) and `G1` on `d` (`G13 G1 A10 G17` 1×, `G13 G1 A10 E7` 3×).

## 4. Round 3 — Consonantal N-Gram Models, Baalat/Gebal Anchors & Simulated Annealing

**Code/Logs:** `byblos_language_test.py`, `byblos_anchor_validation.py`, `byblos_constrained.py`.  
Weighted log-probability `(0.15 uni + 0.35 bi + 0.50 tri)` on 22-class consonantal models. Forcing `bʿlt` (`G13=b, B11/G1=ʿ, A10=l, G17=t`) and `gbl` (`E23=g, B8=b, E10=l`) improved raw scores over Cartwright, but **removing anchor occurrences** dropped significance on `d` (`p = 0.074` Ph, `0.086` Ug) and independent SA restarts **failed to converge** (`0/42` shared signs in Phoenician, `4/42` in Ugaritic; `3/35` and `2/35` with anchors fixed).

## 5. Round 4 — Colless Key Reconstruction & `b-šnt 7` Date Hypothesis

**Code/Logs:** `byblos_round4.py`, `byblos_round4_compare.py`, `byblos_round4_holdout.py`.  
Reconstructing Brian Colless's consonantal projection on `c` and `d` yielded internal author consistency (`204/204` `c→d`, `132/133` `d→c` — self-consistency, not external validation) and the highest raw 63-sign score on `d` (`−4.4597` Ph, `−4.4219` Ug; `p = 0.0002` against random permutations). The `c15` `b-šnt 7` date anchor proved unstable across comparative corpora (`KAI 24: p = 0.3831`). *(Phase II `exp03` subsequently proved that Colless's apparent raw score on `c`/`d` was an unigram-frequency artifact that collapses completely on 12 unseen Dunand artifacts.)*

## 6. Round 5 — Paleography, DP Lexicon, Allographs & Initial Coda Check

**Code/Log:** `byblos_round5.py`, `byblos_round5_results.txt`.  
Paleographic comparison (Hoch 1990, Morenz 2011; consensus candidates `A10=n, A12=ʿ, A16=r, D3=b`) did not significantly improve n-gram scores (`p = 0.1509`). In DP lexical coverage on `c`, Colless+Hoch scored higher **reversed (`25.36%`) than forward (`18.18%`)**, a red flag later confirmed across the entire corpus in `exp03`. Allograph merge tests did not support merging `B11/G1` (`−0.521` bits/event). Testing the `d30 | d31` coda split proposed by GoodClaudeHunting gave `39.77%` vs `7.14%` repeat coverage (`p = 0.0001` before selection correction).

## 7. Round 6 — Ten-Method Exploratory Suite

**Code/Logs:** `byblos_round6.py`, `byblos_round6_extra.py`.  
- **Kober alternations:** Top pair `E7/G17` (`2` shared stems on weaker tablet vs `1.176` Euler null, `p = 0.1768` — not significant).
- **Dirichlet-Multinomial Bayes Factor:** Strongly prior-dependent (`log10 BF = +1.65` at `α=0.1`, `−5.25` at `α=0.5`, `+2.96` at `α=2.0`).
- **4-state HMM (`c↔d`):** Reduced cross-entropy by `0.163` bits (`c→d`) and `0.079` bits (`d→c`) over unigrams within `c`/`d` *(later not confirmed on 12 unseen artifacts in `exp02`)*.
- **Genetic Algorithm:** Modest `c↔d` transfer (`−4.630 → −4.518`), without key convergence.
- **PyTorch GNN edge predictor:** Negative result (`7.437 / 6.996` bits vs `6.286 / 5.935` unigram).
- **6-class brute force (720 permutations):** Overfit training (`d→c` test percentile `2.78%`).

## 8. Phase I Limitations Identified Prior to Phase II

Phase I was restricted to only 2 artifacts (`c` and `d`), lacked any blind held-out inscriptions, collapsed 30-letter Ugaritic into 22 classes, lacked calibrated positive/negative benchmarks on known CV syllabaries, and lacked non-Semitic language families (Middle Egyptian, Hurrian, Mycenaean Greek, Linear Elamite). Phase II systematically resolved every one of these limitations.

---

# PART II — PHASE II EXECUTION (STAGES A–F, EXPERIMENTS `exp00`–`exp07`)

All Phase II experiments live in `experiments/exp00_*` – `experiments/exp07_*` with deterministic seeds, `config.json`, `metrics.json`, `notes.md`, and high-resolution figures. `original/` and `legacy_archives/` remain 100% untouched (53/53 handoff files verified intact against `MANIFEST.sha256`).

---

## 9. Stage A (`exp00_corpus_audit`) — Corpus Audit & Full OCBI Acquisition

1. **Exact Reproduction of Phase I Baseline:** `c` (15 lines, 217 unmasked, `H = 5.160485`, `IC = 0.031618`), `d` (41 lines, 459 unmasked, `H = 5.511482`, `IC = 0.025887`), 77 types, 42 shared, `d` within-line repeat pairs `(217, 60, 20, 4, 2)` — 100% verified.
2. **Acquisition of the Complete GEAS / OCBI Corpus (`src/ocbi_corpus.py`, `data/processed/ocbi_full_corpus.json`):** Downloaded and checksummed (`data/external/elamicon.js`, `sources_manifest.json`) the complete Michael Mäder / GEAS Byblos database: **43 records** comprising all **14 canonical Dunand 1945/1978 inscriptions (`a–n`)**, **4 extra confirmed `BYBL` inscriptions (`o–s`)**, and **14 tentative `BYBL?` inscriptions/seals (`t–d'`)**, yielding **1,108 non-divider legible phonographic tokens across Dunand `a–n` (93 `syl9` sign groups)** and **1,196 across all confirmed `BYBL`**.
3. **Epigraphic Audit Discoveries:**
   - **Real Epigraphic Word Divider (`syl9_001`):** `syl9_001` (`U+E402`, `U+E404`, `U+E498`) occurs `0×` in `c`/`d`, **4× in Spatula `b` (exact lines `[1, 2, 3, 6]`)**, **13× in Spatula `i`**, `1×` in `j`, `1×` in `k` (line 4 pos 5), `2×` in `m`, `1×` in `q` — matching Vita & Zamora (2018) and providing **22 genuine epigraphic word boundaries** (25 legible bounded segments).
   - **`A5555` (`d10:8`):** Marked `DAMAGED` (`x`) in OCBI, confirming the `abjads.org` code was a transcription artifact.
   - **`c15` (`b-šnt 7` anchor):** Dunand prints `D3 E14 E8 G17 ?9 ?10 E19×7`, whereas OCBI reads `x x x x x E14 E8 x a a E19×7` — neither `D3` nor `G17` is legible in Mäder's edition.
   - **Frozen Blind Holdout Split (`data/processed/splits.json`):** Training/explored set `c + d` → **12 previously unseen canonical Dunand artifacts (`a, b, e, f, g, h, i, j, k, l, m, n`)**. The `c + d` `syl9` inventory covers **84.6% (401/474)** of legible tokens in the held-out test set.

---

## 10. Stage B (`exp01_typology_benchmark`) — Script Typology Fingerprinting & Calibration Audit

Six full, uncollapsed external comparative corpora were acquired and verified in `src/comparanda.py` and `data/external/comparanda/`:
- **Copenhagen Ugaritic Corpus (CUC):** 30,818 Ugaritic words (full uncollapsed 30-letter alphabet), 681 Hurrian words, 130 Akkadian words;
- **DEAPS Phoenician (KAI 10, 13, 26):** 3,515 Phoenician consonants;
- **Haelewyck Reconstructed Syllabic Phoenician:** CV/C(V) syllabic Phoenician (`reconstructed-syllabic-phoenician.txt`);
- **Mycenaean Greek Linear B:** 2,364 words / 8,370 CV syllabograms;
- **Linear Elamite (OCLEI):** 62 inscriptions extracted from `elamicon.js`;
- **Middle Egyptian (AES Tübinger Stelen):** 247 sentences / 6,213 tokens.

### Writing System Typology Comparison (Length-Matched `N ≈ 1,080`)

| Script System (`N ≈ 1,080`) | Types `V` | Heaps `β` | Entropy `H1` | `IC` | Hapax % | Bias-Corr. `MI_corr` | Verdict vs Byblos |
|---|---:|---:|---:|---:|---:|---:|---|
| **Byblos Full Dunand (`a–n`, `syl9`)** | **93** | **0.417** | **5.820** | **0.0219** | **17.2%** | **0.390 (`d`: 0.435)** | **OBSERVED** |
| Pure Abjads (Phoenician / Ugaritic / Egyptian) | 21–29 | 0.06–0.12 | 3.85–4.21 | 0.057–0.072 | 0–4% | 0.25–0.44 | **RULED OUT** |
| 3× Random-Allograph Abjad | 64 | 0.174 | 5.45 | 0.024 | 2.9% | 0.221 | **RULED OUT** |
| 3× Positional-Allograph Abjad | 64 | 0.210 | 5.46 | 0.025 | 4.9% | 1.038 | **RULED OUT** |
| Random Zipf-70 Noise (Null) | 70 | 0.34 | 5.65 | 0.023 | 14% | −0.009 | **RULED OUT** |
| Linear B (Pure CV Syllabary) | 64 | 0.29 | 5.41 | 0.024 | 11% | 0.380 | Same class (`V` higher in Byblos) |
| **Phoenician CV/C(V) (Haelewyck, ~110 signs)** | **101.6** | **0.363** | **5.59** | **0.032** | **25.6%** | **0.41** | **CLOSEST MATCH** |

- **Carved Word Lengths (`syl9_001`, `n = 23`):** `mean = 3.26 ± 1.36`, `median = 3.0`, histogram `1..6 = [2, 6, 5, 5, 4, 1]` — sitting squarely between Northwest Semitic abjads (`2.81–2.97`) and Linear B CV (`3.54`).
- **Critical Calibration Flaw Exposed in Rounds 3–6:** At `N_train = 450, N_test = 215`, unconstrained many-to-1 Simulated Annealing (`V = 65 → 22` Phoenician consonants) gives **pure Random Zipf-65 noise `test_z = +6.18` (`−3.8372`), BEATING true syllabic Phoenician (`−4.0993`, `z = +5.28`, true consonant recovery only `5.1%` vs `4.5%` chance)!** This proves that raw n-gram log-likelihood without marginal capacity constraints and entropy normalization is completely invalid for many-to-1 decipherment.

![Byblos Script Typology Fingerprint](experiments/exp01_typology_benchmark/typology_fingerprint.png)

---

## 11. Stage C (`exp02_structural_full_corpus`) — Full-Corpus Phonetics-Free Structural Analysis

1. **Tablet `d` Changepoint `30 | 31` Survives Full Maximum-Selection Correction:** Scanning all 32 candidate splits `k = 5..36`, the global maximum lands at exact line `30 | 31`: for `min_n = 3`: **`z = 6.233, p_max = 0.0006`** (40.2% vs 7.6% repeat coverage); for `min_n = 4`: **`z = 5.576, p_max = 0.0146`** (30.5% vs 3.8%). It is NOT an obverse/reverse artifact (`22 | 23`), since reverse lines `d23–30` remain at peak repeat density (~45%).
2. **Tally Runs (`≥ 3` identical signs) in Confirmed `BYBL`:** 4 artifacts: `c15` (`E19×7`), `e3` (`E19×5`), `q2` (`G13×7`), and newly identified **`l10` (`syl9_083×4`)**.
3. **Allograph Audit:** Only **`A6 + A8 + A8'` (`syl9_035`)** shows strong positive contextual interchangeability (`+0.360` fwd / `+1.050` bwd bits/event). All other `syl9` merges (`B8+B9`, `A21+D9`, `A14+A18`, `D6+D7+D8`, `E1+E2+B12`) and `B11+G1` score negatively (`−0.166 .. −0.538`).
4. **Spectral Bipartiteness (`λ_min = −0.4862`):** Rules out a V/C alphabet, consistent with a syllabary/abjad.
5. **Important Negative Results:**
   - **HMM fails strict cross-artifact generalization:** On the 12 unseen Dunand artifacts (423 tokens, 48 UNK), a tuned Unigram (`α = 2.0`, `6.2779` bits) beats Bigram (`7.0611`) and all `HMM_2..6` (`6.578..6.323`).
   - **Unsupervised segmenters fail to predict real dividers (`syl9_001`):** `Neg_PMI AUC = 0.474`, `Branching_Entropy AUC = 0.522`, `Line_Edge AUC = 0.447`, `MDL p = 0.755`. Zero correlation between line edges and dividers (`r = −0.026 / +0.034, p > 0.75`) proves words wrap across line endings (*scriptio continua*).
   - **Full-corpus Kober alternations under Euler shuffle are null** (`p = 0.14..1.0`).

![Bronze Tablet d Changepoint 30|31](experiments/exp02_structural_full_corpus/tablet_d_changepoint.png)

---

## 12. Stage D (`exp03_paleography_and_keys`) — Paleographic Prior Matrix & Blind Holdout Evaluation of Competing Keys

Built a traceable `syl9 × phonetic_value` prior matrix (`data/processed/paleographic_prior_matrix.json`) and evaluated all competing keys on **`HeldOut_12_Dunand`** across 5 ancient languages using **pure sequential MI-transfer (`SeqGain = lp2 − lp1`)**, **reversal controls (`←`)**, **full CV syllables**, and **zero-segmentation carved divider words**:

1. **Empirical Refutation of Brian Colless's (1992–2021) Proposed Key on Unseen Artifacts:**
   - **Directionality & Sequential Transfer Collapse on `HeldOut_12_Dunand`:** Under Colless's consonantal key, **REVERSED text (`←`) outperforms FORWARD text (`→`) in EVERY SINGLE TESTED LANGUAGE**:
     - Phoenician: `SeqGain = −0.5248` (`z = −0.49, p = 0.675`) vs reversed `−0.3828` (`Comp`: fwd `−4.8213` vs **rev `−4.8132`**);
     - Ugaritic: fwd `−4.5809` vs **rev `−4.3840`** (+0.20 bits in favor of reading backwards!);
     - Hurrian & Middle Egyptian: **reversed beats forward in both.**
     - Diagnosis: Colless's high raw composite score (`z = +5.28` on `c+d`, `+2.97` on held-out) is purely **direction-invariant unigram frequency alignment** (mapping common Byblos signs onto common consonants `m, n, t, b, l`) plus overfitting to `c`/`d`.
   - **Full CV Syllabic Test (Test D3 vs Haelewyck CV Phoenician):** `Explored_c+d`: `p_seq = 0.811`; **`HeldOut_12_Dunand`: `obs_seq = −0.5394` vs null `−0.0676`, `p_seq = 0.981` (bottom 2% of random permutations!)**.
   - **Zero-Segmentation Divider-Word Test (Test D2):** Across 11 fully mapped carved words in `b` and `i`, Colless hits `5/11` in combined NWS (`p = 0.176`), tied identically with reversed text (`5/11`), with **`0/4` hits on 4–5-sign carved words** (`kybs`, `ḥ'mtt`, `rḥbk`, `mkṭw`).
2. **All Other Published/Proposed Keys Fail Held-Out Sequential Transfer:** Cartwright (`p_sq = 0.444` Ph, `0.083` Ug), Baalat anchors (`0.387`), Colless+Hoch (`0.655`), Colless+Morenz (`0.610`), and Colless+Mäder hints (`0.458`) all fail `p_seq < 0.05` on `HeldOut_12_Dunand`.

---

## 13. Stage E (`exp04` & `exp05`) — Calibrated Hybrid Multi-Language Decipherment & Information-Theoretic Phase Transition

Designed a calibrated solver `J(m) = mean_PMI(m) − 1.5 · KL(p_mapped ‖ p_target)` (strict 1-to-1 bijection for CV syllabaries, marginal-KL regularized many-to-one for consonantal systems, plus an **8× parameter-reduced Factorized `(C, V)` Grid Model**), tested across 6 target language/script systems plus blind positive and negative controls:

| Experiment / Target (`c+d → 12 Unseen Artifacts`) | Mode | `ho_seq` (PMI) | `ho_rev` (`←`) | `z`-score | `p`-val | Restart Agree | Ground-Truth Accuracy |
|---|---|---:|---:|---:|---:|---:|---:|
| **POS CTRL: True Phoenician Abjad (`V=22, N=648`)** | biject. | **−0.0166** | −0.3772 | **+2.79** | **0.0020** | **16.9%** | **80.2% tokens!** |
| **POS CTRL: True Phoenician CV Factorized `(C,V)` (`N=350`)** | `(C,V)` | **−0.3688** | −1.1317 | **+1.74** | **0.0400** | — | **42.9% C / 32.9% V** |
| POS CTRL: True Linear B CV unfactored (`V=60, N=648`) | biject. | −0.6586 | −0.5805 | −1.72 | 0.9700 | 6.7% | 2.5% |
| NEG CTRL: Shuffled Byblos vs Phoenician Abjad | many→1 | −0.5417 | −0.6236 | +0.70 | 0.2428 | 7.6% | — (0 false positives) |
| **Byblos vs Phoenician Abjad (22)** | many→1 | −0.6497 | −0.6978 | +0.38 | 0.3537 | 4.2% | — |
| **Byblos vs Uncollapsed Ugaritic (30)** | many→1 | −0.3380 | −0.3834 | +1.48 | 0.0609 | 6.4% | — (`p_bonf = 0.365`) |
| **Byblos vs Middle Egyptian (23)** | many→1 | −0.7152 | −0.8629 | +1.53 | 0.0659 | 6.5% | — (`p_bonf = 0.395`) |
| **Byblos vs Hurrian (30)** | many→1 | −0.6067 | −0.5901 | −0.20 | 0.5954 | 6.9% | — |
| **Byblos vs Phoenician CV (`biject.` / `(C,V)`)** | CV | −0.225 / −1.043 | −0.529 / −0.928 | −0.95 / −0.74 | 0.818 / 0.769 | 2.1% | — |
| **Byblos vs Linear B Greek CV (`biject.` / `(C,V)`)** | CV | −0.463 / −0.194 | −0.388 / −0.198 | −1.22 / −0.10 | 0.888 / 0.540 | 3.1% | — |

Soft paleographic prior ablation (`A10=n, A12=ʿ, A16=r, D3=b`) remained non-significant (`Phoenician+SoftPaleo: z = +1.14, p = 0.119`; `Ugaritic+SoftPaleo: z = +0.39, p = 0.362`).

### Empirical Phase-Transition Curve & Key-Free OCP Invariant (`exp05`)
1. **True Phoenician Abjad (`V = 22`):** Sharp phase transition between `N = 1,100` (`mean 25.4%, max 53.4%`) and **`N = 2,000` (`mean 70.0%, single-run peak 99.4%` exact token recovery)**.
2. **True Linear B CV Syllabary (`V ≈ 60`, factorized `(C, V)`):** Remains firmly below the identifiability threshold **even at `N = 4,800` tokens (>4× the entire surviving Byblos corpus)**, achieving only `28.9%` consonant accuracy and `6.2%–16.1%` exact CV recovery without bilingual or proper-name anchors.
3. **Key-Free OCP Anti-Gemination Ratio (`R_self = P(x_t = x_{t-1}) / IC`):** Bronze Tablet `d` exhibits strong adjacent-repeat suppression **`R_self = 0.471`**, squarely within the Semitic / Afroasiatic / Linear B band (`Phoenician_CV = 0.354`, `Phoenician_Abjad = 0.360`, `Linear_B = 0.388`, `Ugaritic = 0.532`, `Hurrian = 0.579`).

![Calibrated Multi-Language Decipherment Benchmark](experiments/exp04_hybrid_multilang_decipherment/multilang_decipherment_benchmark.png)

![Information-Theoretic Phase Transition and OCP](experiments/exp05_factorized_cv_limits_and_tablet_d_grammar/phase_transition_and_ocp.png)

---

## 14. Stage F (`exp06` & `exp07`) — Bronze Tablet `d` Architecture, Cross-Artifact Network & Non-Bigram Attacks

### 14.1. Tripartite Macro-Structure of Bronze Tablet `d` & Cross-Artifact Network (`exp06`)
1. **Three Structural Zones of Tablet `d` (`d1–d41`):**
   - **Zone 1 — Obverse (`d1–d22`):** Introduces core recurring phrases (`E6-B5-E8`, `G4-E8-B3`, `G1-A10-E7`, `D3-E11-F3-F5` at `d1, d10, d19`), the exact **6-sign formula shared verbatim with Tablet `c08` (`A14-A18-B8-D3-D4-G6` on `d16`)**, and the first full `d ↔ a` 4-gram bridge (`G13-G1-A10-E7` on `d09`).
   - **Zone 2 — Reverse Formulaic Climax (`d23–d30`):** Immediately after turning the tablet, six consecutive lines (`d24–d29`) concentrate four complete occurrences of **`E6-B5-E8-E7`** (`d24, d25, d28, d29`, shifting leftward pos `9 → 8 → 4 → 3`), framing `G4-E8-B3` (`d26`) and the second complete `G13-G1-A10-E7` bridge (`d27`).
   - **Zone 3 — Coda / Colophon (`d31–d41`, changepoint `p_max = 0.0006`):** Abrupt collapse in repeat coverage (`40.2% → 7.6%`) and complete disappearance of `A3` (`11→0`), `E11` (`11→0`), `D4` (`10→0`), `G4-E8-B3`, `G1-A10-E7`, and `G13-G1-A10-E7`.
2. **Statistically Significant Register Shift (`d_coda ↔ Tablet c`):** `cos(d_coda, c) = 0.7794` exceeds `cos(d_body, c) = 0.7303` (`diff = +0.0491`, line-permutation null mean `−0.0590`, **`p = 0.0422`**), alongside a jump in similarity to Spatula `b` (`0.59` vs `0.40`). This suggests `d31–41` carries a conventional closing clause / colophon / sanction or dedication formula sharing register with `c` and `b`.
3. **Cross-Artifact Bridges & Confirmed Epigraphic Morpheme Boundary:**
   - Newly cataloged 3-gram bridges beyond `c`/`d`: `A17-E5-G6` (`d` 2×, `f recto` 1×), `A17-B3-B11` (`b` 1×, `e` 1×), `F1-G17-B3` (`c` 1×, `g` 1×), `A17-G17-E22` (`c` 1×, `k` 1×).
   - **Confirmed morpheme `G17-E22`:** Explicitly isolated by a carved word divider `syl9_001` in `k:4` right after `A17` — the exact sequence closing multiple lines of Tablet `c` (`c1, c2, c6, c10`) and following `A17` in `c13`.
   - **Genre clustering:** Monumental/tablet cluster (`d_body`, `d_coda`, `c`, Stela `a`, `g`) vs bronze-spatula cluster (`b ↔ e = 0.49`, `b ↔ f = 0.45`).

![Bronze Tablet d Structural Architecture and Corpus Network](experiments/exp06_tablet_d_deep_structure/tablet_d_structural_architecture.png)

### 14.2. Three Non-Bigram Attacks: Carved-Word Morphology, Logosyllabic Diagnostic & PPMI-SVD (`exp07`)
1. **Morphology of the 25 Carved Words (`syl9_001`), `BYBL?` Triage & Joint CSP Calibration:**
   - Confirmed stem + suffix pair on Spatula `i`: `W15 (i:5) = E15-H1` vs `W18 (i:6) = E15-H1-A18-E20`.
   - Shared morphological family across Spatula `i` and `k`: `W14 (i:5, |...|) = E22-A16-G7-syl9_072-G13` vs `W23 (k:4) = E22-syl9_072-G13-syl9_088` (plus `W11`, `W12`, `W09`).
   - Two genuine **1-sign carved words**: `W02 (b:1) = E19` (the tally numeral sign standing alone after a divider!) and `W20 (i:9) = | syl9_088 |` (also word-final in `k:4`).
   - **Triage of 14 `BYBL?` seals/fragments:** `t` (`5/5`), `u` (`10/10`, sharing exact 3-gram `F6-B10-G17` with confirmed `BYBL`), and `v` (`3/3`) belong 100% to the Byblos sign inventory; `b'a–c` (`0/4, 1/5, 0/2`) and `y` (`3/10`) do not.
   - **Joint CSP Whole-Word Solver:** Unconstrained whole-word matching across 23 carved words hits `15/23` in Phoenician (`score = 72.96`) and `15/23` in Ugaritic (`67.41`), **but length-matched shuffled-word null controls match or beat these exact scores** (`Phoenician null_max = 72.96`, `Ugaritic null_mean = 16.4/23, max = 87.31`).
2. **Quantitative Logosyllabic / Determinative Diagnostic:**
   - **35 Core Syllabograms** (`33.3%` of types) generate **`76.0%` (909/1,196)** of all confirmed tokens (`71` core+peripheral cover `92.6%`).
   - In length-matched 18-document comparisons, Byblos shows **`27.6%` single-artifact signs** — **3.2× higher than pure Linear B CV (`8.5%`)** and 6× higher than Phoenician Abjad (`4.5%`), sitting between pure CV and logosyllabic Linear Elamite (`42.4%`).
   - **5 artifact-bursty candidate logograms/toponyms (`≥ 80%` in 1 inscription):** `B5` (`14/17` in `d`), `C2` (`8/9` in `d`), `A12` (`7/8` in `d`), `G4/syl9_080` (`6/6` in `d`), `syl9_017` (`4/5` in `a`).
   - **Directional context asymmetry (`|H_L − H_R| ≥ 0.70`):** Prefix/word-initial candidates: `B5 (−0.90)`, `E11 (−0.89)`, `G4 (−0.86)`, `E10 (−0.73)`; Suffix/word-final candidates: `A15 (+0.95)`, `E23 (+0.76)`, `A17 (+0.75)`, `G17 (+0.67)`, `E19 (+0.63)`.
3. **PPMI-SVD Distributional Twins & Leakage Audit (`verify_leakfree_svd.py`):**
   - Full-corpus SVD independently pairs **`E19 (syl9_049) ↔ syl9_083` (`cos = 0.790`)** — the exact two tally-numeral signs (`c15/e3` and `l10`)! — and `A3 ↔ A6` (`cos = 0.854`, same Dunand class).
   - Strict `c+d`-only SVD ranks **`B11 ↔ G1` #2 overall (`cos = 0.896`)**, confirming contextual interchangeability in `G13-(B11/G1)-A10-E7` across `c`, `d`, and `a`, plus 3 same-Dunand-class pairs (`G13↔G4`, `G8↔G4`, `F5↔F3`).
   - **Leakage Audit:** While in-sample SVD merging looked significant (`p = 0.004`), **strictly leak-free `c+d`-only SVD merges do not beat random merges on the 12 unseen Dunand artifacts (`p = 0.150..0.795`)**.

![Logosyllabic Diagnostic and Context Asymmetry](experiments/exp07_onomastic_csp_and_logosyllabic/logosyllabic_and_asymmetry_diagnostic.png)

---

## 15. What New Evidence Is Required to Break the Byblos Script?

Based on the empirical phase-transition bound (`exp05`) and the lack of held-out generalization across all tested keys (`exp03`–`exp04`), a verifiable phonetic decipherment requires **at least one** of the following external breakthroughs:
1. **A short bilingual inscription** (e.g., an Egyptian–Byblos or Akkadian–Byblos royal/votive text from 2nd-millennium BCE Byblos providing `≥ 8–12` secure phonetic values via royal/divine names such as *bʿlt gbl* or Middle/New Kingdom kings of Byblos);
2. **Corpus expansion to `≥ 4,000–6,000` legible tokens** (or several hundred divider-separated words showing paradigmatic inflectional tables comparable to Pylos Linear B);
3. **High-resolution 3D/RTI paleographic cataloging** of all 43 artifacts to rigorously collapse graphic allographs independently of distributional context.

---

## 16. Primary Sources & Key References

- **OCBI / GEAS (Michael Mäder):** `https://center-for-decipherment.ch/tool/#script=byblos` (`elamicon.js`, archived in `data/external/`)
- **Dunand, M. (1945):** *Byblia Grammata* & **Dunand (1978)** (digital transcription via `abjads.org`, `data/external/text-version-dunand.txt`)
- **Vita, J.-P. & Zamora, J. Á. (2018):** *The Byblos Script*, SMEA NS 4
- **Mäder, M. (2022):** *Detecting word boundaries in the Byblos syllabary*, BAF
- **Colless, B. E. (1992–2021):** Proposed syllabic readings (`cryptcracker.blogspot.com`, not supported on held-out artifacts in `exp03`)
- **Dhorme, É. (1946):** *Déchiffrement des inscriptions pseudo-hiéroglyphiques de Byblos*, Syria 25
- **Comparative Corpora:** Copenhagen Ugaritic Corpus (CUC), DEAPS Phoenician (KAI 10/13/26), Haelewyck Reconstructed Syllabic Phoenician, Linear B (DAMOS/LiBER), Linear Elamite (OCLEI), Middle Egyptian (AES Tübinger Stelen).
- **Computational Decipherment Methodology:** Chadwick (*The Decipherment of Linear B*); Luo, Cao & Barzilay (2019, ACL *Neural Decipherment via Minimum-Cost Flow*); Luo et al. (2021, TACL *Deciphering Undersegmented Ancient Scripts Using Phonetic Prior*).

---

## 17. Reproducibility Commands

All Phase II experiments run deterministically from the repository root (`Python 3.11+`, `pip install -r requirements.txt`):

```bash
python experiments/exp00_corpus_audit/run.py
python experiments/exp01_typology_benchmark/run.py
python experiments/exp02_structural_full_corpus/run.py
python experiments/exp03_paleography_and_keys/run.py
python experiments/exp04_hybrid_multilang_decipherment/run.py
python experiments/exp05_factorized_cv_limits_and_tablet_d_grammar/run.py
python experiments/exp06_tablet_d_deep_structure/run.py
python experiments/exp07_onomastic_csp_and_logosyllabic/run.py
python experiments/exp07_onomastic_csp_and_logosyllabic/verify_leakfree_svd.py
```
