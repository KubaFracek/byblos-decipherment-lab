# Experiment 02 (Stage C): Full-Corpus Phonetics-Free Structural & Cryptographic Analysis

## Objectives
1. Test the Tablet `d` coda split (`d1–30` vs `d31–41`) with full selection-bias correction across all candidate changepoints `k = 5..36`.
2. Audit cross-inscription formula bridges and tally-closing runs across the entire confirmed `BYBL` OCBI corpus.
3. Run full-corpus Kober paradigmatic alternations (stem lengths 2 & 3, both suffixal and prefixal) against 800 bigram-preserving Euler shuffles.
4. Evaluate four unsupervised word-boundary segmenters trained on divider-free inscriptions (`c, d, a, ...`) directly against the **22 real epigraphic word dividers (`syl9_001`)** on `b, i, j, k, m, q`.
5. Evaluate HMM (`S = 2, 3, 4, 6`) trained on `c+d` strictly on the **12 held-out Dunand 1945/1978 artifacts** (`a, b, e, f, g, h, i, j, k, l, m, n`) with proper out-of-vocabulary (`UNK`) handling and tuned unigram baseline.
6. Audit all paleographic merges proposed by Mäder (`syl9`) plus `B11/G1` using leave-face-out next/prev sign cross-entropy.

## Key Positive Findings
1. **Selection-Corrected Changepoint Confirmed on Tablet `d` (`30 | 31`):**
   - Searching ALL 32 split points `k = 5..36`, the global maximum standardized gap falls at **exact line `30 | 31`**:
     - `min_n = 3`: `z_max = 6.233`, **selection-corrected `p_max = 0.0006`** (lines 1–30: 40.2% repeated coverage vs lines 31–41: 7.6%).
     - `min_n = 4`: `z_max = 5.576`, **selection-corrected `p_max = 0.0146`** (30.5% vs 3.8%).
   - Not an obverse/reverse artifact: Obverse (1–22) = 39.1%, Reverse body (23–30) stays high (~45%), dropping sharply after line 30.
2. **Tally-Closing Convention Extended to 4 Inscriptions:**
   - Runs of ≥3 identical signs in confirmed `BYBL`: `c` line 15 (`syl9_049`=`E19` × 7, terminal), `e` line 3 (`E19` × 5, terminal), `q` line 2 (`syl9_014`=`G13` × 7), and **`l` line 10 (`syl9_083` × 4)**.
3. **Cross-Inscription Formula Bridge Verified:**
   - `syl9_014 syl9_015 syl9_016 syl9_023` (`G13 G1 A10 E7`) spans Tablet `d` (2× exact 4-gram, 4× 3-gram `G1 A10 E7`) and Stela `a` (1×).
4. **Allograph Merge `A6 + A8 + A8'` (`syl9_035`) Confirmed Distributionally:**
   - `+0.3601` bits/event forward and `+1.0499` bits/event backward.
   - All other `syl9` merges tested (`B8+B9`, `A21+D9`, `A14+A18`, `D6+D7+D8`, `E1+E2+B12`) and `B11+G1` fail distributional validation on `c+d` (`-0.166` to `-0.538` bits/event), cautioning against blind merging.
5. **Spectral Bipartiteness (`λ_min = -0.4862`):** Rules out a vowel-consonant alphabet (`λ_min ≈ -0.8..-0.95`), consistent with a syllabary/abjad.

## Key Negative / Falsified Findings
1. **Round 6 HMM Gain Fails Strict Held-Out Generalization:** On the 12 unseen Dunand artifacts (423 tokens, 48 `UNK`), a properly smoothed Unigram (`α=2.0`, `6.2779` bits) outperforms Bigram (`7.0611`) and all HMMs (`HMM_2: 6.578`, `HMM_3: 6.520`, `HMM_4: 6.441`, `HMM_6: 6.323`).
2. **Unsupervised Segmentation vs Real Dividers (`syl9_001`) = Null at Current Sparsity:** All 4 unsupervised segmenters score near chance (`Neg_PMI AUC=0.474`, `Branching_Entropy AUC=0.522`, `Line_Edge_Prior AUC=0.447`, `MDL p=0.755`). Line edges on `c/d` do NOT correlate with epigraphic word dividers (`r = -0.026..+0.034`, `p > 0.75`), indicating `scriptio continua` wrapping across line breaks. Root cause: with `V ≈ 93` and `N ≈ 900`, mean bigram count is `~0.10` (>88% unseen across artifacts).
3. **Full-Corpus Kober Alternations Under Euler Shuffle = Null (`p = 0.14..1.0`):** Even on all 14 Dunand inscriptions, multi-stem alternation counts do not significantly exceed bigram-preserving Euler shuffles (`suffix_stem3` excess weight `p = 0.139`, top pair `G17/E7` = `syl9_003/syl9_023`).
