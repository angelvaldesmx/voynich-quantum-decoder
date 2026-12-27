# Corrections for version 2 — Zenodo 23934095

**Record:** 10.5281/zenodo.23934095
**Version 1:** 2026-11-04
**Version 2 (this package):** 2026-11-06, prepared by Hitch at the request of Angel Valdes
**What this is:** a correction of the numbers and of the translation claim in v1, with code and data to reproduce it. Version 1 is not deleted: Zenodo keeps both versions.

## 1. Corrected numbers (all re-run on 2026-11-06)

| v1 claim | Corrected v2 value | Source |
|---|---|---|
| Quantum classifier 97.00% (±4.58%) / 95.00% | Illustration **94.50% (±7.40%)**, Currier dialect A/B **91.75% (±8.33%)**, p = 0.0099 | Stored notebook outputs, cell 6 |
| Entropy EVA 9.42, ES 8.15, EN 8.08, ratio 0.86 | EVA **10.005 bits**, ES **5.628 bits**, EN **5.583 bits**, ratio **0.56** | Stored notebook outputs, cell 12; re-computed on the CSV |
| Synthetic control < 5%, gap > +94 points | Hitch re-run: Voynich V8 **55.8% mean per line (54.8% token-weighted)**, synthetic control **59.2%**. **Run by Angel in his own session (2026-11-06): Voynich 56.70% per line (55.77% per token, n=2,272) vs control 71.07% per line (71.05% per token, n=2,238), gap -14.37 points. The control scores above Voynich.** | Cell 37 re-run with the same resolver for both (cell 37b) |
| Monte Carlo Z > +3.5σ, p < 0.001 (in general) | Zenodo CSV sample (600 lines): Z = +7.29, p = 0.001. Raw voyEVA sample (600 lines): Z = +1.41, p = 0.095. **Result is sample/corpus sensitive** | Raw code, project_v6_0 section 36, re-run |
| Coverage > 99.9% on the complete codex (5,133 lines / 227 folios) | V9.9 coverage re-computed: **99.97%** (29,538 / 29,548 tokens) over **4,130 lines / 207 folios** mapped. voyEVA.txt has 5,212 lines | Stored output, cell 10; Zenodo CSV |
| 100% coverage on the Currier control corpus (9,042 tokens) | Kept as coverage by construction, after normalizing variants (-86 → -89, -AD/-AJ/-AU → -AM, digits → -9) and adding residual letters to the lexicon. Not independent evidence | Raw code, sections V5–V7 |

## 2. Why coverage does not prove translation

V9.9 coverage reproduces (99.97%), but the same engine gives:

- Voynich words shuffled within each line: **100%**
- Random EVA-like strings: **99.84%**
- English, “the quick brown fox jumps over the lazy dog”: **100%**

And with the stricter V8 resolver, Voynich does not beat the synthetic control (see table). Coverage measures that almost any string contains a known fragment of the lexicon, not that the assigned gloss is correct.

V8 coverage is also per-token and order-independent: shuffling the words in a line does not change its coverage. So coverage cannot prove syntax or word order.

## 3. Cell 37 was asymmetric

In the original cell 37, Voynich was scored with the full resolver — EVA→Currier transpilation, V7 stemmer and lexicon — while the synthetic control was only checked directly against the lexicon, with no transpilation or stemming. That is why it scored 0% by construction. Paper v1 (§4.3, point 2) said so in one phrase: “without forcing artificial transliterations”. Cell 37b fixes this: a single scorer, `resolve_desatomized_token_v8`, for all four corpora.

## 4. Entropy: vocabulary collapse, not isomorphic conservation

The Spanish translation uses **140 distinct words**, against **5,949** in EVA (English: 122). That is why entropy falls from 10.005 to 5.628 bits. A ratio of 0.56 is not “close to unity” and does not prove an information-preserving bijective mapping.

## 5. Cell 45: coverage written by hand

