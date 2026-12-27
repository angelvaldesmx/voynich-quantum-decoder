# A Possible Reading of the Voynich, and the Test That Put It in Doubt

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25678358.svg)](https://doi.org/10.5281/zenodo.25678358)
[![GitHub stars](https://img.shields.io/github/stars/angelvaldesmx/voynich-quantum-decoder?style=social)](https://github.com/angelvaldesmx/voynich-quantum-decoder/stargazers)
[![GitHub forks](https://img.shields.io/github/forks/angelvaldesmx/voynich-quantum-decoder?style=social)](https://github.com/angelvaldesmx/voynich-quantum-decoder/forks)
[![GitHub issues](https://img.shields.io/github/issues/angelvaldesmx/voynich-quantum-decoder)](https://github.com/angelvaldesmx/voynich-quantum-decoder/issues)
[![License: CC BY 4.0 / MIT](https://img.shields.io/badge/license-CC%20BY%204.0%20%2F%20MIT-blue.svg)](LICENSE.md)
[![Zenodo](https://img.shields.io/badge/Zenodo-227--page%20codex%20PDF-orange)](https://zenodo.org/records/25678358)


**Author:** Angel Valdes (`@angelvaldesmx`)  
**Website:** [angelvaldesmx.qzz.io](https://angelvaldesmx.qzz.io)  
**Original record:** [DOI 10.5281/zenodo.23934095](https://doi.org/10.5281/zenodo.23934095) (version 1, 2026-11-04)  
**DOI of this edition:** `10.5281/zenodo.25678358` (reserved on Zenodo before publishing and injected here, in the paper, and in the citation)  
**Repository:** [github.com/angelvaldesmx/voynich-quantum-decoder](https://github.com/angelvaldesmx/voynich-quantum-decoder)  
**This edition:** corrected, December 2026. **This is not a demonstrated translation of the Voynich Manuscript.**  
**License:** CC BY 4.0 (texts and data) / MIT (code)

[Versión en español](README_ES.md)

---

## What this is, without makeup

I built a system that reads the Voynich Manuscript (Beinecke MS 408) folio by folio and produces a complete reading in Spanish and English: a **227-page facsimile edition** with the Yale plate on one side and the proposed reading on the other, over **4,130 mapped lines / 207 folios**.

The system scored **99.97% internal coherence** (29,538 of 29,548 tokens resolved). It looked like a solution.

Then I did what almost nobody does with their own "solution": I tested it against controls. **That is where its specificity collapsed.** With the same resolver applied to both corpora, Voynich scored **56.70% per line** and a synthetic control scored **71.07%**. The control came out on top.

So I am publishing the complete file: the hypothesis, the full reading, the code, the data, and the test that put it in doubt. Anyone can open it and judge.

## What is withdrawn and what remains

**Withdrawn** is the version 1 claim: that the Voynich had been demonstrably translated as a Galenic pharmacopoeia manual, and that coverage, the quantum classifier, the Monte Carlo test, or entropy demonstrated it.

**What remains:**

- A deterministic, reproducible engine (no generative models) that assigns Galenic glosses to Voynich lines: an EVA→Currier transpiler, an N-ary morphological deconstructor, and a hand-built lexicon.
- A complete 227-page facsimile edition, line by line, so the proposed reading can be checked against every plate.
- An **unvalidated** Galenic hypothesis: a documented possibility, not a proven translation.
- A replicable case of how a system can produce apparent meaning across thousands of lines without that proving it deciphered anything.

## The numbers, corrected

All re-run on 2026-11-06. Full detail in [`docs/CORRECTIONS_V2_EN.md`](docs/CORRECTIONS_V2_EN.md) and [`docs/corrected_numbers.json`](docs/corrected_numbers.json).

| v1 claim | Corrected value |
|---|---|
| Quantum classifier 97.00% / 95.00% | Illustration **94.50% (±7.40%)**, Currier dialect A/B **91.75% (±8.33%)**, p = 0.0099 |
| Coverage >99.9% over 5,133 lines / 227 folios | **99.97%** (29,538/29,548 tokens) over **4,130 mapped lines / 207 folios** |
| Synthetic control <5%, gap >+94 points | Symmetric test: Voynich **56.70%** vs control **71.07%** per line (gap **−14.37**). Another run: 55.8% vs 59.2%. **No specificity** |
| Entropy ratio 0.86, "isomorphic conservation" | EVA 10.005 bits, ES 5.628, EN 5.583, ratio **0.56**. The reading uses **140 distinct words** against 5,949 in EVA: vocabulary collapse |
| Monte Carlo Z > +3.5σ, p < 0.001 | Sample-sensitive: Z = +7.29, p = 0.001 (CSV) vs Z = +1.41, p = 0.095 (raw voyEVA) |

### Why coverage does not prove translation

The same engine that scores 99.97% on Voynich scores **100%** with each line's words shuffled, **99.84%** on random EVA-like strings, and **100%** on an English sentence. Coverage measures that almost any string contains a known lexicon fragment, not that the assigned gloss is correct. It is also order-independent: it cannot prove syntax.

The original synthetic-control test (cell 37) was **asymmetric**: Voynich was scored with the full resolver while the control was only checked as raw words against the lexicon. That is why it scored 0% by construction. Cell 37b fixes this with a single scorer for all corpora, and the result is the one in the table.

### The blind folio test

Predicting a folio's section from text alone, without seeing the image (leave-one-out, cell 38b):

- On the full CSV (207 folios, 6 sections): semantic features **63.29%** vs majority baseline 56.04%. A weak signal.
- On a 40-folio, 2-section sample: semantic 92.50% vs majority 65%, but **Currier dialect alone already scores 87.50%**. Semantics add 5 points (2 folios out of 40), and the sample is the same one used to calibrate the classifier. Not independent evidence.

### What reading the full edition shows

The reading is consistent in register: everything sounds like an alchemical-pharmaceutical recipe book, never leaving that semantic field. That uniformity produced the 99.97%.

But a real text would change vocabulary between a plant, a zodiac wheel, and a bathing tub. This one never changes: no action verbs ("boil", "add", "take"), no illnesses, no plant names, and the astronomical section never mentions moon or stars. It is a pharmaceutical dictionary applied with total discipline. That discipline is both its apparent strength and its limit.

## Contents

```text
├── README.md / README_ES.md          # This file (EN / ES)
├── requirements.txt
├── generate_release.py               # Builds the books and packages the release
├── notebooks/
│   ├── VOYNICH_CODICE_COMPLETO_FACSIMILAR_YALE_V9.pdf   # Facsimile edition, 227 pages — archived on Zenodo (DOI above), not in this repo
│   └── VOYNICH_QUANTUM_DECODER_PRODUCTION_v3.ipynb      # Original v3 notebook
├── data/
│   ├── voyEVA.txt / C-D_ivtff_0d.txt                    # EVA and Currier corpora
│   ├── VOYNICH_MASTER_LABORATORY_RECIPES.csv            # 4,130 lines EVA/ES/EN
│   └── VOYNICH_MASTER_LABORATORY_RECIPES_V2_CORREGIDO.csv
├── docs/
│   ├── VOYNICH_PAPER_ANGEL_VALDES.md / .pdf             # Corrected paper (ES)
│   ├── VOYNICH_PAPER_ANGEL_VALDES_EN.md / .pdf          # Corrected paper (EN)
│   ├── CORRECCIONES_V2.md / CORRECTIONS_V2_EN.md        # Full correction
│   ├── corrected_numbers.json
│   ├── VOYNICH_LIBRO_COMPLETO_5133_LINEAS_ES_EN.txt     # Full reading as text
│   └── VOYNICH_RECETARIO_CON_IMAGENES.md
└── celdas/
    ├── celda37b_prueba_simetrica_v8.py     # Symmetric control test
    ├── celda38b_prueba_ciega_folio.py      # Blind folio test
    └── celda45b_correccion.py              # Packaging with computed coverage
```

## Reproduce

```bash
python3 -m venv quantum_env && source quantum_env/bin/activate
pip install -r requirements.txt
jupyter nbconvert --to notebook --execute --inplace notebooks/VOYNICH_QUANTUM_DECODER_PRODUCTION_v3.ipynb
python3 generate_release.py
```

The correction cells (`celdas/`) run on the master CSV and reproduce the numbers in the table.

## Cite

> Valdes, A. (2026). *A Possible Reading of the Voynich, and the Test That Put It in Doubt* (corrected edition). Zenodo. https://doi.org/10.5281/zenodo.25678358

If you cite the proposed reading, cite the correction too. Version 1 remains on Zenodo as the historical record; this edition corrects it, it does not hide it.
