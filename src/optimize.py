"""Búsqueda de la mejor distribución de créditos."""

from __future__ import annotations

import random

import pandas as pd

from src.activities import ACTIVIDADES, IDS_ACTIVIDADES
from src.profiles import PERFILES
from src.simulate import resumir_seleccion, simular_estudiante


def generar_creditos_controlados(rng: random.Random) -> dict[str, float]:
    """Genera créditos aleatorios respetando restricciones por categoría."""
    creditos = {}
    for act in ACTIVIDADES:
        if act.categoria == "Meme":
            creditos[act.id] = rng.randint(1, 25)
        elif act.categoria == "Clase":
            creditos[act.id] = rng.randint(10, 40)
        else:
            creditos[act.id] = rng.randint(20, 100)
    return creditos


def evaluar_distribucion(
    creditos: dict[str, float],
    rng: random.Random,
    ruido: float = 0.0,
) -> dict[str, float]:
    """Evalúa una distribución corriendo los 3 perfiles."""
    resultado = {"creditos": creditos}
    suma_ej = 0
    for nombre, perfil in PERFILES.items():
        seleccion = simular_estudiante(perfil, creditos, rng, ruido)
        resumen = resumir_seleccion(seleccion, creditos)
        for k, v in resumen.items():
            resultado[f"{nombre}_{k}"] = v
        suma_ej += resumen["ejercicios"]
    resultado["suma_ejercicios"] = suma_ej

    # Métrica de valor educativo total (ponderada por peso educativo)
    from src.activities import ACTIVIDADES_POR_ID
    valor = 0.0
    for nombre in PERFILES:
        # Necesitamos volver a simular o guardar la selección; simplificamos:
        pass
    return resultado


def buscar_mejor_distribucion(
    n_iter: int = 1000,
    seed: int = 42,
    ruido: float = 0.0,
) -> tuple[dict[str, float], pd.DataFrame]:
    """Corre n_iter simulaciones y devuelve la mejor y el histórico."""
    rng = random.Random(seed)
    filas = []
    for _ in range(n_iter):
        creditos = generar_creditos_controlados(rng)
        fila = evaluar_distribucion(creditos, rng, ruido)
        filas.append(fila)

    df = pd.DataFrame(filas)

    # Criterio: maximizar ejercicios totales, desempatar por menos memes
    df = df.sort_values(
        by=["suma_ejercicios", "Barco_memes", "Media_memes", "Brillante_memes"],
        ascending=[False, True, True, True],
    ).reset_index(drop=True)

    mejor = df.iloc[0]["creditos"]
    return mejor, df

if __name__ == "__main__":
    import pandas as pd
    from src.simulate import resumir_seleccion, simular_estudiante
    from src.profiles import PERFILES
    from src.activities import IDS_ACTIVIDADES

    print("🔄 Corriendo 1000 simulaciones Monte Carlo...")
    mejor, df = buscar_mejor_distribucion(n_iter=1000, seed=42)

    # Guardar resultados
    df.to_csv("data/resultados_simulacion.csv", index=False)

    # Guardar la mejor distribución
    df_mejor = pd.DataFrame(
        [(k, v) for k, v in mejor.items()],
        columns=["Actividad", "Créditos Asignados"],
    )
    df_mejor.to_csv("data/mejor_distribucion.csv", index=False)

    print(f"✅ Mejor distribución guardada.")
    print(df_mejor.to_string(index=False))