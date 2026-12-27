#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Zenodo — edición corregida del Voynich (versión nueva del registro 23934095).

Flujo:
  1. Crea borrador de NUEVA VERSIÓN del depósito original (no registro suelto).
  2. Reserva el DOI de esta edición (metadata.prereserve_doi).
  3. Inyecta el DOI en README_ES.md, README.md y papers ES/EN
     (reemplaza 10.5281/zenodo.25678358).
  4. Regenera papers (docs/build_papers.sh: CSS + YAML + WeasyPrint).
  5. Re-empaqueta el ZIP (generate_release.py).
  6. Sube ZIP + códice facsimilar + papers sueltos y fija metadata corregida.
  7. SE DETIENE antes de publicar. Publica solo con --publish explícito.

Uso:
  ZENODO_API_KEY=... python3 zenodo_publisher_v2.py            # borrador listo, sin publicar
  ZENODO_API_KEY=... python3 zenodo_publisher_v2.py --publish  # publica el borrador
  python3 zenodo_publisher_v2.py --dry-run                     # solo verifica archivos locales

La clave se lee de ZENODO_API_KEY y nunca se imprime.
"""
import argparse
import json
import os
import subprocess
import sys
import urllib.request

BASE = "https://zenodo.org/api"
ORIGINAL_DEPOSITION = 23934095
ROOT = os.path.dirname(os.path.abspath(__file__))
PLACEHOLDER = "10.5281/zenodo.25678358"
INJECT_FILES = [
    "README_ES.md",
    "README.md",
    "docs/VOYNICH_PAPER_ANGEL_VALDES.md",
    "docs/VOYNICH_PAPER_ANGEL_VALDES_EN.md",
]
UPLOADS = [
    "releases/VOYNICH_POSIBLE_LECTURA_EDICION_CORREGIDA.zip",
    "notebooks/VOYNICH_CODICE_COMPLETO_FACSIMILAR_YALE_V9.pdf",
    "docs/VOYNICH_PAPER_ANGEL_VALDES.pdf",
    "docs/VOYNICH_PAPER_ANGEL_VALDES_EN.pdf",
]
METADATA = {
    "title": "Una posible lectura del Voynich, y la prueba que la puso en duda "
             "(A Possible Reading of the Voynich, and the Test That Put It in Doubt)",
    "upload_type": "publication",
    "publication_type": "preprint",
    "description": (
        "Edición corregida. Motor determinista que asigna glosas galénicas a las "
        "4,130 líneas / 207 folios del Manuscrito Voynich (Beinecke MS 408), con "
        "edición facsimilar de 227 páginas. Cobertura de tokens 99.97%, pero la "
        "prueba simétrica contra control sintético (56.70% vs 71.07%) no sostiene "
        "especificidad: es una posibilidad documentada y replicable, NO una "
        "traducción demostrada. Se retira la afirmación de la versión 1. "
        "Corrected edition; not a demonstrated translation. "
        "Repositorio: https://github.com/angelvaldesmx/voynich-quantum-decoder"
    ),
    "creators": [{"name": "Rojas Valdes, Angel Gabriel"}],
    "keywords": ["Voynich Manuscript", "Beinecke MS 408", "correction",
                 "synthetic controls", "reproducibility"],
    "access_right": "open",
    "license": "cc-by-4.0",
    "version": "2.0-corrected",
    "related_identifiers": [
        {"identifier": "10.5281/zenodo.23934095", "relation": "isNewVersionOf",
         "resource_type": "publication-preprint"},
        {"identifier": "https://github.com/angelvaldesmx/voynich-quantum-decoder",
         "relation": "isSupplementedBy", "resource_type": "software"},
    ],
}


def api(method, path, token, data=None, raw=None, ctype="application/json"):
    url = BASE + path
    body = raw if raw is not None else (json.dumps(data).encode() if data is not None else None)
    req = urllib.request.Request(url, data=body, method=method)
    req.add_header("Authorization", f"Bearer {token}")
    if body is not None:
        req.add_header("Content-Type", ctype)
    with urllib.request.urlopen(req) as r:
        txt = r.read().decode()
        return json.loads(txt) if txt.strip() else {}


def check_local():
    missing = [f for f in INJECT_FILES if not os.path.exists(os.path.join(ROOT, f))]
    if missing:
        sys.exit(f"Faltan archivos: {missing}")
    print("Archivos locales OK:", ", ".join(INJECT_FILES))


def inject_doi(doi):
    for rel in INJECT_FILES:
        path = os.path.join(ROOT, rel)
        txt = open(path, encoding="utf-8").read()
        if PLACEHOLDER in txt:
            open(path, "w", encoding="utf-8").write(txt.replace(PLACEHOLDER, doi))
            print(f"DOI inyectado en {rel}")
        elif doi in txt:
            print(f"DOI ya presente en {rel}")
        else:
            print(f"[AVISO] {rel}: sin placeholder ni DOI; revisar a mano")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--publish", action="store_true", help="publicar el borrador (irreversible)")
    ap.add_argument("--dry-run", action="store_true", help="solo verificar archivos locales")
    args = ap.parse_args()
    os.chdir(ROOT)
    check_local()
    if args.dry_run:
        print("Dry-run: no se contactó Zenodo.")
        return
    token = os.environ.get("ZENODO_API_KEY", "").strip()
    if not token:
        sys.exit("Falta ZENODO_API_KEY en el entorno.")

    # 1-2. Nueva versión + reserva de DOI
    draft = api("POST", f"/deposit/depositions/{ORIGINAL_DEPOSITION}/actions/newversion", token)
    dep_id = draft["id"]
    print(f"Borrador de nueva versión creado: deposition {dep_id}")
    meta = dict(METADATA, prereserve_doi=True)
    draft = api("PUT", f"/deposit/depositions/{dep_id}", token, {"metadata": meta})
    doi = draft["metadata"]["prereserve_doi"]["doi"]
    print(f"DOI reservado para esta edición: {doi}")

    # 3-5. Inyectar, regenerar papers, re-empaquetar
    inject_doi(doi)
    subprocess.run(["bash", "docs/build_papers.sh"], check=True)
    subprocess.run([sys.executable, "generate_release.py"], check=True)

    # 6. Subir archivos (bucket del borrador)
    bucket = draft["links"]["bucket"]
    for rel in UPLOADS:
        path = os.path.join(ROOT, rel)
        if not os.path.exists(path):
            sys.exit(f"Falta para subir: {rel}")
        with open(path, "rb") as fh:
            req = urllib.request.Request(
                f"{bucket}/{os.path.basename(rel)}", data=fh.read(), method="PUT")
            req.add_header("Authorization", f"Bearer {token}")
            req.add_header("Content-Type", "application/octet-stream")
            with urllib.request.urlopen(req) as r:
                print(f"Subido {rel} ({os.path.getsize(path)/1e6:.1f} MB) HTTP {r.status}")

    # 7. Publicar solo si se pidió
    if args.publish:
        api("POST", f"/deposit/depositions/{dep_id}/actions/publish", token)
        print(f"PUBLICADO. DOI: https://doi.org/{doi}")
    else:
        print(f"Borrador listo SIN publicar. DOI reservado: {doi}")
        print("Revisa en Zenodo y publica con --publish o desde la web.")


if __name__ == "__main__":
    main()
