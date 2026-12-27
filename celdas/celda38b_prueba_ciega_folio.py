# ==============================================================================
# 38b. PRUEBA CIEGA POR FOLIO — ¿el texto predice la sección sin ver la imagen?
# Versión 1 (2026-11-06)
# ==============================================================================
# La pregunta:
#   Si la traducción galénica fuera real, el CONTENIDO del texto (qué se
#   extrae, de qué raíz, en qué dosis) debería predecir a qué sección
#   pertenece un folio — herbario, balneoterapia, farmacia, recetario,
#   astronomía, cosmología — sin ver la imagen. Y debería hacerlo por su
#   contenido semántico, no solo porque la sección correlaciona con el
#   dialecto Currier (la balneoterapia es 100% Currier B; el herbario es
#   mayoritariamente Currier A).
#
# El diseño (para que no haya trampa):
#   - Un folio = una muestra. Se agrupan todas sus líneas. Nunca se mezclan
#     líneas del mismo folio entre entrenar y probar (leave-one-out: se
#     prueba cada folio con un modelo entrenado con los otros 206).
#   - Tres juegos de features, por separado, para separar las fuentes:
#       1) MORFOLÓGICAS: las 6 del clasificador cuántico (qo-, -edy, -y,
#          nasales, gallows, longitud media). Son las que ya definen A/B.
#       2) SEMÁNTICAS: tasas de 12 términos galénicos en TU traducción ES
#          (extracto, raíz, óleo, dosis/dracma, polvo, decocción/cocción,
#          infusión, macerado, destilado, semilla/simiente, flor, savia).
#          Si la traducción dice algo real, ESTE juego debe predecir.
#       3) DIALECTO SOLO: tasa de qo- y de -edy, las dos marcas de A/B.
#   - Clasificador: centroide más cercano, solo con numpy (sin sklearn,
#     sin PennyLane). Estandarización calculada solo con el entreno.
#   - Baselines: clase mayoritaria (predecir siempre Herbario) y nulo por
#     permutación: se barajan las etiquetas 200 veces y se repite la
#     prueba; p = proporción de nulos que igualan o superan lo real.
#   - Dos tareas: (A) las 6 secciones, (B) solo Herbario vs Balneoterapia,
#     el par del paper.
#
# Cómo se corre:
#   - Como celda de notebook, en la misma sesión donde ya corrieron las
#     celdas 1-37 (df_full_codex), o
#   - Como script standalone:  python3 celda38b_prueba_ciega_folio.py
#     Carga solo el memoria_celdas.pkl de la carpeta del script o del
#     directorio de trabajo (igual que la celda 37b v2).
#
# Cómo se lee el resultado:
#   - Si SEMÁNTICAS supera al nulo de permutación Y al juego DIALECTO,
#     hay señal de contenido. Eso apoyaría la hipótesis.
#   - Si solo MORFOLÓGICAS / DIALECTO predicen y SEMÁNTICAS no, la señal
#     es dialectal, no semántica: el texto distingue secciones porque las
#     secciones tienen distinto dialecto, no porque diga qué planta es.
#   - Si nada supera al nulo, el texto (tal como lo traduce el motor)
#     no predice la sección.
# ==============================================================================

import os
import pickle
import re

import numpy as np
import pandas as pd

# Para probar rápido: CELDA38B_N_PERM=20 python3 celda38b_prueba_ciega_folio.py
_N_PERM = int(os.environ.get("CELDA38B_N_PERM", "200"))

# OJO: dill.load_session restaura el __file__ de la sesión guardada y lo
# sobrescribe, así que la carpeta del script se guarda ANTES de cargar nada.
try:
    _SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
except NameError:
    _SCRIPT_DIR = os.getcwd()
_CWD = os.getcwd()

_NECESARIOS = ["df_full_codex"]


def _cargar_sesion_pkl():
    """Carga memoria_celdas.pkl si df_full_codex no está en la sesión."""
    if "df_full_codex" in globals():
        return None, "sesión ya en memoria, no hizo falta cargar el .pkl"
    candidatos = []
    try:
        candidatos.append(os.path.join(
            os.path.dirname(os.path.abspath(__file__)), "memoria_celdas.pkl"))
    except NameError:
        pass
    candidatos.append(os.path.join(os.getcwd(), "memoria_celdas.pkl"))
    candidatos.append("/root/downloads/voynich-v4/v6/memoria_celdas.pkl")
    vistos, rutas = set(), []
    for r in candidatos:
        if r and r not in vistos and os.path.exists(r):
            vistos.add(r)
            rutas.append(r)
    for ruta in rutas:
        try:
            import dill
            dill.load_session(ruta)
            if "df_full_codex" in globals():
                return ruta, "sesión dill cargada"
        except Exception:
            pass
        try:
            with open(ruta, "rb") as f:
                payload = pickle.load(f)
            if isinstance(payload, dict):
                globals().update(payload)
                if "df_full_codex" in globals():
                    return ruta, "diccionario pickle cargado"
        except Exception:
            pass
    return None, f"no se pudo cargar la sesión; .pkl buscados: {rutas or 'ninguno encontrado'}"


