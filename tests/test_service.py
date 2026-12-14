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
