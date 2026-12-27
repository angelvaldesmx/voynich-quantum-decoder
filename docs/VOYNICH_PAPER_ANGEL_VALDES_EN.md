# A Possible Reading of the Voynich, and the Test That Put It in Doubt

**Angel Valdes** (Angel Valdes MX) — Independent researcher, State of Mexico, Mexico  
angelvaldesmx.qzz.io · @angelvaldesmx · Corrected edition, December 2026  
Original record: DOI 10.5281/zenodo.23934095 (version 1, 2026-11-04)  
DOI of this edition: 10.5281/zenodo.25678358  
Repository: https://github.com/angelvaldesmx/voynich-quantum-decoder

## Abstract

We present a deterministic engine that assigns Galenic glosses to the lines of the Voynich Manuscript (Beinecke MS 408) and produces a complete reading in Spanish and English: 4,130 mapped lines / 207 folios and a 227-page facsimile edition with the Yale plate beside the proposed reading. The engine resolves 99.97% of tokens (29,538/29,548), but that coverage is not evidence of translation: the same engine scores 100% with shuffled words and 99.84% on random EVA-like strings. In the symmetric test against a synthetic control, Voynich (56.70% per line) does not beat the control (71.07%). The reading's entropy (5.583 bits in English, 122 distinct words) against EVA (10.005 bits, 5,949 words) shows vocabulary collapse, not information conservation. The blind folio test leaves a weak semantic signal that does not separate from the Currier dialect. **Conclusion: this is a documented, replicable possibility, not a demonstrated translation.** The contrary claim in version 1 is withdrawn.

**Keywords:** Voynich Manuscript, Beinecke MS 408, correction, reproducibility, synthetic controls, morphology, Galenic pharmacopoeia (unvalidated hypothesis).

## 1. What was claimed and what is corrected

Version 1 (2026-11-04) claimed the codex is a laboratory operations manual and Galenic pharmacopoeia, "demonstrated" by a quantum-kernel classifier (97.00%), >99.9% coverage, a >+94-point specificity gap against a synthetic control, entropy ratio 0.86, and Monte Carlo Z > +3.5σ.

When everything was re-run on 2026-11-06, every number changed or collapsed (Table 1). This edition publishes the full correction alongside the original work, without deleting it: v1 remains on Zenodo as the historical record.

**Table 1. Corrected numbers (re-run 2026-11-06)**

| v1 claim | Corrected value |
|---|---|
| Quantum 97.00% / 95.00% | Illustration 94.50% (±7.40%), Currier dialect A/B 91.75% (±8.33%), p = 0.0099 |
| Coverage >99.9%, 5,133 lines / 227 folios | 99.97% (29,538/29,548) over 4,130 mapped lines / 207 folios |
| Synthetic control <5%, gap >+94 | Symmetric: Voynich 56.70% vs control 71.07% per line, gap −14.37 |
| Entropy 9.42/8.15/8.08, ratio 0.86 | EVA 10.005, ES 5.628, EN 5.583 bits, ratio 0.56 |
| Monte Carlo Z > +3.5σ, p < 0.001 | CSV sample: Z = +7.29, p = 0.001. Raw voyEVA: Z = +1.41, p = 0.095 |

## 2. The system

Three deterministic layers, no generative models:

1. **6-qubit quantum-kernel classifier** (PennyLane), one qubit per morphological folio feature (rates of `qo-`, `-edy`, `-y`, nasal suffixes, consonant density, mean token length). It measures morphological structure; it does not read meaning.
2. **EVA→Currier transpiler**: equivalences between the EVA transcription and Currier's analytical notation (e.g. `qo-` → `4O-`, `-edy` → `-89`).
3. **N-ary morphological deconstructor + hand-built Galenic lexicon**: each token is split into operator prefix, nuclear root, and state/measure suffix, and each piece receives a fixed pharmaceutical gloss ("oil", "extract", "one drachm", "sifted powder"…).

The output is a word-by-word dictionary assignment. Real example, f1r: "Volatile spirit / vegetable ether, of the base compound, oil extract, one drachm (base measure), sifted powder, active leaf essence."

## 3. Why it looked like it worked

The reading is totally consistent in register: 4,130 lines that sound like an alchemical recipe book, never leaving that semantic field. That uniformity is the 99.97% internal coherence: the system cannot say anything else.

