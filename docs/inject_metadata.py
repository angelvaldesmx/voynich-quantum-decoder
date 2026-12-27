#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Inyecta metadatos legales (edición corregida) en los papers PDF ES/EN."""
import os
import pypdf

META = {
    "VOYNICH_PAPER_ANGEL_VALDES.pdf": {
        "/Title": "Una posible lectura del Voynich, y la prueba que la puso en duda",
        "/Author": "Rojas Valdes, Angel Gabriel",
        "/Subject": "Corrección y reproducibilidad; hipótesis galénica sin validar, no traducción demostrada",
        "/Keywords": "Manuscrito Voynich, Beinecke MS 408, corrección, controles sintéticos, reproducibilidad",
        "/Creator": "Pandoc + WeasyPrint (paper_styles.css + metadata YAML)",
    },
    "VOYNICH_PAPER_ANGEL_VALDES_EN.pdf": {
        "/Title": "A Possible Reading of the Voynich, and the Test That Put It in Doubt",
        "/Author": "Rojas Valdes, Angel Gabriel",
        "/Subject": "Correction and reproducibility; unvalidated galenic hypothesis, not a demonstrated translation",
        "/Keywords": "Voynich Manuscript, Beinecke MS 408, correction, synthetic controls, reproducibility",
        "/Creator": "Pandoc + WeasyPrint (paper_styles.css + metadata YAML)",
    },
}

for pdf, meta in META.items():
    if not os.path.exists(pdf):
        print(f"[AVISO] No se encontró '{pdf}'. Omitiendo...")
        continue
    reader = pypdf.PdfReader(pdf)
    writer = pypdf.PdfWriter()
    for page in reader.pages:
        writer.add_page(page)
    writer.add_metadata(meta)
    tmp = pdf + ".tmp"
    with open(tmp, "wb") as f:
        writer.write(f)
    os.replace(tmp, pdf)
    print(f"[OK] Metadatos inyectados en '{pdf}' ({len(reader.pages)} págs.)")
