# Correcciones de la versión 2 — Zenodo 23934095

**Registro:** 10.5281/zenodo.23934095
**Versión 1:** 2026-11-04
**Versión 2 (este paquete):** 2026-11-06, preparada por Hitch a petición de Angel Valdes
**Qué es:** corrección de los números y de la afirmación de traducción de la v1, con el código y los datos para reproducirla. La v1 no se borra: Zenodo conserva ambas versiones.

## 1. Números corregidos (todos re-ejecutados el 2026-11-06)

| Afirmación v1 | Valor corregido v2 | Fuente de la corrección |
|---|---|---|
| Clasificador cuántico 97.00% (±4.58%) / 95.00% | Ilustración **94.50% (±7.40%)**, dialecto Currier A/B **91.75% (±8.33%)**, p = 0.0099 | Outputs guardados en el notebook, celda 6 |
| Entropía EVA 9.42, ES 8.15, EN 8.08, ratio 0.86 | EVA **10.005 bits**, ES **5.628 bits**, EN **5.583 bits**, ratio **0.56** | Outputs guardados en el notebook, celda 12; re-calculado sobre el CSV |
| Control sintético < 5%, brecha > +94 puntos | Re-ejecución de Hitch: Voynich V8 **55.8% media por línea (54.8% ponderada por token)**, control sintético **59.2%**. **Corrida por Angel en su sesión (2026-11-06): Voynich 56.70% por línea (55.77% por token, n=2,272) frente a control 71.07% por línea (71.05% por token, n=2,238), brecha -14.37 puntos. El control queda por encima del Voynich.** | Celda 37 re-ejecutada con el mismo resolutor para ambos (celda 37b) |
| Monte Carlo Z > +3.5σ, p < 0.001 (en general) | Muestra CSV Zenodo (600 líneas): Z = +7.29, p = 0.001. Muestra voyEVA crudo (600 líneas): Z = +1.41, p = 0.095. **Resultado sensible a muestra/corpus** | Código crudo, project_v6_0 sección 36, re-ejecutado |
| Cobertura > 99.9% en el códice completo (5,133 líneas / 227 folios) | Cobertura V9.9 re-calculada: **99.97%** (29,538 / 29,548 tokens) sobre **4,130 líneas / 207 folios** mapeados. voyEVA.txt tiene 5,212 líneas | Output guardado, celda 10; CSV de Zenodo |
| Cobertura 100% en control Currier (9,042 tokens) | Se mantiene como cobertura por construcción, tras normalizar variantes (-86 → -89, -AD/-AJ/-AU → -AM, dígitos → -9) y añadir letras residuales al lexicón. No es evidencia independiente | Código crudo, secciones V5–V7 |

## 2. Por qué la cobertura no prueba traducción

La cobertura V9.9 se reproduce (99.97%), pero el mismo motor da:

- Palabras del Voynich revueltas dentro de cada línea: **100%**
- Cadenas aleatorias estilo EVA: **99.84%**
- Inglés, “the quick brown fox jumps over the lazy dog”: **100%**

Y con el resolutor V8, más estricto, el Voynich no supera al control sintético (ver tabla). La cobertura mide que casi cualquier cadena contiene un fragmento conocido del lexicón, no que la glosa asignada sea la correcta.

Además, la cobertura V8 es por token e independiente del orden: revolver las palabras de una línea no cambia su cobertura. Por eso la cobertura no puede probar sintaxis ni orden.

## 3. La celda 37 era asimétrica

En la celda 37 original, el Voynich se evaluaba con el resolutor completo —transpilación EVA→Currier, stemmer V7 y lexicón— mientras que al control sintético solo se le comprobaba la palabra cruda contra el lexicón, sin transpilación ni stemmer. Por eso daba 0% por construcción. El paper v1 (§4.3, punto 2) lo decía en una frase: “without forcing artificial transliterations”. La celda 37b corrige eso: un solo scorer, `resolve_desatomized_token_v8`, para los cuatro corpus.

## 4. Entropía: colapso de vocabulario, no conservación isomórfica

La traducción en español usa **140 palabras distintas**, frente a **5,949** en EVA (inglés: 122). Por eso la entropía cae de 10.005 a 5.628 bits. Un ratio de 0.56 no es “cercano a la unidad” ni prueba un mapeo biyectivo que preserve información.

## 5. Celda 45: cobertura puesta a mano

En el flujo crudo, la celda 45 escribía `"coverage_%": 99.9` literal en cada fila y añadía líneas de relleno inventadas (“Fórmula complementaria de decantado y extracción activa”, EVA `chol daiin cthol ar`) cuando se acababa el corpus. En el CSV publicado en Zenodo v1 **no hay líneas de relleno (0 detectadas)** y hay **9 filas con cobertura 0%** (líneas sin texto, p. ej. f49v y f67r2). En la v2 la cobertura se calcula antes del empaquetado y el relleno, si lo hay, se marca y no se cuenta. Ver `celdas/celda45b_correccion.py`.