_ruta_pkl, _info_pkl = _cargar_sesion_pkl()
print(f"[38b] Sesión: {_info_pkl}" + (f" ({_ruta_pkl})" if _ruta_pkl else ""))
if "df_full_codex" not in globals():
    raise NameError(
        "Falta 'df_full_codex' en la sesión. Corre primero las celdas "
        "1-37, o pon memoria_celdas.pkl en la carpeta de este script."
    )

# ------------------------------------------------------------------------------
# 1. Agregación por folio (un folio = una muestra, sin fuga entre folios)
#    V2: el df_full_codex de Angel no trae la columna "folio" (KeyError),
#    así que se detectan las columnas por nombre y se busca otro DataFrame
#    o el CSV en disco antes de fallar. Se imprimen las columnas que se
#    encontraron, para que el error —si lo hay— diga qué hay en la sesión.
# ------------------------------------------------------------------------------
_MAPA_COLUMNAS = {
    "folio": ["folio", "folio_id", "page_id", "page", "canvas_label",
              "canvas_id", "pagina"],
    "section": ["section", "sec", "section_value", "categoria", "seccion", "codex_section"],
    "eva_original": ["eva_original", "voynich_original", "raw_text", "eva",
                     "texto_eva", "original", "voynich"],
    "formula_galenica_ES": ["formula_galenica_ES", "spanish_fluent",
                            "spanish_translation", "formula_es", "traduccion_es",
                            "spanish", "es"],
}


def _buscar_columna(df_in, candidatos):
    cols = {str(c).strip().lower(): c for c in df_in.columns}
    for cand in candidatos:
        if cand.lower() in cols:
            return cols[cand.lower()]
    return None


def _normalizar_df(df_in):
    """Renombra las columnas a folio/section/eva_original/formula_galenica_ES
    si existen con otro nombre. Devuelve None si no trae texto EVA."""
    df_out = df_in.copy()
    ren = {}
    for std, cands in _MAPA_COLUMNAS.items():
        col = _buscar_columna(df_out, cands)
        if col is not None and col != std:
            ren[col] = std
    if ren:
        df_out = df_out.rename(columns=ren)
    if "eva_original" not in df_out.columns:
        return None
    # section puede venir como dict {"value": "herbal_a", ...}
    if "section" in df_out.columns:
        df_out["section"] = df_out["section"].apply(
            lambda v: v.get("value", str(v)) if isinstance(v, dict) else v)
    return df_out


def _cargar_df():
    cands_df = []
    for nombre in ["df_full_codex", "df_v99", "df_translations",
                   "df_v9_master", "df_master_grimoire", "df_v96", "df_v97",
                   "df_v98", "df_book_v3", "df_book_v4"]:
        obj = globals().get(nombre)
        if isinstance(obj, pd.DataFrame):
            cands_df.append((nombre, obj))
    print("[38b] DataFrames en sesión:")
    for nombre, obj in cands_df:
        print(f"    {nombre}: {len(obj)} filas, columnas={list(obj.columns)}")
    for nombre, obj in cands_df:
        norm = _normalizar_df(obj)
        if norm is not None and "folio" in norm.columns and "section" in norm.columns:
            print(f"[38b] Usando DataFrame '{nombre}' (normalizado).")
            return norm
    # Fallback: CSV en disco (el de Zenodo sí trae folio/section)
    for ruta_csv in [
            os.path.join(_SCRIPT_DIR,
                         "VOYNICH_MASTER_LABORATORY_RECIPES_TRILINGUAL_V9.csv"),
            os.path.join(_SCRIPT_DIR,
                         "VOYNICH_MASTER_LABORATORY_RECIPES.csv"),
            os.path.join(_CWD,
                         "VOYNICH_MASTER_LABORATORY_RECIPES_TRILINGUAL_V9.csv"),
            os.path.join(_CWD,
                         "VOYNICH_MASTER_LABORATORY_RECIPES.csv")]:
        if os.path.exists(ruta_csv):
            print(f"[38b] Ningún DataFrame de sesión sirvió; usando CSV en disco: {ruta_csv}")
            return pd.read_csv(ruta_csv)
    raise KeyError(
        "No se encontró un DataFrame con columnas folio/section/eva_original "
        "ni un CSV en disco. DataFrames en sesión: " +
        ", ".join(f"{n} {list(o.columns)}" for n, o in cands_df))


