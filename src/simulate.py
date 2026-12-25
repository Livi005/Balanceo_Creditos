"""Motor de simulación: cómo cada estudiante elige actividades."""

from __future__ import annotations

import random
from dataclasses import dataclass

from src.activities import ACTIVIDADES, Actividad
from src.profiles import PERFILES, Perfil


@dataclass
class Eleccion:
    actividad: Actividad
    utilidad: float


def utilidad(
    actividad: Actividad,
    credito: float,
    perfil: Perfil,
    memes_previos: int,
) -> float:
    """Calcula la utilidad percibida por un estudiante para una actividad."""
    u = perfil.alpha * (credito / actividad.esfuerzo) - perfil.beta * actividad.esfuerzo
    if actividad.categoria == "Meme":
        u -= perfil.gamma * memes_previos
    return u


def simular_estudiante(
    perfil: Perfil,
    creditos: dict[str, float],
    rng: random.Random | None = None,
    ruido: float = 0.0,
) -> list[str]:
    """
    Simula la elección de actividades de un estudiante.

    Estrategia: greedy por utilidad marginal, recalculando la saciedad
    de memes después de cada elección.

    Parámetros
    ----------
    perfil : Perfil
    creditos : dict[str, float]   créditos por actividad
    rng : random.Random, opcional  para reproducibilidad del ruido
    ruido : float                  desviación estándar de ruido en la utilidad
                                   (modela irracionalidad del estudiante)
    """
    if rng is None:
        rng = random.Random()

    tiempo_disponible = perfil.tiempo_max
    tiempo_usado = 0.0
    memes_hechos = 0
    seleccionadas: list[str] = []
    disponibles = list(ACTIVIDADES)

    while True:
        # Calcular utilidad marginal actual de cada actividad disponible
        candidatas: list[tuple[float, Actividad]] = []
        for act in disponibles:
            if tiempo_usado + act.esfuerzo > tiempo_disponible + 1e-9:
                continue
            u = utilidad(act, creditos[act.id], perfil, memes_hechos)
            if ruido > 0:
                u += rng.gauss(0, ruido)
            candidatas.append((u, act))

        if not candidatas:
            break

        # Elegir la de mayor utilidad (si es positiva)
        candidatas.sort(key=lambda x: x[0], reverse=True)
        mejor_u, mejor_act = candidatas[0]
        if mejor_u <= 0:
            break

        seleccionadas.append(mejor_act.id)
        tiempo_usado += mejor_act.esfuerzo
        disponibles.remove(mejor_act)
        if mejor_act.categoria == "Meme":
            memes_hechos += 1

    return seleccionadas


def resumir_seleccion(
    seleccionadas: list[str],
    creditos: dict[str, float],
) -> dict[str, float]:
    """Devuelve métricas agregadas de una selección."""
    from src.activities import ACTIVIDADES_POR_ID
    conteo = {"CP": 0, "TC": 0, "Feria": 0, "Extra": 0, "Clase": 0, "Meme": 0}
    for act_id in seleccionadas:
        conteo[ACTIVIDADES_POR_ID[act_id].categoria] += 1
    return {
        "total": len(seleccionadas),
        "ejercicios": conteo["CP"],
        "memes": conteo["Meme"],
        "ferias": conteo["Feria"],
        "tc": conteo["TC"],
        "creditos": sum(creditos[a] for a in seleccionadas),
    }