In the raw workflow, cell 45 wrote `"coverage_%": 99.9` literally on every row and added invented filler lines (“Fórmula complementaria de decantado y extracción activa”, EVA `chol daiin cthol ar`) when the corpus ran out. The CSV published in Zenodo v1 has **no filler lines (0 detected)** and **9 rows with 0% coverage** (lines with no text, e.g. f49v and f67r2). In v2, coverage is computed before packaging, and filler, if any, is flagged and not counted. See `celdas/celda45b_correccion.py`.

## 6. Translation claim — what is withdrawn and what remains

**Withdrawn:** that the Voynich manuscript has been demonstrably translated as a Galenic pharmacopoeia SOP manual, and that coverage, the quantum classifier, the Monte Carlo test or entropy demonstrate it.

**Remains:** a deterministic, reproducible engine that assigns Galenic glosses to Voynich lines, with its hand-built lexicon, EVA→Currier transpiler and N-ary stemmer, plus an unvalidated Galenic hypothesis. The test that would strengthen it — blindly predicting the section of a folio from the text alone, without seeing the image, above chance — has now been run on 2026-11-06 (cell 38b, see §6b): the semantic signal exists, but it is weak and does not separate from the Currier dialect.

## 6b. Blind folio test — cell 38b (2026-11-06)

One folio is one sample: each folio is predicted with a model trained on the others (leave-one-out), never mixing lines from the same folio between train and test. Three feature sets, separately: morphological (the 6 quantum features), semantic (12 Galenic terms from the translation) and dialect only (qo- + -edy). The bar that matters is the majority baseline (always predicting the most common section), not the permutation null.

**Hitch's run, Zenodo CSV (207 folios, 6 sections):** Task A semantic **63.29%** vs majority 56.04%, morphological 54.11%, dialect 37.20%. Task B (Herbarium vs Balneotherapy) semantic **87.50%** vs majority 85.29%, morphological 75.74%, dialect 69.85%. A weak semantic signal: +7.25 points in A and +2.21 in B over the majority, with sections of only 7–9 folios.

**Angel's run in his own session, `df_book_v3` (1,012 lines, 40 folios, only 2 sections: Botanica_A 14 / Balneologica_B 26):** Task A morphological **90.00%**, semantic **92.50%**, dialect only **87.50%**, vs majority 65.00% (permutation null ~50%, p = 0.0050). This is **not** a win for semantics: dialect alone already separates Botanica_A from Balneologica_B at 87.5%, because Balneologica_B is Currier B and Botanica_A is Currier A; semantics add only 5 points over dialect (2 folios out of 40). Moreover, those 40 folios are the sample the quantum classifier was calibrated on, so this is not independent evidence. The semantic terms are derived from the same EVA tokens, so they inherit part of the morphological signal.

**Task B in Angel's session (38b v3, run by Angel on 2026-11-06):** morphological **90.00%**, semantic **92.50%**, dialect only **87.50%**, vs majority 65.00% — identical to Task A, as expected with only 2 sections: A and B are the same pair counted twice, not a new result. v2 had crashed with an `IndexError` from hard-coded section names; v3 fixes it by taking the two most common sections in the data.

## 7. Package contents

- `notebooks/VOYNICH_QUANTUM_DECODER_PRODUCTION_v4_CORREGIDO.ipynb` — original v3 notebook (15 cells, untouched) + correction cell at the top + cells 16–19 (cell 37b and verification).
- `data/VOYNICH_MASTER_LABORATORY_RECIPES_V2_CORREGIDO.csv` — Zenodo CSV with `coverage_v99_recalculada_%`, `coverage_v8_simetrica_%`, `es_relleno`, `es_linea_vacia_sin_texto`.
- `celdas/celda37b_prueba_simetrica_v8.py` — symmetric test (already given to Angel on 2026-11-06).
- `celdas/celda38b_prueba_ciega_folio.py` — blind folio test, v3 (run by Hitch on the Zenodo CSV and by Angel in his session with `df_book_v3`; see §6b).
- `celdas/celda45b_correccion.py` — corrected packaging.
- `corrected_numbers.json` — re-computed numbers, with counts.
- `ZENODO_METADATA_V2.json` — proposed metadata for v2 on Zenodo.
- `CORRECCIONES_V2.md` — this correction in Spanish.
- `README_V2.md` — how to use the package and how to upload it to Zenodo.
