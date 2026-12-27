# Una posible lectura del Voynich, y la prueba que la puso en duda

**Angel Valdes** (Angel Valdes MX) — Investigador independiente, Estado de México, México  
angelvaldesmx.qzz.io · @angelvaldesmx · Edición corregida, diciembre de 2026  
Registro original: DOI 10.5281/zenodo.23934095 (versión 1, 2026-11-04)  
DOI de esta edición: 10.5281/zenodo.25678358  
Repositorio: https://github.com/angelvaldesmx/voynich-quantum-decoder

## Resumen

Se presenta un motor determinista que asigna glosas galénicas a las líneas del Manuscrito Voynich (Beinecke MS 408) y produce una lectura completa en español e inglés: 4,130 líneas / 207 folios mapeados y una edición facsimilar de 227 páginas con la lámina de Yale junto a la lectura propuesta. El motor resuelve el 99.97% de los tokens (29,538/29,548), pero esa cobertura no es evidencia de traducción: el mismo motor da 100% con las palabras revueltas y 99.84% con cadenas aleatorias estilo EVA. En la prueba simétrica contra un control sintético, el Voynich (56.70% por línea) no supera al control (71.07%). La entropía de la lectura (5.628 bits, 140 palabras distintas) frente a EVA (10.005 bits, 5,949 palabras) muestra colapso de vocabulario, no conservación de información. La prueba ciega por folio deja una señal semántica débil que no se separa del dialecto Currier. **Conclusión: esto es una posibilidad documentada y replicable, no una traducción demostrada.** Se retira la afirmación contraria de la versión 1.

**Palabras clave:** Manuscrito Voynich, Beinecke MS 408, corrección, reproducibilidad, controles sintéticos, morfología, farmacopea galénica (hipótesis sin validar).

## 1. Qué se afirmó y qué se corrige

La versión 1 (2026-11-04) afirmó que el códice es un manual de operaciones de laboratorio y farmacopea galénica, «demostrado» por un clasificador de kernel cuántico (97.00%), cobertura >99.9%, una brecha de especificidad >+94 puntos contra un control sintético, entropía con ratio 0.86 y Monte Carlo Z > +3.5σ.

Al re-ejecutar todo el 2026-11-06, cada número cambió o se cayó (tabla 1). Esta edición publica la corrección completa junto al trabajo original, sin borrarlo: la v1 queda en Zenodo como registro histórico.

**Tabla 1. Números corregidos (re-ejecutados 2026-11-06)**

| Afirmación v1 | Valor corregido |
|---|---|
| Cuántico 97.00% / 95.00% | Ilustración 94.50% (±7.40%), dialecto Currier A/B 91.75% (±8.33%), p = 0.0099 |
| Cobertura >99.9%, 5,133 líneas / 227 folios | 99.97% (29,538/29,548) sobre 4,130 líneas / 207 folios mapeados |
| Control sintético <5%, brecha >+94 | Simétrico: Voynich 56.70% vs control 71.07% por línea, brecha −14.37 |
| Entropía 9.42/8.15/8.08, ratio 0.86 | EVA 10.005, ES 5.628, EN 5.583 bits, ratio 0.56 |
| Monte Carlo Z > +3.5σ, p < 0.001 | Muestra CSV: Z = +7.29, p = 0.001. voyEVA crudo: Z = +1.41, p = 0.095 |

## 2. El sistema

Tres capas deterministas, sin modelos generativos:

1. **Clasificador de kernel cuántico de 6 cúbits** (PennyLane), un cúbit por rasgo morfológico del folio (tasas de `qo-`, `-edy`, `-y`, sufijos nasales, densidad consonántica, longitud media de token). Mide estructura morfológica; no lee significado.
2. **Transpilador EVA→Currier**: equivalencias entre la transcripción EVA y la notación analítica de Currier (p. ej. `qo-` → `4O-`, `-edy` → `-89`).
3. **Deconstructor morfológico N-ario + lexicón galénico** construido a mano: cada token se descompone en prefijo operador, raíz nuclear y sufijo de estado/medida, y cada pieza recibe una glosa farmacéutica fija («óleo», «extracto», «una dracma», «polvo tamizado»…).

La salida es una asignación de diccionario palabra por palabra. Ejemplo real, f1r: «Espíritu volátil / éter vegetal, del compuesto base, extracto de óleo, una dracma (medida base), polvo tamizado, esencia activa foliar».

## 3. Por qué parecía funcionar

La lectura es totalmente consistente en registro: 4,130 líneas que suenan a recetario alquímico sin salirse nunca del campo semántico. Esa uniformidad es el 99.97% de coherencia interna: el sistema no puede decir otra cosa.

El clasificador cuántico sí detecta estructura real: separa ilustración y dialecto Currier A/B por encima del azar (94.50% / 91.75%, p = 0.0099). Pero separar dialectos es un hecho morfológico conocido desde Currier; no valida ninguna glosa.

