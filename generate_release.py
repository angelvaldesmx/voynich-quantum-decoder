#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import shutil
import zipfile
import csv
from collections import OrderedDict

print("=" * 85)
print("🌿 GENERADOR DE RELEASE — EDICIÓN CORREGIDA (posibilidad documentada, no traducción demostrada)")
print("=" * 85)

# 1. Normalizar directorios base
os.makedirs("data", exist_ok=True)
os.makedirs("docs", exist_ok=True)
os.makedirs("notebooks", exist_ok=True)
os.makedirs("releases", exist_ok=True)

# 2. Localizar y validar el CSV maestro de investigación (> 0 bytes)
cands = [
    "data/VOYNICH_MASTER_LABORATORY_RECIPES.csv",
    "notebooks/data/VOYNICH_MASTER_LABORATORY_RECIPES.csv",
    "notebooks/VOYNICH_MASTER_LABORATORY_RECIPES_TRILINGUAL_V9.csv"
]
valid_csvs = [c for c in cands if os.path.exists(c) and os.path.getsize(c) > 0]

if not valid_csvs:
    print("[ERROR] No se encontró ningún archivo CSV maestro con contenido válido (> 0 bytes).")
    exit(1)

csv_path = valid_csvs[0]
with open(csv_path, newline="", encoding="utf-8") as fh:
    rows = list(csv.DictReader(fh))
print(f"📊 Corpus maestro cargado desde '{csv_path}': {len(rows):,} líneas.")

# Consolidar el dataset maestro en data/
target_csv = "data/VOYNICH_MASTER_LABORATORY_RECIPES.csv"
if os.path.abspath(csv_path) != os.path.abspath(target_csv):
    shutil.copy2(csv_path, target_csv)

# 3. Compilar libros de lectura continua (Traducción determinista)
print("📖 Compilando libros de lectura continua (Markdown y Texto Plano)...")
txt_lines = []
md_lines = [
    "# 📜 MANUSCRITO VOYNICH: LECTURA PROPUESTA TRILINGÜE (EDICIÓN CORREGIDA)",
    f"**Autor:** Rojas Valdes, Angel Gabriel (`@angelvaldesmx`) | **Líneas Totales:** {len(rows):,} | **Folios Mapeados:** {len({r.get('folio') for r in rows}) if rows and 'folio' in rows[0] else 'N/A'} | **Cobertura de tokens:** 99.97% (cobertura ≠ traducción demostrada; ver corrección v2)\n",
    "---\n"
]

groups = OrderedDict()
for r in rows:
    groups.setdefault(r.get("folio", "general"), []).append(r)
for fol, grp in groups.items():
    r0 = grp[0]
    c_idx = r0.get("canvas_index", "")
    c_lbl = r0.get("canvas_label", fol)
    sec = r0.get("section", "Tratado Códice Voynich")
    jpg_url = r0.get("iiif_image_jpg", "")
    can_url = r0.get("yale_manifest_canvas", "")

    page_badge = f"Página Digital Yale #{c_idx} (Folio `{c_lbl}`)" if c_idx else f"Folio `{fol}`"
    links_md = f" — [🖼️ Imagen HD (IIIF JPG)]({jpg_url}) | [🏛️ Manifiesto Yale]({can_url})" if jpg_url else ""

    md_lines.append(f"## 🌿 Folio `{fol}` — {page_badge} — *{sec}*{links_md}")
    txt_lines.append(f"=== FOLIO {str(fol).upper()} | PÁGINA YALE #{c_idx} ({c_lbl}) | {sec} | {jpg_url} ===")

    for r in grp:
        eva_val = r.get("eva_original", "")
        es_val = r.get("formula_galenica_ES", "")
        en_val = r.get("galenic_formula_EN", "")
        l_id = r.get("line_id", 1)

        md_lines.append(f"- **L{l_id} [EVA]:** `{eva_val}`")
        md_lines.append(f"  - 🇪🇸 {es_val}")
        if en_val and str(en_val).strip():
            md_lines.append(f"  - 🇬🇧 {en_val}")

        txt_lines.append(f"[L{l_id}] EVA: {eva_val}")
        txt_lines.append(f"       ES : {es_val}")
        if en_val and str(en_val).strip():
            txt_lines.append(f"       EN : {en_val}")
        txt_lines.append("")
    md_lines.append("\n---\n")

