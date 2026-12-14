import csv
import io

from app.models import Incidencia, Plaza
from app.service import OperationsService


def test_seed_size():
    s = OperationsService.from_seed()
    assert len(s.list_plazas()) == 8
    assert 20 <= len(s.list_incidencias()) <= 30


def test_resumen_counts_open_critical_only():
    s = OperationsService.from_seed()
    expected = sum(
        1 for i in s.list_incidencias() if i.prioridad == "critica" and i.estado != "resuelta"
    )
    assert s.resumen().incidencias_criticas == expected


def test_resumen_lanes_consistent():
    r = OperationsService.from_seed().resumen()
    assert 0 < r.carriles_abiertos <= r.carriles_totales
    assert r.plazas == 8


def test_resumen_empty_service():
    r = OperationsService([], []).resumen()
    assert r.tiempo_medio_s == 0 and r.plazas == 0


def test_every_incident_points_to_a_plaza():
    s = OperationsService.from_seed()
    ids = {p.id for p in s.list_plazas()}
    assert all(i.plaza_id in ids for i in s.list_incidencias())


def test_incidencias_csv_escapes_fields_and_uses_plaza_name():
    plaza = Plaza(id=1, nombre='Plaza, "Norte"\nAlta', autopista="A-1",
                  carriles_totales=1, carriles_abiertos=1, tiempo_medio_s=1)
    incidencia = Incidencia(id=2, plaza_id=1, prioridad="alta",
                            descripcion='Fallo, "barrera"\nsegunda línea',
                            estado="resuelta", abierta_desde="2026-01-01")
    result = OperationsService([plaza], [incidencia]).incidencias_csv()
    assert '"Plaza, ""Norte""\nAlta"' in result
    assert '"Fallo, ""barrera""\nsegunda línea"' in result
    assert list(csv.reader(io.StringIO(result, newline=""))) == [
        ["id", "plaza", "prioridad", "descripcion", "estado", "abierta_desde"],
        ["2", plaza.nombre, "alta", incidencia.descripcion, "resuelta", "2026-01-01"],
    ]


def test_incidencias_csv_empty_and_missing_plaza():
    assert list(csv.reader(io.StringIO(OperationsService([], []).incidencias_csv()))) == [
        ["id", "plaza", "prioridad", "descripcion", "estado", "abierta_desde"]
    ]
    incidencia = Incidencia(id=1, plaza_id=99, prioridad="baja", descripcion="Prueba",
                            estado="abierta", abierta_desde="2026-01-01")
    rows = list(csv.reader(io.StringIO(OperationsService([], [incidencia]).incidencias_csv())))
    assert rows[1][1] == "99"
