# ==============================================================================
# 37b. PRUEBA DE ESPECIFICIDAD SIMÉTRICA (V8) — corrección de la celda 37
# Versión 2 (2026-11-06): corrige el error "Falta 'df_full_codex' en la sesión"
# ==============================================================================
# Qué corrige:
#   En la celda 37 el Voynich se evalúa con el resolutor completo
#   (transpilación EVA->Currier + stemmer V7 + lexicón), mientras que al
#   control sintético se le evalúa directo, sin transpilación ni stemmer.
#   Por eso el control da 0% por construcción, no por especificidad.
#   Aquí TODOS los corpus pasan por la MISMA función,
#   resolve_desatomized_token_v8, palabra por palabra.
#
# Cómo se corre:
#   - Como celda de notebook, en la misma sesión donde ya corrieron las
#     celdas 1-37, o
#   - Como script standalone:  python3 celda37b_prueba_simetrica_v8.py
#     En ese caso el archivo CARGA SOLO el memoria_celdas.pkl que esté
#     en la misma carpeta que este script (o en el directorio de trabajo).
#     No necesita PennyLane ni sklearn.
#
# Qué reporta:
#   Cobertura media por línea, tasa de aciertos por token y tasa de
#   bloques atómicos para: Voynich real, control sintético, Voynich con
#   palabras revueltas dentro de cada línea, y Voynich con palabras
#   revueltas entre líneas (misma distribución de palabras, sin estructura).
#   Si el motor discrimina de verdad, el Voynich debe quedar muy por
#   encima de los tres controles; si los controles quedan cerca del
#   Voynich, la cobertura no está midiendo traducción, solo que casi
#   cualquier cadena contiene un fragmento conocido.
# ==============================================================================

import os
import re
import pickle
import numpy as np
import pandas as pd

_NECESARIOS = ["df_full_codex", "resolve_desatomized_token_v8",
               "generate_synthetic_non_medical_control"]


def _faltan():
    return [n for n in _NECESARIOS if n not in globals()]


def _cargar_sesion_pkl():
    """Carga memoria_celdas.pkl si hace falta. Devuelve (ruta, qué se cargó).

    Busca el .pkl en: la carpeta de este script, el directorio de trabajo
    y la carpeta del proyecto de Angel (/root/downloads/voynich-v4/v6).
    Prueba primero dill.load_session (así lo guardan las celdas 37-44) y
    luego pickle.load por si el .pkl es el diccionario que guarda la
    celda 45 (ese NO trae las funciones, solo los DataFrames).
    """
    if not _faltan():
        return None, "sesión ya en memoria, no hizo falta cargar el .pkl"

    candidatos = []
    try:
        candidatos.append(os.path.join(
            os.path.dirname(os.path.abspath(__file__)), "memoria_celdas.pkl"))
    except NameError:
        pass
    candidatos.append(os.path.join(os.getcwd(), "memoria_celdas.pkl"))
    candidatos.append("/root/downloads/voynich-v4/v6/memoria_celdas.pkl")
    # Sin duplicados, en orden, solo los que existen
    vistos, rutas = set(), []
    for r in candidatos:
        if r and r not in vistos and os.path.exists(r):
            vistos.add(r)
            rutas.append(r)

    for ruta in rutas:
        # 1) dill (celdas 37-44 guardan la sesión completa con dill)
        try:
            import dill
            dill.load_session(ruta)
            if not _faltan():
                return ruta, "sesión dill cargada"
        except Exception:
            pass
        # 2) pickle dict (la celda 45 guarda un dict, no una sesión)
        try:
            with open(ruta, "rb") as f:
                payload = pickle.load(f)
            if isinstance(payload, dict):
                globals().update(payload)
                if not _faltan():
                    return ruta, "diccionario pickle cargado"
                return ruta, (
                    "diccionario pickle cargado, pero solo trae "
                    f"{sorted(payload.keys())} (sin funciones)")
        except Exception:
            pass

    return None, f"no se pudo cargar la sesión; .pkl buscados: {rutas or 'ninguno encontrado'}"


# ------------------------------------------------------------------------------
# 0. Recuperación automática de la sesión (ESTO era lo que faltaba en la v1:
#    la versión anterior solo comprobaba si las variables existían, pero
#    nunca cargaba el .pkl, así que como script standalone siempre fallaba)
# ------------------------------------------------------------------------------
_ruta_pkl, _info_pkl = _cargar_sesion_pkl()
print(f"[37b] Sesión: {_info_pkl}" + (f" ({_ruta_pkl})" if _ruta_pkl else ""))

_faltantes = _faltan()
if _faltantes:
    raise NameError(
        "Faltan en la sesión: " + ", ".join(_faltantes) + ". "
        "El .pkl que se encontró no trae las funciones (probablemente es "
        "el diccionario de la celda 45, que solo guarda DataFrames). "
        "Solución: corre este archivo como celda dentro del notebook "
        "después de las celdas 1-37, o vuelve a correr la celda 37 en la "
        "misma sesión para que dill guarde la sesión completa en "
        "memoria_celdas.pkl y luego corre este script."
    )

