# Experiment 03 (Stage D): Paleographic Prior Matrix & Independent Held-Out Validation of Competing Keys

## Objective
1. Construct a traceable `syl9 × phonetic_value` prior matrix (`data/processed/paleographic_prior_matrix.json`) cross-linking Dunand IDs, Mäder's `syl9` groups, Colless (full CV and consonantal), Cartwright, Baalat/Gebal anchors, Hoch (1990), Morenz (2011), and Mäder's embedded hints (`elamicon.js`).
2. Evaluate ALL competing keys on **12 previously unseen Dunand 1945/1978 artifacts** (`a, b, e, f, g, h, i, j, k, l, m, n`) across **5 ancient languages** (Phoenician, Ugaritic, Hebrew, Hurrian, Middle Egyptian) using BOTH raw composite n-gram log-likelihood AND **entropy-normalized sequential MI-transfer (`SeqGain = mean(lp2) - mean(lp1)`)** + **reversal controls**.
3. Run **Test D2 (Zero-Segmentation Epigraphic Word-Divider Whole-Word Matching)** on the 21 carved words bounded by `syl9_001` in `b, i, j, k, m, q`.
4. Run **Test D3 (Colless Full CV Syllabic Validation)** against Haelewyck's reconstructed CV Phoenician (`reconstructed-syllabic-phoenician.txt`).

## Definitive Falsification Results
1. **Colless's Decipherment Is Falsified on Unseen Artifacts, Reversal Controls, and Full CV Syllables:**
   - On `HeldOut_12_Dunand` (`a..n` excluding `c, d`):
     - Phoenician `SeqGain = -0.5248` (`z_sq = -0.49`, `p_sq = 0.675`) — **WORSE than random permutations AND worse than reversed text (`RevSq = -0.3828`, `RevC = -4.8132` vs Fwd `-4.8213`)**.
     - Ugaritic: **Reversed (`-4.3840`) beats Forward (`-4.5809`) by +0.20 bits** (`RevSq = -0.0561` vs Fwd `-0.2311`).
     - Hurrian & Middle Egyptian: **Reversed beats Forward in both.**
   - **Full CV Test (Test D3 vs Haelewyck CV Phoenician):**
     - `Explored_c+d`: `p_bi = 0.286`, `p_seq = 0.811` (`obs_seq = -0.304` vs null `-0.074`).
     - `HeldOut_Dunand_12`: `obs_bi = -7.643` worse than null `-7.583` (`p_bi = 0.752`), **`p_seq = 0.981` (bottom 2% of random permutations!)**.
   - **Epigraphic Word-Divider Test (Test D2):** Across 11 fully mapped carved words in `b, i`, Colless matches `5/11` in combined NWS (`p = 0.176`), tied identically with reversed text (`rev = 5/11`), and matches **0/4** of the 4–5-sign carved words (`kybs`, `ḥ'mtt`, `rḥbk`, `mkṭw`).
   - **Diagnosis:** Colless's high raw composite score (`z = +5.28` on `c+d`, `+2.97` on held-out) is driven by **direction-invariant unigram frequency alignment** (mapping frequent signs to frequent consonants `m, t, b, n, l`) + overfitting to `c`/`d`, NOT genuine phonetic recovery.
2. **Cartwright, Baalat Anchors, Hoch, Morenz, and Mäder Hints Also Fail Held-Out Sequential Gain:**
   - None of the competing systems achieves `p_seq < 0.05` on `HeldOut_12_Dunand` (`p_sq = 0.083..0.964` across all keys and languages).
   - Notably, adding Hoch, Morenz, or Mäder hints to Colless does NOT rescue held-out sequential prediction (`p_sq = 0.458..0.655` on Phoenician).
