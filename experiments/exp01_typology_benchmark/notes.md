# Experiment 01: Scale-Matched Script Typology Fingerprinting & Calibrated Decipherment Benchmark (Stage B)

## Hypotheses Tested
- **H1 (Pure Abjad, 22–30 signs):** Falsified at both N=440 and N=1,080 (`V=93`, `β=0.417`, `H1=5.82` vs abjads `V=21–29`, `β=0.06–0.12`, `H1=4.00–4.46`).
- **H2 (Inflated Abjad = 22 consonants × 3 random or positional allographs):** Falsified at N=1,080. Random 3× allographs saturate (`β=0.174`, `hapax=2.9%`) and lose sequential dependency (`MI_corr=0.221` vs Byblos `0.390`). Positional 3× allographs also saturate (`β=0.210`, `hapax=4.9%`) while producing excessive artificial `MI_corr=1.038`.
- **H3 (Open CV / C(V) Syllabary or Mixed Logosyllabary, ~95–120 signs):** **Strongly supported.** Byblos (`V(1080)=93`, `β=0.417`, `H1=5.82`, `IC=0.0219`, `hapax=17.2%`, `MI_corr=0.390`) sits right in the syllabic/logosyllabic regime between Linear B CV (`MI_corr=0.380`) and Haelewyck's 110-sign Phoenician C(V) syllabary (`V(1080)=101.6`, `β=0.363`, `H1=5.59`, `hapax=25.6%`).
- **H5 (Random Zipf-70 Null):** Decisively falsified (`MI_corr=-0.009`, `Rep3+=0.52` vs Byblos `MI_corr=+0.390..0.435`, `Rep3+=14.64..16.43`).

## Epigraphic Word-Length Finding (`syl9_001` Dividers)
- Across 23 unbroken word segments bounded by epigraphic dividers `syl9_001` (`b, i, j, k, m, q`), word length is **mean = 3.26 ± 1.36 signs, median = 3.0, range 1–6** (`hist = [2, 6, 5, 5, 4, 1, 0, 0]`).
- This lies directly between Northwest Semitic abjads (2.81–2.97) and Linear B CV syllabary (3.54), and crucially includes 1-sign tokens (absent in Linear B, common in Semitic particles or logosyllabic systems).

## Critical Stage B Calibration Finding (Exposes Fatal Flaw in Unconstrained Many-to-1 SA/GA)
- At exact Byblos tablet sizes (`N_train=450, N_test=215`):
  - **Random Zipf-65 noise** decoded many-to-1 into 22 Phoenician consonants achieves **`test_z = +6.18`** (`test_score = -3.8372`) over random key permutations — beating even **True Phoenician CV Syllabary (`-4.0993`, `test_z = +5.28`)**!
  - True Phoenician CV Syllabary (`V=86`) decoded many-to-1 into 22 consonants achieves only **5.1% consonant accuracy** (random chance = 4.5%!).
  - Even 1-to-1 `V=22` Phoenician abjad at `N=450` recovers only **30.9% token accuracy** via bigram SA, and Middle Egyptian (`V=23`) achieves a higher raw log-likelihood on Phoenician (`-3.4526`) than true Phoenician (`-3.5224`) solely due to lower unigram entropy!
- **Methodological Consequence for Stage E:** Unconstrained many-to-1 n-gram optimization and raw cross-language log-likelihood comparisons are provably uncalibrated at `N=450`. Stage E MUST use:
  1. Entropy-normalized / MI-transfer metrics (`ΔH = H_mapped_unigram - H_mapped_LM`) and frequency-matched / capacity-constrained (Sinkhorn / Optimal Transport / fixed-marginal) mappings.
  2. Full-corpus (1,100+ tokens) joint training with strict held-out artifact evaluation (`a, b, f, g, i, k, l, n`).
  3. Phonotactic + morphological + cognate/word-level constraints rather than raw character bigrams alone.

## Artifacts
- `typology_fingerprint.png`: 3-panel visual comparison of inventory growth, bias-corrected MI, and epigraphic word lengths.
- `metrics.json`, `config.json`: full numerical tables and benchmark results.
