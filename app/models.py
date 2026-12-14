"""Domain models for the toll-plaza operations dashboard (fictional data)."""
from typing import Literal

from pydantic import BaseModel

Prioridad = Literal["critica", "alta", "media", "baja"]
Estado = Literal["abierta", "en_curso", "resuelta"]


class Plaza(BaseModel):
    id: int
    nombre: str
    autopista: str
    carriles_totales: int
    carriles_abiertos: int
    tiempo_medio_s: int


class Incidencia(BaseModel):
    id: int
    plaza_id: int
    prioridad: Prioridad
    descripcion: str
    estado: Estado
    abierta_desde: str


class Resumen(BaseModel):
    plazas: int
    carriles_abiertos: int
    carriles_totales: int
    incidencias_criticas: int
    tiempo_medio_s: int
