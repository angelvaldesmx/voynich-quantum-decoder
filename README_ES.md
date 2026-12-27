# Una posible lectura del Voynich, y la prueba que la puso en duda

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25678358.svg)](https://doi.org/10.5281/zenodo.25678358)
[![GitHub stars](https://img.shields.io/github/stars/angelvaldesmx/voynich-quantum-decoder?style=social)](https://github.com/angelvaldesmx/voynich-quantum-decoder/stargazers)
[![GitHub forks](https://img.shields.io/github/forks/angelvaldesmx/voynich-quantum-decoder?style=social)](https://github.com/angelvaldesmx/voynich-quantum-decoder/forks)
[![GitHub issues](https://img.shields.io/github/issues/angelvaldesmx/voynich-quantum-decoder)](https://github.com/angelvaldesmx/voynich-quantum-decoder/issues)
[![License: CC BY 4.0 / MIT](https://img.shields.io/badge/license-CC%20BY%204.0%20%2F%20MIT-blue.svg)](LICENSE.md)
[![Zenodo](https://img.shields.io/badge/Zenodo-227--page%20codex%20PDF-orange)](https://zenodo.org/records/25678358)


**Autor:** Angel Valdes (`@angelvaldesmx`)  
**Sitio:** [angelvaldesmx.qzz.io](https://angelvaldesmx.qzz.io)  
**Registro original:** [DOI 10.5281/zenodo.23934095](https://doi.org/10.5281/zenodo.23934095) (versión 1, 2026-11-04)  
**DOI de esta edición:** `10.5281/zenodo.25678358` (se reserva en Zenodo antes de publicar y se inyecta aquí, en el paper y en la cita)  
**Repositorio:** [github.com/angelvaldesmx/voynich-quantum-decoder](https://github.com/angelvaldesmx/voynich-quantum-decoder)  
**Esta edición:** corregida, diciembre de 2026. **No es una traducción demostrada del Manuscrito Voynich.**  
**Licencia:** CC BY 4.0 (textos y datos) / MIT (código)

[English version](README.md)

---

## Qué es esto, sin maquillaje

Construí un sistema que lee el Manuscrito Voynich (Beinecke MS 408) folio por folio y produce una lectura completa en español e inglés: **227 páginas facsimilares** con la lámina de Yale a un lado y la lectura propuesta al otro, sobre **4,130 líneas / 207 folios** mapeados.

El sistema marcaba **99.97% de coherencia interna** (29,538 de 29,548 tokens resueltos). Parecía una solución.

Luego hice lo que casi nadie hace con su propia «solución»: la probé contra controles. **Ahí se cayó la especificidad.** Con el mismo resolutor para ambos corpus, el Voynich dio **56.70% por línea** y un control sintético dio **71.07%**. El control quedó por encima.

Por eso publico el expediente completo: la hipótesis, la lectura entera, el código, los datos y la prueba que la puso en duda. Que cualquiera lo abra y juzgue.

## Lo que se retira y lo que queda

**Se retira** la afirmación de la versión 1: que el Voynich haya sido traducido de forma demostrada como manual de farmacopea galénica, y que la cobertura, el clasificador cuántico, el Monte Carlo o la entropía lo demuestren.

**Queda:**

- Un motor determinista y reproducible (sin modelos generativos) que asigna glosas galénicas a las líneas del Voynich: transpilador EVA→Currier, deconstructor morfológico N-ario y lexicón construido a mano.
- Una edición facsimilar completa de 227 páginas, línea por línea, para que la lectura propuesta se pueda revisar contra cada lámina.
- Una hipótesis galénica **sin validar**: es una posibilidad documentada, no una traducción probada.
- Un caso replicable de cómo un sistema puede producir sentido aparente durante miles de líneas sin que eso pruebe que descifró nada.

## Los números, corregidos

Todos re-ejecutados el 2026-11-06. Detalle completo en [`docs/CORRECCIONES_V2.md`](docs/CORRECCIONES_V2.md) y [`docs/corrected_numbers.json`](docs/corrected_numbers.json).

| Afirmación v1 | Valor corregido |
|---|---|
| Clasificador cuántico 97.00% / 95.00% | Ilustración **94.50% (±7.40%)**, dialecto Currier A/B **91.75% (±8.33%)**, p = 0.0099 |
| Cobertura >99.9% en 5,133 líneas / 227 folios | **99.97%** (29,538/29,548 tokens) sobre **4,130 líneas / 207 folios** mapeados |
| Control sintético <5%, brecha >+94 puntos | Prueba simétrica: Voynich **56.70%** vs control **71.07%** por línea (brecha **−14.37**). En otra corrida: 55.8% vs 59.2%. **Sin especificidad** |
| Entropía ratio 0.86, «conservación isomórfica» | EVA 10.005 bits, ES 5.628, EN 5.583, ratio **0.56**. La lectura usa **140 palabras** distintas contra 5,949 en EVA: colapso de vocabulario |
| Monte Carlo Z > +3.5σ, p < 0.001 | Sensible a la muestra: Z = +7.29, p = 0.001 (CSV) vs Z = +1.41, p = 0.095 (voyEVA crudo) |

### Por qué la cobertura no prueba traducción

El mismo motor que da 99.97% sobre el Voynich da **100%** con las palabras de cada línea revueltas, **99.84%** con cadenas aleatorias estilo EVA y **100%** con una frase en inglés. La cobertura mide que casi cualquier cadena contiene un fragmento conocido del lexicón, no que la glosa asignada sea la correcta. Además es independiente del orden: no puede probar sintaxis.

La prueba original contra el control sintético (celda 37) era **asimétrica**: al Voynich se le aplicaba el resolutor completo y al control solo se le comprobaba la palabra cruda. Por eso daba 0% por construcción. La celda 37b lo corrige con un solo scorer para todos los corpus, y el resultado es el de la tabla.

### La prueba ciega por folio

Predecir la sección de un folio solo con el texto, sin ver la imagen (leave-one-out, celda 38b):

- Sobre el CSV completo (207 folios, 6 secciones): rasgos semánticos **63.29%** vs mayoría 56.04%. Señal débil.
- En una muestra de 40 folios y 2 secciones: semánticas 92.50% vs mayoría 65%, pero el **dialecto Currier solo ya da 87.50%**. La semántica añade 5 puntos (2 folios de 40) y la muestra es la misma con la que se calibró el clasificador. No es evidencia independiente.

### Lo que se ve al leer la edición completa

La lectura es consistente en registro: todo suena a recetario alquímico-farmacéutico, sin salirse nunca del campo semántico. Esa uniformidad producía el 99.97%.

Pero un texto real cambiaría de vocabulario entre una planta, una rueda zodiacal y una tina de baño. Este no cambia nunca: no hay verbos de acción («hierve», «añade», «toma»), ni enfermedades, ni nombres de plantas, y la sección astronómica no habla de luna ni estrellas. Es un diccionario farmacéutico aplicado con disciplina total. Esa disciplina es a la vez su fuerza aparente y su límite.

## Contenido

```text
├── README.md / README_ES.md          # Este expediente (EN / ES)
├── requirements.txt
├── generate_release.py               # Compila libros y empaqueta el release
├── notebooks/
│   ├── VOYNICH_CODICE_COMPLETO_FACSIMILAR_YALE_V9.pdf   # Edición facsimilar, 227 páginas
│   └── VOYNICH_QUANTUM_DECODER_PRODUCTION_v3.ipynb      # Notebook original v3
├── data/
│   ├── voyEVA.txt / C-D_ivtff_0d.txt                    # Corpus EVA y Currier
│   ├── VOYNICH_MASTER_LABORATORY_RECIPES.csv            # 4,130 líneas EVA/ES/EN
│   └── VOYNICH_MASTER_LABORATORY_RECIPES_V2_CORREGIDO.csv
├── docs/
│   ├── VOYNICH_PAPER_ANGEL_VALDES.md / .pdf             # Paper corregido (ES)
│   ├── VOYNICH_PAPER_ANGEL_VALDES_EN.md / .pdf          # Paper corregido (EN)
│   ├── CORRECCIONES_V2.md / CORRECTIONS_V2_EN.md        # Corrección completa
│   ├── corrected_numbers.json
│   ├── VOYNICH_LIBRO_COMPLETO_5133_LINEAS_ES_EN.txt     # Lectura completa en texto
│   └── VOYNICH_RECETARIO_CON_IMAGENES.md
└── celdas/
    ├── celda37b_prueba_simetrica_v8.py     # Prueba simétrica contra control
    ├── celda38b_prueba_ciega_folio.py      # Prueba ciega por folio
    └── celda45b_correccion.py              # Empaquetado con cobertura calculada
```

## Reproducir

```bash
python3 -m venv quantum_env && source quantum_env/bin/activate
pip install -r requirements.txt
jupyter nbconvert --to notebook --execute --inplace notebooks/VOYNICH_QUANTUM_DECODER_PRODUCTION_v3.ipynb
python3 generate_release.py
```

Las celdas de corrección (`celdas/`) se ejecutan sobre el CSV maestro y reproducen los números de la tabla.

## Citar

> Valdes, A. (2026). *Una posible lectura del Voynich, y la prueba que la puso en duda* (edición corregida). Zenodo. https://doi.org/10.5281/zenodo.25678358

Si citas la lectura propuesta, cita también la corrección. La versión 1 queda en Zenodo como registro histórico; esta edición la corrige, no la esconde.