## 4. La prueba que lo puso en duda

### 4.1 Cobertura sin especificidad

La cobertura V9.9 se reproduce (99.97%), pero también: palabras revueltas dentro de cada línea, 100%; cadenas aleatorias estilo EVA, 99.84%; una frase en inglés, 100%. La cobertura mide que casi cualquier cadena contiene un fragmento conocido del lexicón. Y al ser por token e independiente del orden, no puede probar sintaxis.

### 4.2 La celda 37 era asimétrica

La «brecha de +94 puntos» venía de evaluar el Voynich con el resolutor completo y el control sintético solo contra el lexicón crudo, sin transpilación ni stemmer: 0% por construcción. Con un solo scorer para ambos (celda 37b), el Voynich da 56.70% por línea (55.77% por token, n = 2,272) y el control 71.07% (71.05% por token, n = 2,238). En otra corrida: 55.8% vs 59.2%. **El control queda por encima: no hay especificidad.**

### 4.3 Entropía: colapso, no conservación

La lectura en español usa 140 palabras distintas (inglés: 122) frente a 5,949 en EVA. Por eso la entropía cae de 10.005 a 5.628 bits (ratio 0.56). No es un mapeo biyectivo que preserve información; es un vocabulario pequeño aplicado a todo.

### 4.4 Monte Carlo sensible a la muestra

Z = +7.29, p = 0.001 sobre una muestra del CSV; Z = +1.41, p = 0.095 sobre voyEVA crudo. El resultado depende del corpus elegido y no sostiene la afirmación general de la v1.

### 4.5 Prueba ciega por folio

Predecir la sección de un folio solo con el texto (leave-one-out, celda 38b). CSV completo (207 folios, 6 secciones): semánticas 63.29% vs mayoría 56.04%, morfológicas 54.11%, dialecto 37.20%. Muestra de 40 folios, 2 secciones: semánticas 92.50%, morfológicas 90.00%, dialecto solo 87.50%, mayoría 65%. La semántica añade 5 puntos sobre el dialecto en una muestra que además calibró el clasificador. Señal débil, no separable del dialecto Currier.

### 4.6 Lo que se ve al leerlo entero

Sin verbos de acción, sin enfermedades ni pacientes, sin nombres de plantas pese a que cada folio del herbario dibuja una distinta. La astronomía no menciona luna, sol ni estrellas; el agua aparece 7 veces en todo el libro pese a las tinas de la balneoterapia. Un texto real cambiaría de vocabulario entre secciones; este no cambia nunca.

### 4.7 Detalle de producción

En el flujo crudo, una celda escribía la cobertura 99.9 literal y añadía líneas de relleno al acabarse el corpus. En el CSV publicado no hay relleno (0 detectadas) y hay 9 filas con cobertura 0%. En esta edición la cobertura se calcula y el relleno, si lo hay, se marca y no se cuenta.

## 5. Lo que queda

- Un motor determinista y reproducible, con código, datos y celdas de corrección abiertas.
- La edición facsimilar completa de 227 páginas y la lectura en texto, para revisión folio por folio.
- Una hipótesis galénica sin validar.
- Un caso documentado de sentido aparente: cómo la coherencia interna de un sistema puede llegar a 99.97% sin que eso pruebe desciframiento.

Lo que daría fuerza a la hipótesis —y no se ha logrado— es predecir a ciegas, por encima del dialecto y en folios nunca usados para calibrar, algo que el texto debería contener si la lectura fuera correcta.

## 6. Disponibilidad

Código, corpus, CSV maestro y corregido, edición facsimilar y celdas de prueba en el repositorio y en Zenodo (DOI 10.5281/zenodo.23934095). Si citas la lectura propuesta, cita también esta corrección.

## Referencias

1. Beinecke Rare Book and Manuscript Library, Yale University. *Voynich Manuscript (MS 408)*, colección digital e IIIF.
2. Currier, P. H. (1976). *New Research on the Voynich Manuscript*. NSA.
3. D'Imperio, M. E. (1978). *The Voynich Manuscript: An Elegant Enigma*. NSA.
4. Landini, G. & Zandbergen, R. *The European Voynich Alphabet (EVA) & IVTFF*. Voynich.nu.
5. Takahashi, T. (1999). *Complete Transliteration of the Voynich Manuscript in EVA Format*.
6. Schuld, M. & Killoran, N. (2019). Quantum Machine Learning in Feature Hilbert Spaces. *Phys. Rev. Lett.* 122, 040504.
7. Shannon, C. E. (1948). A Mathematical Theory of Communication. *Bell Syst. Tech. J.* 27, 379–423.
8. Valdes, A. (2026). Versión 1 de este trabajo. Zenodo. DOI 10.5281/zenodo.23934095.