The quantum classifier does detect real structure: it separates illustration and Currier dialect A/B above chance (94.50% / 91.75%, p = 0.0099). But separating dialects is a morphological fact known since Currier; it validates no gloss.

## 4. The test that put it in doubt

### 4.1 Coverage without specificity

V9.9 coverage reproduces (99.97%), but so do: words shuffled within each line, 100%; random EVA-like strings, 99.84%; an English sentence, 100%. Coverage measures that almost any string contains a known lexicon fragment. And being per-token and order-independent, it cannot prove syntax.

### 4.2 Cell 37 was asymmetric

The "+94-point gap" came from scoring Voynich with the full resolver and the synthetic control only against the raw lexicon, with no transpilation or stemming: 0% by construction. With a single scorer for both (cell 37b), Voynich scores 56.70% per line (55.77% per token, n = 2,272) and the control 71.07% (71.05% per token, n = 2,238). Another run: 55.8% vs 59.2%. **The control comes out on top: there is no specificity.**

### 4.3 Entropy: collapse, not conservation

The English reading uses 122 distinct words (Spanish: 140) against 5,949 in EVA. That is why entropy falls from 10.005 to 5.583 bits (ratio 0.56). Not an information-preserving bijective mapping; a small vocabulary applied to everything.

### 4.4 Sample-sensitive Monte Carlo

Z = +7.29, p = 0.001 on a CSV sample; Z = +1.41, p = 0.095 on raw voyEVA. The result depends on the chosen corpus and does not support v1's general claim.

### 4.5 Blind folio test

Predicting a folio's section from text alone (leave-one-out, cell 38b). Full CSV (207 folios, 6 sections): semantic 63.29% vs majority 56.04%, morphological 54.11%, dialect 37.20%. A 40-folio, 2-section sample: semantic 92.50%, morphological 90.00%, dialect alone 87.50%, majority 65%. Semantics add 5 points over dialect in a sample that also calibrated the classifier. A weak signal, not separable from the Currier dialect.

### 4.6 What reading it in full shows

No action verbs, no illnesses or patients, no plant names even though every herbal folio draws a different plant. Astronomy never mentions moon, sun, or stars; water appears 7 times in the whole book despite the balneotherapy tubs. A real text would change vocabulary between sections; this one never changes.

### 4.7 Production detail

In the raw workflow, one cell wrote coverage 99.9 literally and added filler lines when the corpus ran out. The published CSV has no filler (0 detected) and 9 rows at 0% coverage. In this edition coverage is computed, and filler, if any, is flagged and not counted.

## 5. What remains

- A deterministic, reproducible engine, with open code, data, and correction cells.
- The complete 227-page facsimile edition and the reading as text, for folio-by-folio review.
- An unvalidated Galenic hypothesis.
- A documented case of apparent meaning: how a system's internal coherence can reach 99.97% without proving decipherment.

What would strengthen the hypothesis — and has not been achieved — is blindly predicting, above dialect and on folios never used for calibration, something the text should contain if the reading were correct.

## 6. Availability

Code, corpora, master and corrected CSVs, facsimile edition, and test cells in the repository and on Zenodo (DOI 10.5281/zenodo.23934095). If you cite the proposed reading, cite this correction too.

## References

1. Beinecke Rare Book and Manuscript Library, Yale University. *Voynich Manuscript (MS 408)*, digital collection and IIIF.
2. Currier, P. H. (1976). *New Research on the Voynich Manuscript*. NSA.
3. D'Imperio, M. E. (1978). *The Voynich Manuscript: An Elegant Enigma*. NSA.
4. Landini, G. & Zandbergen, R. *The European Voynich Alphabet (EVA) & IVTFF*. Voynich.nu.
5. Takahashi, T. (1999). *Complete Transliteration of the Voynich Manuscript in EVA Format*.
6. Schuld, M. & Killoran, N. (2019). Quantum Machine Learning in Feature Hilbert Spaces. *Phys. Rev. Lett.* 122, 040504.
7. Shannon, C. E. (1948). A Mathematical Theory of Communication. *Bell Syst. Tech. J.* 27, 379–423.
8. Valdes, A. (2026). Version 1 of this work. Zenodo. DOI 10.5281/zenodo.23934095.