## 6. Afirmación de traducción — lo que se retira y lo que queda

**Se retira:** que el manuscrito Voynich haya sido traducido de forma demostrada como manual SOP de farmacopea galénica, y que la cobertura, el clasificador cuántico, el Monte Carlo o la entropía lo demuestren.

**Queda:** un motor determinista y reproducible que asigna glosas galénicas a las líneas del Voynich, con su lexicón construido a mano, su transpilador EVA→Currier y su stemmer N-ario, más una hipótesis galénica sin validar. La prueba que le daría fuerza —predecir a ciegas la sección de un folio solo con el texto, sin ver la imagen, por encima del azar— ya se hizo el 2026-11-06 (celda 38b, ver §6b): la señal semántica existe, pero es débil y no se separa del dialecto Currier.

## 6b. Prueba ciega por folio — celda 38b (2026-11-06)

Un folio es una muestra: cada folio se predice con un modelo entrenado con los demás (leave-one-out), sin mezclar líneas del mismo folio entre entrenar y probar. Tres juegos de features por separado: morfológicas (6 del cuántico), semánticas (12 términos galénicos de la traducción) y dialecto solo (qo- + -edy). La barra que importa es la mayoría (predecir siempre la sección más común), no el nulo por permutación.

**Corrida de Hitch, CSV de Zenodo (207 folios, 6 secciones):** tarea A semánticas **63.29%** vs mayoría 56.04%, morfológicas 54.11%, dialecto 37.20%. Tarea B (Herbario vs Balneoterapia) semánticas **87.50%** vs mayoría 85.29%, morfológicas 75.74%, dialecto 69.85%. Señal semántica débil: +7.25 puntos en A y +2.21 en B sobre la mayoría, con secciones de solo 7–9 folios.

**Corrida de Angel en su sesión, `df_book_v3` (1,012 líneas, 40 folios, solo 2 secciones: Botanica_A 14 / Balneologica_B 26):** tarea A morfológicas **90.00%**, semánticas **92.50%**, dialecto solo **87.50%**, vs mayoría 65.00% (nulo por permutación ~50%, p = 0.0050). Esto **no** es una victoria de la semántica: el dialecto solo ya separa Botanica_A de Balneologica_B al 87.5% porque Balneologica_B es Currier B y Botanica_A es Currier A; las semánticas solo añaden 5 puntos sobre el dialecto (2 folios de 40). Además, esos 40 folios son la muestra con la que se calibró el clasificador cuántico, así que no es evidencia independiente. Los términos semánticos se derivan de los mismos tokens EVA, así que heredan parte de la señal morfológica.

**Tarea B en la sesión de Angel (38b v3, corrida por Angel el 2026-11-06):** morfológicas **90.00%**, semánticas **92.50%**, dialecto solo **87.50%**, vs mayoría 65.00% — idéntica a la tarea A, como era de esperar con solo 2 secciones: A y B son el mismo par contado dos veces, no un resultado nuevo. La v2 había crasheado con `IndexError` por nombres de sección fijos; la v3 lo corrige tomando las dos secciones más comunes de los datos.

## 7. Contenido del paquete v2

- `notebooks/VOYNICH_QUANTUM_DECODER_PRODUCTION_v4_CORREGIDO.ipynb` — notebook v3 original (15 celdas, intactas) + celda de corrección al inicio + celdas 16–19 (celda 37b y verificación).
- `data/VOYNICH_MASTER_LABORATORY_RECIPES_V2_CORREGIDO.csv` — CSV de Zenodo con `coverage_v99_recalculada_%`, `coverage_v8_simetrica_%`, `es_relleno`, `es_linea_vacia_sin_texto`.
- `celdas/celda37b_prueba_simetrica_v8.py` — prueba simétrica (ya entregada a Angel el 2026-11-06).
- `celdas/celda38b_prueba_ciega_folio.py` — prueba ciega por folio, v3 (corrida por Hitch en el CSV de Zenodo y por Angel en su sesión con `df_book_v3`; ver §6b).
- `celdas/celda45b_correccion.py` — empaquetado corregido.
- `corrected_numbers.json` — números re-calculados, con sus conteos.
- `ZENODO_METADATA_V2.json` — metadata propuesta para la v2 en Zenodo.
- `CORRECTIONS_V2_EN.md` — esta misma corrección en inglés.
- `README_V2.md` — cómo usar el paquete y cómo subirlo a Zenodo.