# ------------------------------------------------------------------------------
# 1. UN SOLO SCORER PARA TODOS LOS CORPUS (aquí está la corrección)
# ------------------------------------------------------------------------------
def score_corpus_simétrico(lines):
    """Pasa cada palabra por resolve_desatomized_token_v8, sin excepciones.

    Devuelve: (cobertura media por línea %, aciertos por token %,
               bloques atómicos por token %, n_tokens)
    """
    line_coverages = []
    atomic_hits_total, valid_hits_total, tokens_total = 0, 0, 0

    for line in lines:
        words = [w for w in str(line).split() if len(w) >= 2]
        if not words:
            continue
        line_hits = 0
        for w in words:
            tokens_total += 1
            is_atom, is_hit, _ = resolve_desatomized_token_v8(w, "ES")
            if is_atom:
                atomic_hits_total += 1
            if is_hit:
                valid_hits_total += 1
                line_hits += 1
        line_coverages.append((line_hits / len(words)) * 100.0)

    cov = np.array(line_coverages)
    return (
        float(cov.mean()),
        (valid_hits_total / max(tokens_total, 1)) * 100.0,
        (atomic_hits_total / max(tokens_total, 1)) * 100.0,
        tokens_total,
    )

# ------------------------------------------------------------------------------
# 2. LOS CUATRO CORPUS, CON LA MISMA MUESTRA DEL VOYNICH QUE LA CELDA 37
# ------------------------------------------------------------------------------
rng = np.random.default_rng(7)

voy_sample_lines = (
    df_full_codex["eva_original"].dropna().sample(n=300, random_state=42).tolist()
)
ctrl_sample_lines = generate_synthetic_non_medical_control(n_lines=300, seed=42)

# Control 2: mismas palabras del Voynich, revueltas DENTRO de cada línea.
# Rompe el orden, conserva el vocabulario de cada línea.
shuffled_within_lines = []
for line in voy_sample_lines:
    words = str(line).split()
    rng.shuffle(words)
    shuffled_within_lines.append(" ".join(words))

# Control 3: mismas palabras del Voynich, revueltas ENTRE líneas.
# Conserva la distribución global de palabras, rompe toda estructura de línea.
all_words = [w for line in voy_sample_lines for w in str(line).split()]
rng.shuffle(all_words)
shuffled_across_lines, _i = [], 0
for line in voy_sample_lines:
    n = len(str(line).split())
    shuffled_across_lines.append(" ".join(all_words[_i:_i + n]))
    _i += n

# ------------------------------------------------------------------------------
# 3. EVALUACIÓN Y REPORTE
# ------------------------------------------------------------------------------
resultados = {}
for etiqueta, corpus in [
    ("Voynich real", voy_sample_lines),
    ("Control sintético", ctrl_sample_lines),
    ("Voynich revuelto dentro de línea", shuffled_within_lines),
    ("Voynich revuelto entre líneas", shuffled_across_lines),
]:
    cov_media, aciertos, atomicos, n_tok = score_corpus_simétrico(corpus)
    resultados[etiqueta] = (cov_media, aciertos, atomicos)
    print(f"{etiqueta:36s} cobertura/línea {cov_media:6.2f}% | "
          f"aciertos/token {aciertos:6.2f}% | atómicos {atomicos:5.2f}% | n={n_tok}")

voy_cov = resultados["Voynich real"][0]
print("=" * 88)
for etiqueta in ["Control sintético",
                 "Voynich revuelto dentro de línea",
                 "Voynich revuelto entre líneas"]:
    brecha = voy_cov - resultados[etiqueta][0]
    print(f"Brecha Voynich vs. {etiqueta:36s}: {brecha:+6.2f} puntos")
print("=" * 88)
print("Lectura: con el criterio de la celda 37 (control < 15% y brecha amplia),")
print("la especificidad solo se sostiene si TODOS los controles quedan bajos.")
print("Si el Voynich revuelto queda cerca del real, la cobertura no depende")
print("del orden ni del contenido, sino del lexicón.")

# ------------------------------------------------------------------------------
# 4. NOTA PARA LA CELDA 45 (no es código, es la corrección pendiente)
# ------------------------------------------------------------------------------
# En celda45 la cobertura se escribe a mano: "coverage_%": 99.9 (línea 152),
# y cuando se acaba el corpus se añaden líneas de relleno inventadas
# ("Fórmula complementaria de decantado y extracción activa",
#  EVA "chol daiin cthol ar", líneas 135-137).
# Para que la cobertura vuelva a ser una medición y no un literal:
#   a) calcular coverage_% con score_corpus_simétrico sobre las líneas
#      reales traducidas, antes del empaquetado final;
#   b) marcar las líneas de relleno con un campo "relleno": True y NO
#      contarlas en el numerador ni en el denominador de la cobertura.
# ------------------------------------------------------------------------------
