"""Definición de las actividades evaluativas y sus esfuerzos estimados."""

from dataclasses import dataclass
from typing import Literal

Categoria = Literal["CP", "TC", "Feria", "Extra", "Clase", "Meme"]


@dataclass(frozen=True)
class Actividad:
    id: str
    nombre: str
    esfuerzo: float          # horas estimadas
    categoria: Categoria
    peso_educativo: float    # 0-1, cuánto aporta al aprendizaje


ACTIVIDADES: list[Actividad] = [
    # Ejercicios de clase práctica (alto valor educativo, bajo esfuerzo)
    Actividad("Ejercicios_CP01", "Ejercicios CP01", 1.5, "CP", 1.0),
    Actividad("Ejercicios_CP02", "Ejercicios CP02", 1.5, "CP", 1.0),
    Actividad("Ejercicios_CP03", "Ejercicios CP03", 1.5, "CP", 1.0),
    Actividad("Ejercicios_CP04", "Ejercicios CP04", 1.5, "CP", 1.0),
    Actividad("Ejercicios_CP05", "Ejercicios CP05", 1.5, "CP", 1.0),
    Actividad("Ejercicios_CP06", "Ejercicios CP06", 1.5, "CP", 1.0),

    # Trabajos de curso
    Actividad("Hacer_TC", "Hacer TC", 3.5, "TC", 0.9),
    Actividad("Resolver_TC", "Resolver TC", 4.0, "TC", 0.9),
    Actividad("Exponer_TC", "Exponer TC", 1.0, "TC", 0.8),

    # Ferias (alto valor, alto esfuerzo)
    Actividad("Feria_Flotante", "Feria Flotante", 4.0, "Feria", 0.9),
    Actividad("Feria_Errores", "Feria Errores", 4.0, "Feria", 0.9),
    Actividad("Feria_Sistemas", "Feria Sistemas", 4.0, "Feria", 0.9),
    Actividad("Feria_Interpolacion", "Feria Interpolación", 4.0, "Feria", 0.9),
    Actividad("Feria_Combinada", "Feria Combinada", 4.5, "Feria", 0.95),

    # Tareas extra
    Actividad("Tarea_Extra1", "Tarea Extra 1", 3.0, "Extra", 0.6),
    Actividad("Tarea_Extra2", "Tarea Extra 2", 3.5, "Extra", 0.6),

    # Participación en clase
    Actividad("Participar_Clase", "Participar en Clase", 0.5, "Clase", 0.5),
    Actividad("Detectar_Errores", "Detectar Errores", 1.0, "Clase", 0.7),

    # Actividades lúdicas (bajo valor educativo)
    Actividad("Hacer_Meme", "Hacer Meme", 0.3, "Meme", 0.1),
    Actividad("Hacer_Chiste", "Hacer Chiste", 0.3, "Meme", 0.1),
]

ACTIVIDADES_POR_ID = {a.id: a for a in ACTIVIDADES}
IDS_ACTIVIDADES = [a.id for a in ACTIVIDADES]