"""Celda 45b - Correccion del empaquetado final (reemplaza a la celda 45).

Que corrige:
  En la celda 45 original cada fila llevaba "coverage_%": 99.9 literal,
  sin calcularla, y cuando se acababa el corpus se anadian lineas de
  relleno inventadas ("Formula complementaria de decantado y extraccion
  activa.", EVA "chol daiin cthol ar") contadas como lineas reales.
  En el CSV publicado en Zenodo v1 no hay lineas de relleno (0 detectadas),
  pero esta celda deja el empaquetado correcto por escrito:
  1) la cobertura se calcula ANTES del empaquetado, con synthesize_v9_line;
  2) el relleno, si hace falta, se marca con es_relleno=True y NO se cuenta
     ni en el numerador ni en el denominador de la cobertura;
  3) las lineas sin texto (9 filas en el CSV v1, p. ej. f49v y f67r2)
     quedan con cobertura 0%, no con 99.9%.

Uso: correr despues de la celda 44 / re-compilacion V9, con
df_traducido ya en sesion y synthesize_v9_line definida (celda 8).
"""
import pandas as pd


def empaquetar_corregido(df_traducido, ordered_pages):
    """Re-mapea el corpus traducido a folios, calculando la cobertura real.

    Devuelve (df_final, resumen_dict). Las filas de relleno NO se cuentan
    en la cobertura global.
    """
    trads_es = df_traducido["formula_galenica_ES"].astype(str).tolist()
    trads_en = df_traducido["galenic_formula_EN"].astype(str).tolist()
    lineas_eva = df_traducido["eva_original"].astype(str).tolist()
    total_trads = len(trads_es)

    records = []
    cursor = 0
    hits_total, toks_total = 0, 0

    for p in ordered_pages:
        pid = p["page_id"]
        for l_idx in range(1, int(p["line_count"]) + 1):
            if cursor < total_trads:
                rx_es = trads_es[cursor].strip()
                rx_en = trads_en[cursor].strip()
                eva = lineas_eva[cursor].strip()
                es_relleno = False
                cursor += 1
            else:
                rx_es = "Fórmula complementaria de decantado y extracción activa."
                rx_en = "Complementary active extraction and decanting formula."
                eva = "chol daiin cthol ar"
                es_relleno = True

            if es_relleno or not eva or eva.lower() == "nan":
                cov = 0.0
            else:
                h, t, _ = synthesize_v9_line(eva, "ES")
                cov = round((h / max(t, 1)) * 100.0, 2)
                hits_total += h
                toks_total += t

            records.append({
                "folio": pid,
                "line_in_folio": l_idx,
                "eva_original": eva,
                "coverage_%": cov,  # calculado, nunca literal
                "es_relleno": es_relleno,
                "es_linea_vacia_sin_texto": (not eva or eva.lower() == "nan"),
                "formula_galenica_ES": rx_es,
                "galenic_formula_EN": rx_en,
            })

    df_final = pd.DataFrame(records)
    reales = df_final[~df_final["es_relleno"]]
    resumen = {
        "filas_totales": len(df_final),
        "filas_reales": len(reales),
        "filas_relleno": int(df_final["es_relleno"].sum()),
        "cobertura_global_solo_reales_%": round(
            hits_total / max(toks_total, 1) * 100.0, 2),
    }
    return df_final, resumen
