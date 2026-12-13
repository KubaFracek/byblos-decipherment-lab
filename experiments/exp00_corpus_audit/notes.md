# Experiment 00: Full Corpus Audit, Reproducibility Verification, and Dunand ↔ OCBI Cross-Alignment

## Objective
1. Verify byte-level integrity (`MANIFEST.sha256`) and exact numerical reproduction of legacy `c`/`d` statistics (`AGENTS.md` §2).
2. Acquire the complete Online Corpus of Byblos Inscriptions (OCBI) from GEAS / Michael Mäder (`elamicon.js`) plus primary reference data (`abjads.org` Dunand text and reconstructed CV Phoenician).
3. Cross-align Dunand (`abjads.org`) and OCBI (Mäder) transcriptions of tablets `c` and `d` token-by-token, auditing every discrepancy, special sign, and word divider.
4. Freeze artifact-level train/dev/test splits before running new models.

## Key Results

### 1. Reproducibility & Integrity
- `MANIFEST.sha256`: **54/54 files verified**.
- Legacy `c`/`d` assertions: **100% reproduced** (`c`: 15 lines, 217 unmasked, H=5.160485, IC=0.031618; `d`: 41 lines, 459 unmasked, H=5.511482, IC=0.025887; 77 combined types, 42 shared; within-line repeat pairs on `d`: `(217, 60, 20, 4, 2)`).

### 2. Complete Corpus Acquisition (OCBI)
- Extracted **43 inscription records** from GEAS `elamicon.js` (`sha256=cde1cabe09284eca...`):
  - **14 canonical Dunand (1945 + 1978) inscriptions** (`a`–`n`, with `f` split by verso/recto): **1,108 non-divider legible phonographic tokens** (1,129 including dividers) across 93 phonetic `syl9` groups + 1 word divider group (`syl9_001`).
  - **Additional GEAS `BYBL` inscriptions** (`o`, `p`, `q`, `r`, `s`): bring confirmed `BYBL` total to ~1,196 non-divider tokens.
  - **14 tentative `BYBL?` fragments** (`t`–`d'`): kept strictly separated from canonical Dunand and confirmed `BYBL` tiers.
- **Held-out artifact coverage:** The `syl9` sign inventory attested in `c+d` covers **84.6% (401/474)** of all legible tokens in the 12 previously unused Dunand 1945/1978 artifacts (`a`: 85.1%, `b`: 79.1%, `f`: 87.5–93.8%, `g`: 94.7%, `i`: 78.4%, `k`: 82.8%, `l`: 89.5%, `n`: 94.4%).

### 3. Critical Epigraphic Audit Findings
1. **Word Divider Identified (`syl9_001`):** `syl9_001` (`U+E402`, `U+E404`, `U+E498`) occurs **0 times in `c`/`d`**, **4 times in Spatula `b` on lines [1, 2, 3, 6]** (exact match to Vita & Zamora 2018: *"Four dividers of sign sequences on lines 1, 2, 3 and 6"*), **13 times in Spatula `i`**, **1× in `j`**, **1× in `k` (line 4, pos 5)**, **2× in `m` (lines 1–2)**, and **1× in `q`**. It is now explicitly flagged as `is_word_divider=True` in `src/ocbi_corpus.py`, giving us **22 epigraphic word boundaries** as an independent segmentation gold standard!
2. **Audit of `A5555` (`d10:8`):** OCBI marks `d10:8` as `DAMAGED` (`x`), confirming `A5555` in `abjads.org` is a transcription error/placeholder rather than a valid sign.
3. **Audit of `A3/A4/A9` vs `B11/G1`:** Mäder's paleographic grouping `syl9` merges `A3 + A4 + A9` into a single sign group (`syl9_002`), and merges `A8 + A8' + A6` (`syl9_035`), `B8 + B9` (`syl9_005`), `A21 + D9` (`syl9_013`), `A14 + A18` (`syl9_047`), and `D6 + D7 + D8` (`syl9_057`). Crucially, it keeps **`B11` (`syl9_038`) and `G1` (`syl9_015`) strictly separate**, corroborating Round 5's negative distributional allograph test.
4. **Audit of Tablet `c` line 15 (`b-šnt 7` hypothesis):** Where Dunand (`abjads.org`) reads `D3 E14 E8 G17 ?9 ?10 E19×7`, OCBI reads `x x x x x E14 E8 x a a E19×7`. Thus Mäder does NOT treat `D3` (`b`) or `G17` (`t`) as legible on `c15`, severely weakening any hard reliance on the `b-šnt 7` reading pending primary photographic inspection.
5. **Line-length discrepancies (`c15`, `d8, 21, 27, 30, 33, 34, 36`):** All 7 mismatches on `d` reflect damaged edge signs (`x`) recorded in OCBI at line margins where `abjads.org` omitted a slot (plus `d33` where OCBI has 10 vs 11 signs). Both Dunand and OCBI versions are preserved cleanly without overwriting originals.

### 4. Frozen Artifact Splits (`data/processed/splits.json`)
- **Explored bronze tablets (NOT blind):** `c`, `d`
- **Primary held-out canonical test suite (Dunand 1945/1978, never used for key optimization):** `a, b, e, f (verso/recto), g, h, i, j, k, l, m, n`
- **Secondary GEAS `BYBL` extra artifacts:** `o, p, q, r, s`
- **Excluded from primary inference (`BYBL?`):** `t`–`d'`