df = _cargar_df()
df = df[df["folio"].notna() & df["section"].notna()]
print(f"[38b] Líneas: {len(df)} | Folios: {df['folio'].nunique()} | "
      f"Secciones: {sorted(df['section'].astype(str).unique())}")

TERMINOS_SEMANTICOS = [
    ("extracto", ["extracto"]),
    ("raiz", ["raíz", "raiz", "radicular"]),
    ("oleo", ["óleo", "oleo"]),
    ("dosis", ["dosis", "dracma", "dosificada", "dosificado"]),
    ("polvo", ["polvo"]),
    ("coccion", ["decocción", "decoccion", "cocción", "coccion", "hervido"]),
    ("infusion", ["infusión", "infusion"]),
    ("macerado", ["macerado", "macerada"]),
    ("destilado", ["destilado", "destilada"]),
    ("semilla", ["semilla", "simiente"]),
    ("flor", ["flor", "floral"]),
    ("savia", ["savia", "jugo"]),
]


def _features_morfologicas(texto_eva):
    words = str(texto_eva).split()
    chars = str(texto_eva).replace(" ", "")
    n_w, n_c = max(len(words), 1), max(len(chars), 1)
    f1 = sum(1 for w in words if w.startswith(("4O", "4o", "qo"))) / n_w
    f2 = sum(1 for w in words if w.endswith(("89", "edy", "C9", "S9"))) / n_w
    f3 = sum(1 for w in words if w.endswith(("9", "y", "89"))) / n_w
    f4 = sum(1 for w in words if any(s in w for s in
             ("AM", "AN", "OR", "aiin", "ain", "or"))) / n_w
    f5 = sum(chars.count(c) for c in "CSKTPFktpf") / n_c
    f6 = float(np.mean([len(w) for w in words]) / 10.0) if words else 0.0
    return [f1, f2, f3, f4, f5, f6]


def _features_semanticas(texto_es):
    t = str(texto_es).lower()
    words = re.findall(r"[a-záéíóúñ]+", t)
    n = max(len(words), 1)
    out = []
    for _, variantes in TERMINOS_SEMANTICOS:
        c = sum(t.count(v) for v in variantes)
        out.append(c / n * 100.0)
    return out


folios, secciones, X_morf, X_sem, X_dial = [], [], [], [], []
for folio, grp in df.groupby("folio", sort=True):
    sec = grp["section"].iloc[0]
    eva = " ".join(grp["eva_original"].dropna().astype(str))
    es = " ".join(grp["formula_galenica_ES"].dropna().astype(str))
    if len(eva.split()) < 5:
        continue
    morf = _features_morfologicas(eva)
    folios.append(folio)
    secciones.append(sec)
    X_morf.append(morf)
    X_sem.append(_features_semanticas(es))
    X_dial.append([morf[0], morf[1]])

X_morf = np.array(X_morf, dtype=float)
X_sem = np.array(X_sem, dtype=float)
X_dial = np.array(X_dial, dtype=float)
y = np.array(secciones)
print(f"[38b] Folios con >=5 palabras: {len(y)}")
print("[38b] Folios por sección:")
for s, c in pd.Series(y).value_counts().items():
    print(f"    {s}: {c}")

# ------------------------------------------------------------------------------
# 2. Clasificador centroide-más-cercano, leave-one-out, sin sklearn
# ------------------------------------------------------------------------------
def _loo_centroide(X, y):
    """Devuelve accuracy LOO. Estandarización solo con el entreno."""
    n = len(y)
    aciertos = 0
    for i in range(n):
        mask = np.ones(n, dtype=bool)
        mask[i] = False
        Xtr, ytr = X[mask], y[mask]
        mu, sd = Xtr.mean(axis=0), Xtr.std(axis=0)
        sd = np.where(sd == 0, 1.0, sd)
        Ztr = (Xtr - mu) / sd
        z = (X[i] - mu) / sd
        clases = np.unique(ytr)
        centroides = {c: Ztr[ytr == c].mean(axis=0) for c in clases}
        pred = min(clases, key=lambda c: float(np.sum((z - centroides[c]) ** 2)))
        aciertos += int(pred == y[i])
    return aciertos / n


