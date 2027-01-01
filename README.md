# Byblos

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25842345.svg)](https://doi.org/10.5281/zenodo.25842345)

![Byblos · Lebanon · Ancient Scripts lab 01](assets/collection.png)

[All five labs](https://github.com/KubaFracek/ancient-scripts-decipherment-lab) · [Illustrated guide](assets/byblos_script_primer_plates.png) · [Research report](REPORT.md) · [Raport po polsku](REPORT_PL.md) · [Run locally](#run-locally)

## Where does the pattern of signs change on tablet d?

A four-sign group occurs four times on the reverse of bronze tablet *d*. After line 30 the mix of signs changes. Compare the last eleven lines with tablet *c* and see why a boundary is easier to identify than its meaning.

**43 corpus records** · [Study notes](experiments/exp06_tablet_d_deep_structure/notes.md) · [Study files](experiments/exp06_tablet_d_deep_structure/) · [Experiments](experiments/) · [Cite this lab](CITATION.cff)

## What the evidence shows

The [line-by-line study](experiments/exp06_tablet_d_deep_structure/notes.md) divides the 41 lines into three sections. The [distribution test](experiments/exp02_structural_full_corpus/notes.md) places a boundary between lines 30 and 31. The terms *refrain* and *closing section* describe the layout. A translation of a complete sentence remains open.

The full catalogue includes fragments and records of different status. The comparison in EXP06 uses 18 confirmed inscriptions. See the [corpus audit](experiments/exp00_corpus_audit/notes.md) and [artifact split](data/processed/splits.json) before comparing counts.

## Illustrated guide

[![Byblos sign forms and examples](assets/byblos_script_primer_plates.png)](assets/byblos_script_primer_plates.png)

<details>
<summary>Explore the glyph atlas</summary>

![Byblos sign groups and candidate correspondences](assets/byblos_glyph_atlas_discoveries.png)

</details>

<details>
<summary>Experiment figures</summary>

- [Byblos Script Typology Fingerprint](experiments/exp01_typology_benchmark/typology_fingerprint.png)
- [Bronze Tablet d Changepoint 30|31](experiments/exp02_structural_full_corpus/tablet_d_changepoint.png)
- [Calibrated Multi-Language Decipherment Benchmark](experiments/exp04_hybrid_multilang_decipherment/multilang_decipherment_benchmark.png)
- [Information-Theoretic Phase Transition and OCP](experiments/exp05_factorized_cv_limits_and_tablet_d_grammar/phase_transition_and_ocp.png)
- [Bronze Tablet d Structural Architecture and Corpus Network](experiments/exp06_tablet_d_deep_structure/tablet_d_structural_architecture.png)
- [Logosyllabic Diagnostic and Context Asymmetry](experiments/exp07_onomastic_csp_and_logosyllabic/logosyllabic_and_asymmetry_diagnostic.png)

</details>

<details>
<summary>Eight studies, from corpus to interpretation</summary>

- [EXP00 · Corpus and transcription](experiments/exp00_corpus_audit/notes.md)
- [EXP01 · Script comparisons](experiments/exp01_typology_benchmark/notes.md)
- [EXP02 · Changes in sign distribution](experiments/exp02_structural_full_corpus/notes.md)
- [EXP03 · Proposed readings](experiments/exp03_paleography_and_keys/notes.md)
- [EXP04 · Language comparisons](experiments/exp04_hybrid_multilang_decipherment/notes.md)
- [EXP05 · Model limits and tablet structure](experiments/exp05_factorized_cv_limits_and_tablet_d_grammar/notes.md)
- [EXP06 · Cross-inscription patterns](experiments/exp06_tablet_d_deep_structure/notes.md)
- [EXP07 · Rare signs and context](experiments/exp07_onomastic_csp_and_logosyllabic/notes.md)

</details>

## Run locally

Use Python 3.11 or later in a fresh virtual environment. Install the [dependencies](requirements.txt) and run the commands from the repository root. Some scripts regenerate tracked outputs, so use a separate clone for comparisons.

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

<details>
<summary>Earlier scripts for tablets c and d</summary>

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

</details>

<details>
<summary>Review the corpus with an agent</summary>

1. Give your agent read access to [this GitHub repository](https://github.com/KubaFracek/byblos-decipherment-lab) or open a local clone in its workspace.
2. Ask it to read [AGENTS.md](AGENTS.md). If your tool cannot open files, attach the instructions and the files needed for the task.
3. Try this read-only prompt.

```text
For KubaFracek/byblos-decipherment-lab, read AGENTS.md and limit this task to review only.
Read the exp00 corpus audit notes and metrics. Explain how the artifact split works using data/processed/splits.json. Cite file paths and flag any discrepancies. Make no changes.
```

</details>

---

[Ancient Scripts](https://github.com/KubaFracek/ancient-scripts-decipherment-lab) · [Jakub Frąckiewicz](https://github.com/KubaFracek/KubaFracek) · [Credits](NOTICE) · [Licence](LICENSE) · [Citation](CITATION.cff) · [Contribute](CONTRIBUTING.md)
