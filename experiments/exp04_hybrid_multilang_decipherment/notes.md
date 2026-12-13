# Experiment 04 (Stage E1): Calibrated Hybrid Multi-Language Decipherment Benchmark

## Objective
Fix the uncalibrated many-to-1 overfitting trap exposed in Experiment 01 (where random Zipf-65 noise scored `z = +6.18` on held-out test text) by designing a **KL-regularized Pure Sequential PMI-Transfer Solver** (`J(m) = mean_PMI(m) - 1.5 * KL(p_mapped || p_target)`), calibrating it on blind synthetic ciphertexts matched to Byblos (`N_tr = 648, N_ho = 392`) and shuffled negative controls, and running a level-playing-field decipherment test across **6 target writing/language systems** with strict `c+d → 12 unseen Dunand artifacts` holdout, reversal controls, multi-restart key stability checks, and soft paleographic prior ablation.

## Key Verified Results
1. **Solver Calibration Passes Both Positive & Negative Controls:**
   - **Positive Control — True Phoenician Abjad (`V=22`):** **80.16% exact token decipherment accuracy**, `ho_seq = -0.0166` vs reversed `-0.3772` (`+0.36` bits forward advantage), **`z = +2.79, p = 0.0020`**!
   - **Negative Controls — Shuffled Byblos (`vs PhAbjad` and `vs PhCV`):** `z = +0.70 (p = 0.243)` and `z = -3.61 (p = 1.000)` — **ZERO false positives**, completely eliminating the Round 3–6 SA artifact.
   - **Critical CV Syllabary Identifiability Discovery:** On **ground-truth enciphered Linear B CV (`V=60`)** and **ground-truth enciphered Phoenician CV** at exact Byblos corpus size (`N_tr = 648`), unfactored bijection decoding collapses to **2.48% and 9.43% token accuracy** (`z = -1.72` and `-1.27`, `restart_agree = 2–7%`) because `582` training bigrams leave >87% of a `67×67` transition matrix unobserved.
2. **Real Byblos Multi-Language Results (`c+d → 12 Unseen Dunand Artifacts`):**
   - **NO target system achieves statistical significance (`p < 0.05`) or multi-restart key convergence (`agree = 2.1%–6.9%`):**
     - `Phoenician_Abjad_22`: `z = +0.38, p = 0.354`, `agree = 4.2%` (decisively ruling out a clean 22-letter Phoenician abjad, since true Phoenician abjad achieves 80.2% accuracy & `p = 0.002` under this exact solver).
     - `Ugaritic_Uncoll_30`: `z = +1.48, p = 0.061` (`fwd - rev = +0.045`), `agree = 6.4%` (non-significant, especially after 6-way multiple testing `p_bonf = 0.365`).
     - `Middle_Egyptian_23`: `z = +1.53, p = 0.066` (`fwd - rev = +0.148`), `agree = 6.5%` (non-significant, `p_bonf = 0.395`).
     - `Hurrian_CUC_30`: `z = -0.20, p = 0.595` (`fwd - rev = -0.017`).
     - `Phoenician_CV_Syl` & `LinearB_Greek_CV`: `z = -0.95` & `-1.22` (`agree = 2.1%–3.1%`), behaving identically to ground-truth CV syllabaries below the identifiability threshold at `N = 648`.
   - **Soft Paleographic Prior Ablation (`A10=n, A12=ʿ, A16=r, D3=b`):** `Phoenician_Abjad+SoftPaleo` yields `z = +1.14 (p = 0.119)`, `Ugaritic+SoftPaleo` yields `z = +0.39 (p = 0.362)` — still non-significant.
