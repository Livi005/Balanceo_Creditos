"""
Solver ILP (Integer Linear Programming) para la decisión óptima del estudiante.

Compara con la heurística greedy de src/simulate.py.

Simplificación: la saciedad de memes (γ) se maneja post-hoc limitando a 1 meme.
En el informe se documenta como limitación y se propone como trabajo futuro
modelarla con variables por posición.
"""

from __future__ import annotations

import pulp

from src.activities import ACTIVIDADES, ACTIVIDADES_POR_ID
from src.profiles import PERFILES, Perfil
from src.simulate import resumir_seleccion


# ---------------------------------------------------------------------------
# Utilidad base (sin saciedad de memes)
# ---------------------------------------------------------------------------

def utilidad_base(esfuerzo: float, credito: float, perfil: Perfil) -> float:
    """Utilidad sin el término de saciedad."""
    return perfil.alpha * (credito / esfuerzo) - perfil.beta * esfuerzo


# ---------------------------------------------------------------------------
# Solver ILP
# ---------------------------------------------------------------------------

def simular_estudiante_ilp(
    perfil: Perfil,
    creditos: dict[str, float],
    max_memes: int = 1,
) -> list[str]:
    """
    Resuelve el problema de selección óptima con ILP.

    Variables: x[i] ∈ {0,1} → 1 si el estudiante elige la actividad i.
    Objetivo:  max Σ U_i · x_i
    Restricciones:
      - Σ e_i · x_i ≤ T (tiempo)
      - Σ x_i ≤ max_memes  para i en categoría "Meme"
    """
    prob = pulp.LpProblem("seleccion_estudiante", pulp.LpMaximize)

    # Variables binarias (API PuLP 3.x)
    x = {a.id: pulp.LpVariable(f"x_{a.id}", cat="Binary") for a in ACTIVIDADES}

    # Función objetivo
    prob += pulp.lpSum(
        utilidad_base(a.esfuerzo, creditos[a.id], perfil) * x[a.id]
        for a in ACTIVIDADES
    )

    # Restricción de tiempo
    prob += pulp.lpSum(a.esfuerzo * x[a.id] for a in ACTIVIDADES) <= perfil.tiempo_max

    # Restricción de memes (saciedad simplificada)
    memes = [a for a in ACTIVIDADES if a.categoria == "Meme"]
    if memes:
        prob += pulp.lpSum(x[a.id] for a in memes) <= max_memes

    # Resolver silenciosamente
    prob.solve(pulp.PULP_CBC_CMD(msg=False))

    # Extraer selección, descartando utilidades negativas
    seleccionadas = []
    for a in ACTIVIDADES:
        if x[a.id].value() == 1:
            if utilidad_base(a.esfuerzo, creditos[a.id], perfil) > 0:
                seleccionadas.append(a.id)
    return seleccionadas


# ---------------------------------------------------------------------------
# Simulación de todos los perfiles
# ---------------------------------------------------------------------------

def simular_todos_ilp(creditos: dict[str, float]) -> dict[str, dict]:
    """Corre los 3 perfiles con ILP y devuelve un resumen por perfil."""
    resultados = {}
    for nombre, perfil in PERFILES.items():
        seleccion = simular_estudiante_ilp(perfil, creditos)
        resumen = resumir_seleccion(seleccion, creditos)
        resumen["seleccionadas"] = seleccion
        resultados[nombre] = resumen
    return resultados


# ---------------------------------------------------------------------------
# Test rápido
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    from pathlib import Path
    import pandas as pd

    csv_path = Path("data/mejor_distribucion.csv")
    if csv_path.exists():
        df = pd.read_csv(csv_path)
        creditos = dict(zip(df["Actividad"], df["Créditos Asignados"]))
    else:
        creditos = {a.id: 50 for a in ACTIVIDADES}

    print("=== Simulación ILP con la mejor distribución ===")
    resultados = simular_todos_ilp(creditos)
    for nombre, res in resultados.items():
        print(f"\n{nombre}:")
        print(f"  Total:      {res['total']}")
        print(f"  Ejercicios: {res['ejercicios']}")
        print(f"  Ferias:     {res['ferias']}")
        print(f"  Memes:      {res['memes']}")
        print(f"  Créditos:   {res['creditos']}")