"""
Comparación estadística entre la heurística greedy y el solver ILP.

Corre N distribuciones aleatorias, simula con ambos métodos y reporta:
  - Diferencia promedio en ejercicios, ferias, memes, créditos
  - Ratio ILP / greedy por métrica
  - Test t de Welch
"""

from __future__ import annotations

import random
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from src.activities import ACTIVIDADES, ACTIVIDADES_POR_ID
from src.optimize import generar_creditos_controlados
from src.profiles import PERFILES
from src.simulate import resumir_seleccion, simular_estudiante
from src.simulate_ilp import simular_estudiante_ilp


# ---------------------------------------------------------------------------
# Comparación por perfil
# ---------------------------------------------------------------------------

def simular_par(
    creditos: dict[str, float],
    rng: random.Random,
) -> dict[str, dict]:
    """Corre greedy e ILP para los 3 perfiles y devuelve resúmenes."""
    fila = {}
    for nombre, perfil in PERFILES.items():
        # Greedy
        sel_g = simular_estudiante(perfil, creditos, rng, ruido=0.0)
        res_g = resumir_seleccion(sel_g, creditos)

        # ILP
        sel_i = simular_estudiante_ilp(perfil, creditos)
        res_i = resumir_seleccion(sel_i, creditos)

        for metrica in ["total", "ejercicios", "ferias", "memes", "creditos"]:
            fila[f"{nombre}_{metrica}_greedy"] = res_g[metrica]
            fila[f"{nombre}_{metrica}_ilp"] = res_i[metrica]
    return fila


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main(n: int = 100, seed: int = 42) -> None:
    rng = random.Random(seed)
    filas = []

    print(f"🔄 Corriendo {n} distribuciones aleatorias (greedy + ILP)...")
    for k in range(n):
        creditos = generar_creditos_controlados(rng)
        filas.append(simular_par(creditos, rng))
        if (k + 1) % 10 == 0:
            print(f"  {k + 1}/{n}")

    df = pd.DataFrame(filas)

    # --- Resumen por métrica ---
    metricas = ["total", "ejercicios", "ferias", "memes", "creditos"]
    resumen = []
    for m in metricas:
        g_cols = [f"{p}_{m}_greedy" for p in PERFILES]
        i_cols = [f"{p}_{m}_ilp" for p in PERFILES]
        g = df[g_cols].to_numpy().sum(axis=1)
        i = df[i_cols].to_numpy().sum(axis=1)

        t, p = stats.ttest_rel(i, g)
        ratio = float(np.mean(i) / np.mean(g)) if np.mean(g) else float("nan")

        resumen.append({
            "metrica": m,
            "greedy_media": float(np.mean(g)),
            "ilp_media": float(np.mean(i)),
            "delta": float(np.mean(i) - np.mean(g)),
            "ratio_ilp_greedy": ratio,
            "p_valor": float(p),
            "significativo_95": p < 0.05,
        })

    resumen_df = pd.DataFrame(resumen)
    print("\n=== Comparación greedy vs. ILP ===")
    print(resumen_df.to_string(index=False))

    out = Path("data/comparacion_greedy_ilp.csv")
    resumen_df.to_csv(out, index=False)
    print(f"\n✅ Guardado en {out}")

    df.to_csv("data/comparacion_greedy_ilp_raw.csv", index=False)
    print("✅ Datos crudos en data/comparacion_greedy_ilp_raw.csv")


if __name__ == "__main__":
    main(n=100, seed=42)