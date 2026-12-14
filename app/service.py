"""Business logic: reads the embedded seed data and computes dashboard figures."""
import csv
import io
import json
from pathlib import Path
from typing import List

from app.models import Incidencia, Plaza, Resumen

SEED_FILE = Path(__file__).resolve().parent / "data" / "seed.json"


class OperationsService:
    def __init__(self, plazas: List[Plaza], incidencias: List[Incidencia]):
        self._plazas = plazas
        self._incidencias = incidencias

    @classmethod
    def from_seed(cls, path: Path = SEED_FILE) -> "OperationsService":
        data = json.loads(path.read_text(encoding="utf-8"))
        return cls(
            [Plaza(**p) for p in data["plazas"]],
            [Incidencia(**i) for i in data["incidencias"]],
        )

    def list_plazas(self) -> List[Plaza]:
        return list(self._plazas)

    def list_incidencias(self) -> List[Incidencia]:
        return list(self._incidencias)

    def incidencias_csv(self) -> str:
        output = io.StringIO(newline="")
        writer = csv.writer(output)
        writer.writerow(["id", "plaza", "prioridad", "descripcion", "estado", "abierta_desde"])
        nombres = {plaza.id: plaza.nombre for plaza in self._plazas}
        for incidencia in self._incidencias:
            writer.writerow([
                incidencia.id,
                nombres.get(incidencia.plaza_id, incidencia.plaza_id),
                incidencia.prioridad,
                incidencia.descripcion,
                incidencia.estado,
                incidencia.abierta_desde,
            ])
        return output.getvalue()

    def resumen(self) -> Resumen:
        total = len(self._plazas)
        media = round(sum(p.tiempo_medio_s for p in self._plazas) / total) if total else 0
        criticas = sum(
            1 for i in self._incidencias if i.prioridad == "critica" and i.estado != "resuelta"
        )
        return Resumen(
            plazas=total,
            carriles_abiertos=sum(p.carriles_abiertos for p in self._plazas),
            carriles_totales=sum(p.carriles_totales for p in self._plazas),
            incidencias_criticas=criticas,
            tiempo_medio_s=media,
        )
