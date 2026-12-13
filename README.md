# BYBLOS Research Lab — Computational, Cryptographic & Epigraphic Investigation of the Byblos Pseudohieroglyphic Script

[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](requirements.txt)
[![Reproducible](https://img.shields.io/badge/seed-deterministic-brightgreen.svg)](data/processed/splits.json)
[![Experiments](https://img.shields.io/badge/experiments-exp00--exp07-orange.svg)](experiments/)
[![License: MIT](https://img.shields.io/badge/code%20license-MIT-lightgrey.svg)](LICENSE)
[![CI](https://github.com/KubaFracek/byblos-decipherment-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/KubaFracek/byblos-decipherment-lab/actions/workflows/ci.yml)
[![Cite this repository](https://img.shields.io/badge/cite-CITATION.cff-9cf.svg)](CITATION.cff)

> **Full scientific research report (Phase I: Rounds 1–6 + Phase II: Experiments `exp00`–`exp07`) is in [`REPORT.md`](REPORT.md).** *(Polish archive: [`REPORT_PL.md`](REPORT_PL.md).)*  
> **Master Research Hub:** **[`ancient-scripts-decipherment-lab`](https://github.com/KubaFracek/ancient-scripts-decipherment-lab)**  
> **Companion decipherment labs:** [`khitan-small-script-decipherment-lab`](https://github.com/KubaFracek/khitan-small-script-decipherment-lab) · [`rongorongo-decipherment-lab`](https://github.com/KubaFracek/rongorongo-decipherment-lab) · [`linear-a-decipherment-lab`](https://github.com/KubaFracek/linear-a-decipherment-lab)

---

## What Does the Byblos Script Look Like? (Visual Primer for General Readers)

Because the **Byblos Pseudo-Hieroglyphic Script** (~1800–1500 BCE, ancient Byblos in modern Lebanon) is not encoded in Unicode, papers usually list cryptic catalog codes like `E6-B5-E8-E7` or `A14-A18-B8-D3-D4-G6`. Every glyph below is rendered directly from Maurice Dunand's (1945) authentic sign forms using ClueSurf's open **MarkByblosScript** typeface (`assets/fonts/MarkByblosScript-Regular.otf`, SIL OFL 1.1) so anyone can immediately see what the bronze tablets and spatulas actually look like:

- **Looks like simplified Egyptian hieroglyphs, works like a Bronze Age syllabary:** Roughly **93–110 signs** (birds, cobras, geometric tools, strokes) engraved on bronze tablets, bronze spatulas, and stone stelae — read right-to-left (`←`), with vertical carved word dividers (`|`) on bronze spatulas separating **3.26-sign words** on average.
- **Real patterns visible to the naked eye:** Below you can literally see the **verbatim 6-sign formula** carved on two separate bronze tablets (`c` and `d`), the **4-sign refrain** repeated 4 times before the sharp `30|31` changepoint on Tablet `d`, and **contextual twin signs (`B11 ↔ G1`)** swapping in the exact same 4-sign bridge across Bronze Tablet `c`, Tablet `d`, and Stone Stela `a`.

### Plate 1 — How the Byblos Script Looks & Real Carved Formulas (`c`, `d`, `a`, Spatulas `i`, `k`, `b`)
![How the Byblos Pseudo-Hieroglyphic Script Looks & Works](assets/byblos_script_primer_plates.png)

### Plate 2 — Visual Glyph Atlas of Core Syllabograms, Affixes, Logograms & Contextual Twins (`exp01`–`exp07`)
![Visual Glyph Atlas of Byblos Core Syllabograms, Affixes & Twins](assets/byblos_glyph_atlas_discoveries.png)

---

## Current Progress: What We Know, What Is Ruled Out & What Remains Open

**Honest status update:** **We have NOT translated any full sentence of the Byblos bronze tablets yet** — and this project proves *why* mathematically. Instead of producing speculative readings, we audited the entire surviving corpus (**43 artifacts / 1,196 confirmed signs from OCBI/GEAS**), benchmarked against **6 ancient languages/scripts**, and ran **8 reproducible experiments (`exp00`–`exp07`)** with strict blind validation on **12 previously untouched inscriptions**.

| Research Question | Status | Verified Conclusion |
|---|---|---|
| **What kind of writing system is Byblos?** | **SOLVED (Typology)** | **Not an abjad** (not even an allograph-inflated abjad). It is a **~93–110-sign CV / C(V) syllabary** with a **35-sign core phonetic kernel (76% of all text)**, a logosyllabic/numeral tail (`27.6%` single-artifact signs vs `8.5%` in pure Linear B), and a confirmed carved word divider (`syl9_001`) on bronze spatulas (`mean word length = 3.26 ± 1.36`). |
| **Do existing proposed keys (Colless, Cartwright, Baalat anchors, plus partial paleographic mappings from Hoch/Morenz) generalize statistically?** | **NOT SUPPORTED IN BLIND TEST** | **None generalize with statistical significance on the 12 blind held-out artifacts.** Under our reconstructed key from Brian Colless's proposals, reading the text **backwards (`←`) scores higher than forwards (`→`) in all 4 tested languages**, and the full CV values fall in the **bottom 2% of random permutations (`p = 0.981`)**. *(Note: Hoch and Morenz were evaluated only via partial paleographic anchor sets, not as full decipherments.)* |
| **What do we know about Bronze Tablet `d`'s content & structure?** | **MAPPED (Macro-Structure)** | Confirmed **tripartite layout**: Obverse (`d1–22`, sharing a 6-sign formula with `c08` and a 4-sign bridge with Stela `a`) → Reverse refrain climax (`d23–30`, repeating `E6-B5-E8-E7` 4×) → **Coda / colophon (`d31–41`, changepoint `p = 0.0006`)** whose sign profile **shifts significantly toward Tablet `c` (`p = 0.0422`)**. Also isolated real morphological pairs (`E15-H1` vs `E15-H1-A18-E20`, `G17-E22`), standalone numeral `E19`, and contextual twins (`B11 ↔ G1`, `E19 ↔ syl9_083`). |
| **Can the actual phonetic values be recovered statistically from the current corpus?** | **PROVEN UNDERDETERMINED** | Our calibrated solver breaks a ground-truth **22-letter Phoenician abjad** at Byblos size (**80.2% accuracy at `N = 648`, 99.4% at `N = 2,000`**), yet on ground-truth **Linear B CV** even **`N = 4,800` tokens (>4× the entire Byblos corpus)** only recovers 6–16% exact syllables. Cracking the phonetics will require a **short bilingual** or **4–5× more excavated text**. |

---

This repository documents the complete Phase I + Phase II pipeline covering Bronze Tablets `c` and `d`, the full GEAS/OCBI corpus, and six external ancient-language corpora (Phoenician, uncollapsed Ugaritic, Hurrian, Middle Egyptian, Mycenaean Greek Linear B, and Linear Elamite).

---

## Executive Verdict (TL;DR)

1. **Writing System Typology Resolved (`exp01`, `exp07`):**
   - Byblos is **NOT** a pure abjad, nor an abjad inflated by 3× random or positional allographs (all decisively ruled out against 10 length-matched reference systems).
   - Its joint distributional fingerprint (`V = 93`, Heaps `β = 0.417`, `H1 = 5.820`, `IC = 0.0219`, `Hapax = 17.2%`, bias-corrected `MI_corr = 0.390`, spectral bipartiteness `λ_min = −0.4862`, carved divider-bounded word lengths `3.26 ± 1.36` signs) plus **3.2× higher single-artifact sign concentration than pure Linear B CV (`27.6%` vs `8.5%`)** points to a **~93–110-sign CV / C(V) syllabary with a ~35-sign core phonetic kernel (76.0% of all tokens), a tail of logograms/numerals, and asymmetric affixes/determinatives**, alongside a confirmed epigraphic word divider (`syl9_001`) on bronze spatulas.
2. **Blind Holdout Evaluation of Proposed Phonetic Keys on 12 Unseen Artifacts (`exp03`):**
   - On a frozen blind holdout of **12 previously untouched Dunand 1945/1978 artifacts (`a, b, e, f, g, h, i, j, k, l, m, n`)**, **none** of the published or proposed keys (Colless consonantal, Colless full CV, Cartwright, Baalat/Gebal anchors, Hoch, Morenz, Mäder seal hints) achieves statistically significant sequential prediction (`SeqGain = lp2 − lp1`).
   - **Brian Colless's (1992–2021) decipherment collapses under directionality and CV controls:** on the 12 unseen artifacts, Colless's consonantal key scores **WORSE forward than REVERSED (`←`) in EVERY SINGLE ONE of four tested languages** (Phoenician, Ugaritic, Hurrian, Middle Egyptian); his full CV syllabic values land in the **bottom 2% of random permutations (`p_seq = 0.981`)**; and on 11 fully mapped carved words bounded by `syl9_001`, his key matches `0/4` of the 4–5-sign words (tying reversed text `5/11` vs `5/11` overall).
3. **Empirical Proof of the Information-Theoretic Decipherability Limit (`exp04`–`exp05`):**
   - A calibrated hybrid solver (`PMI − 1.5·KL`, yielding **zero false positives** on shuffled negative controls) breaks a **ground-truth 22-letter Phoenician abjad** with **80.2% token accuracy at `N = 648` (`p = 0.0020`)** and **99.4% at `N = 2,000`**, and in its 8× parameter-reduced **factorized `(C, V)` form** recovers **42.9% consonants of ground-truth Phoenician CV at just `N = 350` (`p = 0.040`)**.
   - On the 12 unseen Byblos artifacts, the exact same solver finds **no statistically significant transfer** across all 6 candidate target languages/scripts (`p = 0.061..0.888`, zero restart convergence: `2.1%–6.9%`).
   - An empirical phase-transition curve on **ground-truth Linear B CV** demonstrates that even at **`N = 4,800` tokens (>4× the ENTIRE surviving Byblos corpus)**, blind statistical decoding recovers only `6–16%` exact CV syllables without bilingual or proper-name anchors. **Full phonetic translation of Tablet `d` is provably underdetermined from the surviving 1,108-token corpus without a bilingual or a 4–5× corpus expansion.**
4. **Verified Macro-Structural Architecture of Bronze Tablet `d` & Cross-Artifact Network (`exp02`, `exp06`, `exp07`):**
   - **Tripartite architecture of Bronze Tablet `d` (`d1–d41`):** Obverse (`d1–22`, carrying the exact 6-sign formula shared with Tablet `c08`: `A14-A18-B8-D3-D4-G6`, and the first occurrence of the `d ↔ a` 4-gram bridge `G13-G1-A10-E7`) → Reverse formulaic climax (`d23–30`, four consecutive-block occurrences of `E6-B5-E8-E7` framing `G4-E8-B3` and the second `d ↔ a` bridge) → **Coda / Colophon (`d31–41`)**, separated by a changepoint surviving full maximum-selection correction (**`z = 6.233, p_max = 0.0006`**) whose sign-frequency profile **shifts significantly toward Bronze Tablet `c` (`cos = 0.779 vs 0.730, p = 0.0422`)**.
   - **Confirmed morphological boundaries, word families & contextual twins:** epigraphically isolated morpheme `G17-E22` (`k:4` ↔ line-finals of `c`), stem + suffix pair `E15-H1` vs `E15-H1-A18-E20` on Spatula `i`, standalone numeral `E19` after a divider in `b:1`, and PPMI-SVD contextual twins **`B11 ↔ G1` (`cos = 0.896`)** and **`E19 ↔ syl9_083` (`cos = 0.790` — both tally numeral signs)**.

---

## Visual Summary of Key Findings

### 1. Script Typology Fingerprint vs 10 Reference Systems (`exp01`)
![Byblos Script Typology Fingerprint](experiments/exp01_typology_benchmark/typology_fingerprint.png)

### 2. Bronze Tablet `d` Changepoint `30 | 31` (`exp02`)
![Bronze Tablet d Changepoint 30|31](experiments/exp02_structural_full_corpus/tablet_d_changepoint.png)

### 3. Calibrated Multi-Language Decipherment Benchmark (`exp04`)
![Calibrated Multi-Language Decipherment Benchmark](experiments/exp04_hybrid_multilang_decipherment/multilang_decipherment_benchmark.png)

### 4. Empirical Information-Theoretic Phase Transition (Abjad vs CV) & Key-Free OCP (`exp05`)
![Information-Theoretic Phase Transition and OCP](experiments/exp05_factorized_cv_limits_and_tablet_d_grammar/phase_transition_and_ocp.png)

### 5. Tripartite Architecture of Bronze Tablet `d` & Cross-Artifact Similarity Matrix (`exp06`)
![Bronze Tablet d Structural Architecture and Corpus Network](experiments/exp06_tablet_d_deep_structure/tablet_d_structural_architecture.png)

### 6. Logosyllabic Diagnostic & Directional Context Asymmetry (`exp07`)
![Logosyllabic Diagnostic and Context Asymmetry](experiments/exp07_onomastic_csp_and_logosyllabic/logosyllabic_and_asymmetry_diagnostic.png)

---

## Experiment Index (`experiments/`)

| Experiment | Scope | Verified Result | Notes |
|---|---|---|---|
| `exp00_corpus_audit` | `c`/`d` audit, full OCBI/GEAS acquisition, `syl9_001` word divider, frozen `c+d → 12` split | 43 records, 1,108 Dunand `a–n` tokens, 22 dividers, `A5555` = `DAMAGED` | [`notes.md`](experiments/exp00_corpus_audit/notes.md) |
| `exp01_typology_benchmark` | Typological fingerprinting against 6 ancient corpora + SA calibration audit | Abjad & allograph-abjad ruled out; CV/C(V) syllabary supported; exposed `z = +6.18` noise bug | [`notes.md`](experiments/exp01_typology_benchmark/notes.md) |
| `exp02_structural_full_corpus` | Full-corpus phonetics-free structure: changepoint `30|31`, tallies, allographs, HMM, segmentation, Kober | `30|31` confirmed (`p_max = 0.0006`); new `l10` (`syl9_083×4`); HMM & segmenters = null | [`notes.md`](experiments/exp02_structural_full_corpus/notes.md) |
| `exp03_paleography_and_keys` | Paleographic prior matrix + blind test of Colless (C & CV), Cartwright, Baalat, Hoch/Morenz anchors | No proposed key generalizes on 12 unseen artifacts (Colless: rev > fwd in 4 langs; CV `p = 0.981`) | [`notes.md`](experiments/exp03_paleography_and_keys/notes.md) |
| `exp04_hybrid_multilang_decipherment` | Calibrated `PMI − 1.5·KL` solver across 6 target systems + pos/neg controls + paleographic ablation | True Ph. Abjad: 80.2% (`p = 0.002`); noise: 0 FP; Byblos: no significant signal (`p ≥ 0.061`) | [`notes.md`](experiments/exp04_hybrid_multilang_decipherment/notes.md) |
| `exp05_factorized_cv_limits_and_tablet_d_grammar` | Factorized `(C, V)` model, phase-transition curve `N = 200..4800`, key-free OCP `R_self` | True Ph. CV `(C,V)`: 42.9% C at `N=350` (`p=0.04`); Linear B <16% even at `N=4800`; `d` OCP `0.471` | [`notes.md`](experiments/exp05_factorized_cv_limits_and_tablet_d_grammar/notes.md) |
| `exp06_tablet_d_deep_structure` | Complete 41-line architecture of Tablet `d`, cross-artifact formula catalog, register clustering | Tripartite `d`; `d_coda ↔ c` shift (`p = 0.0422`); epigraphic morpheme `G17-E22` (`k:4` ↔ `c`) | [`notes.md`](experiments/exp06_tablet_d_deep_structure/notes.md) |
| `exp07_onomastic_csp_and_logosyllabic` | Non-bigram attacks: CSP on 25 carved words, `BYBL?` seal triage, logosyllabic diagnostic, PPMI-SVD | 35-sign core (76%), `27.6%` 1-doc signs, `E15-H1(+A18-E20)`, `B11↔G1`, `E19↔syl9_083`, leak audit | [`notes.md`](experiments/exp07_onomastic_csp_and_logosyllabic/notes.md) |

---

## Repository Layout

- `REPORT.md` — full English scientific report (Phase I: Rounds 1–6 + Phase II: Experiments `exp00`–`exp07`).
- `REPORT_PL.md` — archived Polish report.
- `experiments/exp00_*` – `exp07_*` — deterministic scripts (`run.py`), configs (`config.json`), outputs (`metrics.json`), notes (`notes.md`), and high-res PNG plots.
- `assets/` — Authentic Dunand (1945) SIL OFL font (`MarkByblosScript-Regular.otf` + `mapping.json`) and rendered layperson visual primer & discovery glyph atlas PNGs (`byblos_script_primer_plates.png`, `byblos_glyph_atlas_discoveries.png`).
- `src/` — corpus loaders (`ocbi_corpus.py`, `comparanda.py`), visual plate renderer (`render_visual_guides.py`), and portable Phase I scripts.
- `data/` — raw transcriptions, frozen external OCBI + 6 comparative corpora (`data/external/`), and processed datasets (`data/processed/`).
- `original/` and `legacy_archives/` — untouched Phase I artifacts (checksum-verified via `MANIFEST.sha256`).

---

## Reproducibility (Python 3.11+)

```bash
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate
python -m pip install -r requirements.txt

# Run all Phase II experiments deterministically from repo root:
python experiments/exp00_corpus_audit/run.py
python experiments/exp01_typology_benchmark/run.py
python experiments/exp02_structural_full_corpus/run.py
python experiments/exp03_paleography_and_keys/run.py
python experiments/exp04_hybrid_multilang_decipherment/run.py
python experiments/exp05_factorized_cv_limits_and_tablet_d_grammar/run.py
python experiments/exp06_tablet_d_deep_structure/run.py
python experiments/exp07_onomastic_csp_and_logosyllabic/run.py
python experiments/exp07_onomastic_csp_and_logosyllabic/verify_leakfree_svd.py
python src/render_visual_guides.py
```

### Legacy Phase I Scripts (Rounds 1–6)
```bash
cd src
python byblos_analysis.py
python byblos_extra.py
python byblos_round3.py
python byblos_language_test.py
python byblos_anchor_validation.py
python byblos_constrained.py
python byblos_round4.py
python byblos_round4_compare.py
python byblos_round4_holdout.py
python byblos_round5.py
python byblos_round6.py
python byblos_round6_extra.py
```
