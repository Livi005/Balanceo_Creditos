"""Perfiles de estudiantes con sus parámetros de comportamiento."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Perfil:
    nombre: str
    alpha: float          # sensibilidad al crédito
    beta: float           # aversión al esfuerzo
    gamma: float          # saciedad de memes
    tiempo_max: float     # horas disponibles


PERFILES: dict[str, Perfil] = {
    "Barco": Perfil(
        nombre="Barco",
        alpha=1.0,
        beta=3.0,
        gamma=5.0,
        tiempo_max=10.0,
    ),
    "Media": Perfil(
        nombre="Media",
        alpha=1.0,
        beta=1.5,
        gamma=2.0,
        tiempo_max=20.0,
    ),
    "Brillante": Perfil(
        nombre="Brillante",
        alpha=1.0,
        beta=0.4,
        gamma=0.5,
        tiempo_max=35.0,
    ),
}