def _nulo_permutacion(X, y, n_perm=200, seed=42):
    rng = np.random.default_rng(seed)
    vals = []
    for _ in range(n_perm):
        vals.append(_loo_centroide(X, rng.permutation(y)))
    return np.array(vals)


def _evaluar(nombre, X, y, etiqueta):
    real = _loo_centroide(X, y)
    mayoria = pd.Series(y).value_counts(normalize=True).iloc[0]
    nulo = _nulo_permutacion(X, y, n_perm=_N_PERM)
    p = (np.sum(nulo >= real) + 1) / (len(nulo) + 1)
    print(f"\n[{etiqueta}] {nombre}")
    print(f"    Accuracy LOO:      {real*100:5.2f}%  (vs mayoría: {real*100-mayoria*100:+.2f} puntos)")
    print(f"    Mayoría (siempre la sección más común): {mayoria*100:5.2f}%")
    print(f"    Nulo por permutación ({_N_PERM}x): media {nulo.mean()*100:5.2f}% "
          f"± {nulo.std()*100:4.2f}% | p = {p:.4f}")
    return real, mayoria, p


print("\n" + "=" * 88)
print("TAREA A — Predecir la sección (6 secciones) solo con el texto del folio")
print("=" * 88)
_evaluar("MORFOLÓGICAS (6 del cuántico)", X_morf, y, "A")
_evaluar("SEMÁNTICAS (12 términos galénicos de tu traducción)", X_sem, y, "A")
_evaluar("DIALECTO SOLO (qo- + -edy)", X_dial, y, "A")

# ------------------------------------------------------------------------------
# 3. Tarea B — Las dos secciones más comunes (el par del paper, sin
#    nombres hardcodeados: en la sesión de Angel son Botanica_A /
#    Balneologica_B; en el CSV de Zenodo, Herbario / Balneoterapia)
# ------------------------------------------------------------------------------
_top2 = pd.Series(y).value_counts().index[:2].tolist()
mask_b = np.isin(y, _top2)
print("\n" + "=" * 88)
print(f"TAREA B — Solo {_top2[0]} vs {_top2[1]} (las dos secciones más comunes)")
if int(mask_b.sum()) >= 4 and len(np.unique(y[mask_b])) == 2:
    print(f"Folios: {int(mask_b.sum())} (mayoría {_top2[0]}: "
          f"{pd.Series(y[mask_b]).value_counts(normalize=True).iloc[0]*100:.1f}%)")
    print("=" * 88)
    _evaluar("MORFOLÓGICAS (6 del cuántico)", X_morf[mask_b], y[mask_b], "B")
    _evaluar("SEMÁNTICAS (12 términos galénicos de tu traducción)", X_sem[mask_b], y[mask_b], "B")
    _evaluar("DIALECTO SOLO (qo- + -edy)", X_dial[mask_b], y[mask_b], "B")
else:
    print("No hay dos secciones con folios suficientes para la tarea B; "
          "se omite (la tarea A ya cubre todas las secciones).")
    print("=" * 88)

print("\n" + "=" * 88)
print("LECTURA (la barra que importa es la MAYORÍA, no el nulo)")
print("  El nulo por permutación da ~1/n_clases porque al barajar las")
print("  etiquetas se pierde la estructura de clases; por eso casi todo")
print("  lo supera. La comparación honesta es contra predecir siempre la")
print("  sección más común, y contra DIALECTO SOLO.")
print("  - Si SEMÁNTICAS supera a la MAYORÍA y a DIALECTO, hay señal de")
print("    contenido. Ojo: los términos semánticos se derivan de los")
print("    mismos tokens EVA, así que heredan parte de la señal")
print("    morfológica; lo que separa este juego es que NO usa qo-/-edy.")
print("  - Si solo MORFOLÓGICAS / DIALECTO predicen y SEMÁNTICAS no, la")
print("    señal es dialectal, no semántica.")
print("  - Si nada supera a la MAYORÍA, el texto (tal como lo traduce el")
print("    motor) no predice la sección del folio.")
print("  - Muestra pequeña: 207 folios, con secciones de solo 7-9 folios;")
print("    una ganancia de pocos puntos sobre la mayoría es débil.")
print("=" * 88)
