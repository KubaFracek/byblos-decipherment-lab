# Experiment 07: Three Non-Bigram Decipherment Attacks (Onomastic CSP, Logosyllabic Diagnostic, PPMI-SVD Contextual Twins)

## Objective
Go beyond bigram-based statistical decipherment by running three orthogonal structural/combinatorial attacks across the entire confirmed `BYBL` (18 artifacts) + tentative `BYBL?` (14 artifacts/seals) OCBI corpus:
1. **Prong 1 (Onomastic / Grotefend / Joint CSP Whole-Word Matching):** Full audit of `BYBL?` inscriptions/seals, full structural catalog of all 25 carved divider-bounded words (`syl9_001`), exact pattern-isomorphism search for *bʿlt gbl* / *X bn Y* formulas, and a joint CSP whole-word solver calibrated against shuffled-word controls across 5 ancient lexicons.
2. **Prong 2 (Logosyllabic & Determinative Diagnostic):** Map every sign into `(Frequency, Context-Entropy, Directional Asymmetry H_L - H_R, Artifact Dispersion)` and compare apples-to-apples against pure CV (Linear B), pure Abjad (Phoenician), and Linear Elamite.
3. **Prong 3 (PPMI-SVD Distributional Twins & Leakage-Free Allograph Merge Test):** Extract highest-similarity contextual twins and strictly verify whether `c+d`-only SVD merges generalize to the 12 unseen Dunand artifacts (`verify_leakfree_svd.py`).

## Key Verified Results
1. **Prong 1 — Real Morphological Families on Spatula `i` & `k`, `BYBL?` Seal Triage, and CSP Calibration:**
   - **Triage of 14 `BYBL?` seals/fragments:** `t` (`5/5`), `u` (`10/10`, sharing exact 3-gram `F6-B10-G17` with confirmed `BYBL`), and `v` (`3/3`) belong 100% to the confirmed Byblos sign inventory, whereas `b'a/b'b/b'c` (`0/4, 1/5, 0/2`) and `y` (`3/10`) do not.
   - **Confirmed internal word-family structure inside the 25 carved divider-bounded words (`syl9_001`):**
     - Exact stem + suffix pair on Spatula `i`: `W15 (i:5) = E15-H1` vs `W18 (i:6) = E15-H1-A18-E20`.
     - Shared stem across Spatula `i` and `k`: `W14 (i:5, |...|) = E22-A16-G7-syl9_072-G13` vs `W23 (k:4) = E22-syl9_072-G13-syl9_088` (plus `W11 = A16-G7-B8-G13`, `W09/W12 = ...E22-D4...`).
     - Two genuine **1-sign carved words**: `W02 (b:1) = E19` (the tally/numeral sign!) and `W20 (i:9) = | syl9_088 |` (also word-final in `W23 (k:4)`).
   - **Exact `bʿlt gbl` isomorphism (`0=5, 2=6`):** Only 3 hits across the entire corpus (`b@8`, `c@122`, `g@31`), none repeating the same sign sequence across artifacts.
   - **Joint CSP Whole-Word Solver (Zero-Segmentation Control):** Although unconstrained CSP hits `15/23` carved words in Phoenician (`score=72.96`) and `15/23` in Ugaritic (`67.41`), **length-matched shuffled-word null controls achieve identical or higher scores** (`Phoenician null_max = 72.96`, `Ugaritic null_mean = 16.4/23, max = 87.31`). Even with real word boundaries, 23 short carved words over 38 unique signs remain underconstrained for lexicon matching.
2. **Prong 2 — Quantitative Proof of Mixed / Logosyllabic-Tail Structure:**
   - **Core phonetic kernel:** **35 Core Syllabograms** (`33.3%` of types) account for **`76.0%` (909/1,196)** of all tokens; `71` Core+Peripheral syllabograms cover `92.6%`.
   - **3.2× Excess Single-Document Sign Concentration vs Pure Linear B CV:** In length-matched 18-document slices, Byblos has **`27.6%` single-artifact signs** vs **`8.5%` in Linear B CV** and `4.5%` in Phoenician Abjad (sitting directly between pure CV and logosyllabic Linear Elamite `42.4%`).
   - **5 Artifact-Bursty Candidate Logograms/Toponyms (`≥ 80%` in one inscription):** `B5` (`14/17` in `d`), `C2` (`8/9` in `d`), `A12` (`7/8` in `d`), `G4/syl9_080` (`6/6` in `d`), `syl9_017` (`4/5` in `a`).
   - **Directional Affix/Determinative Candidates (`|H_L - H_R| ≥ 0.70`):** Prefix/word-initial (`H_R >> H_L`): `B5 (-0.90)`, `E11 (-0.89)`, `G4 (-0.86)`, `E10 (-0.73)`; Suffix/word-final (`H_L >> H_R`): `A15 (+0.95)`, `E23 (+0.76)`, `A17 (+0.75)`, `G17 (+0.67)`, `E19 (+0.63)`.
3. **Prong 3 — Distributional PPMI-SVD Twins & Leakage Audit:**
   - **Full-corpus SVD** independently pairs **`E19 (syl9_049) <-> syl9_083` (`cos = 0.790`)** — the exact two signs that form long tally runs (`c15/e3` and `l10`)! — and `A3 <-> A6` (`cos = 0.854`, same Dunand visual class).
   - **Strict `c+d`-only SVD** independently ranks **`B11 <-> G1` #2 overall (`cos = 0.896`)**, confirming their exact contextual interchangeability across the `G13-(B11/G1)-A10-E7` formula in `c`, `d`, and `a`, plus 3 same-Dunand-class pairs (`G13↔G4`, `G8↔G4`, `F5↔F3`).
   - **Crucial Leakage Audit (`verify_leakfree_svd.py`):** While in-sample SVD merging looked significant (`p = 0.004`), **strictly leak-free `c+d`-only SVD merges do NOT significantly beat random merges on the 12 unseen artifacts (`p = 0.150..0.795`)** — confirming that blind allograph collapsing cannot yet unlock cross-artifact generalization.
