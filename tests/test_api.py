import csv
import io
import json

from fastapi.testclient import TestClient

from app import main

client = TestClient(main.app)


def test_health_has_status_and_sha():
    body = client.get("/health").json()
    assert body["status"] == "ok"
    assert "sha" in body and "version" in body


def test_build_info_file_is_used(tmp_path, monkeypatch):
    f = tmp_path / "build_info.json"
    f.write_text(json.dumps({"version": "1.2.3", "sha": "abc1234"}))
    monkeypatch.setattr(main, "BUILD_INFO_FILE", f)
    assert client.get("/health").json()["sha"] == "abc1234"


def test_resumen_endpoint():
    assert client.get("/api/resumen").json()["plazas"] == 8


def test_plazas_endpoint():
    assert len(client.get("/api/plazas").json()) == 8


def test_incidencias_endpoint():
    data = client.get("/api/incidencias").json()
    assert all(i["prioridad"] in {"critica", "alta", "media", "baja"} for i in data)


def test_dashboard_served():
    r = client.get("/")
    assert r.status_code == 200 and "Centro de Operaciones" in r.text
    assert '<a href="/api/incidencias.csv">Descargar CSV</a>' in r.text


def test_incidencias_csv_endpoint():
    r = client.get("/api/incidencias.csv")
    assert r.status_code == 200
    assert r.headers["content-type"] == "text/csv; charset=utf-8"
    assert r.headers["content-disposition"] == 'attachment; filename="incidencias.csv"'
    rows = list(csv.reader(io.StringIO(r.text, newline="")))
    incidencias = client.get("/api/incidencias").json()
    names = {p["id"]: p["nombre"] for p in client.get("/api/plazas").json()}
    assert rows[0] == ["id", "plaza", "prioridad", "descripcion", "estado", "abierta_desde"]
    assert len(rows) == len(incidencias) + 1
    assert rows[1:] == [
        [str(i["id"]), names[i["plaza_id"]], i["prioridad"], i["descripcion"],
         i["estado"], i["abierta_desde"]]
        for i in incidencias
    ]


def test_incidencias_csv_endpoint_escapes_special_characters(monkeypatch):
    incidencia = main.service.list_incidencias()[0].model_copy(
        update={"descripcion": 'Coma, comillas "dobles"\ny salto'}
    )
    monkeypatch.setattr(
        main, "service", main.OperationsService(main.service.list_plazas(), [incidencia])
    )
    response = client.get("/api/incidencias.csv")
    assert '"Coma, comillas ""dobles""\ny salto"' in response.text
    assert list(csv.reader(io.StringIO(response.text, newline="")))[1][3] == incidencia.descripcion