md_path = "docs/VOYNICH_RECETARIO_CON_IMAGENES.md"
txt_path = "docs/VOYNICH_LIBRO_COMPLETO_5133_LINEAS_ES_EN.txt"

with open(md_path, "w", encoding="utf-8") as f:
    f.write("\n".join(md_lines))
with open(txt_path, "w", encoding="utf-8") as f:
    f.write("\n".join(txt_lines))

print(f"✅ Libros generados: '{md_path}' y '{txt_path}'.")

# 4. Copiar PDFs preprints a la carpeta releases/ para subida individual a Zenodo
pdf_es_src = "docs/VOYNICH_PAPER_ANGEL_VALDES.pdf"
pdf_en_src = "docs/VOYNICH_PAPER_ANGEL_VALDES_EN.pdf"
if os.path.exists(pdf_es_src):
    shutil.copy2(pdf_es_src, "releases/VOYNICH_PAPER_ANGEL_VALDES.pdf")
if os.path.exists(pdf_en_src):
    shutil.copy2(pdf_en_src, "releases/VOYNICH_PAPER_ANGEL_VALDES_EN.pdf")
print("✅ Copias de preprints (PDF) ubicadas en 'releases/' junto al futuro ZIP.")

# 5. Manifiesto exacto de archivos para el paquete maestro (Blindaje Total)
artifacts_to_pack = [
    "README.md",
    "README_ES.md",
    "requirements.txt",
    "generate_release.py",
    "data/VOYNICH_MASTER_LABORATORY_RECIPES.csv",
    "data/C-D_ivtff_0d.txt",
    "data/voyEVA.txt",
    "data/page_canvases.jsonl",
    "data/pages.jsonl.txt",
    "docs/VOYNICH_PAPER_ANGEL_VALDES.pdf",
    "docs/VOYNICH_PAPER_ANGEL_VALDES_EN.pdf",
    "docs/VOYNICH_PAPER_ANGEL_VALDES.md",
    "docs/VOYNICH_PAPER_ANGEL_VALDES_EN.md",
    "docs/metadata_es.yaml",
    "docs/metadata_en.yaml",
    "docs/paper_styles.css",
    "docs/VOYNICH_RECETARIO_CON_IMAGENES.md",
    "docs/VOYNICH_LIBRO_COMPLETO_5133_LINEAS_ES_EN.txt",
    "docs/CORRECCIONES_V2.md",
    "docs/CORRECTIONS_V2_EN.md",
    "docs/corrected_numbers.json",
    "docs/build_papers.sh",
    "docs/inject_metadata.py",
    "zenodo_publisher_v2.py",
    "celdas/celda37b_prueba_simetrica_v8.py",
    "celdas/celda38b_prueba_ciega_folio.py",
    "celdas/celda45b_correccion.py",
    "data/VOYNICH_MASTER_LABORATORY_RECIPES_V2_CORREGIDO.csv",
    "notebooks/VOYNICH_QUANTUM_DECODER_PRODUCTION_v3.ipynb",
    "notebooks/VOYNICH_CODICE_COMPLETO_FACSIMILAR_YALE_V9.pdf",
    "notebooks/VOYNICH_MASTER_LABORATORY_RECIPES_TRILINGUAL_V9.csv"
]

zip_filename = "releases/VOYNICH_POSIBLE_LECTURA_EDICION_CORREGIDA.zip"
print(f"\n📦 Empaquetando cápsula de preservación científica en '{zip_filename}'...")

added_count = 0
with zipfile.ZipFile(zip_filename, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
    for item in artifacts_to_pack:
        if os.path.exists(item) and os.path.isfile(item):
            zf.write(item, arcname=item)
            size_kb = os.path.getsize(item) / 1024.0
            print(f"   [+] Añadido: {item:<62} ({size_kb:,.1f} KB)")
            added_count += 1
        else:
            print(f"   [!] Omitido (no encontrado): {item}")

zip_size_mb = os.path.getsize(zip_filename) / (1024 * 1024)
print("=" * 85)
print(f"🏆 ¡RELEASE COMPLETADO CON ÉXITO!")
print(f"📁 Archivo generado : {zip_filename}")
print(f"⚖️  Tamaño final ZIP : {zip_size_mb:.2f} MB")
print("=" * 85)
