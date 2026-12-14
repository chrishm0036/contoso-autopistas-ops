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
