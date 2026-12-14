"""HTTP routes, build info and static dashboard hosting."""
import json
from pathlib import Path
from typing import List

from fastapi import FastAPI
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles

from app.models import Incidencia, Plaza, Resumen
from app.service import OperationsService

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
BUILD_INFO_FILE = BASE_DIR / "build_info.json"

app = FastAPI(title="Contoso Autopistas - Centro de Operaciones", version="1.0.0")
service = OperationsService.from_seed()
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


def build_info() -> dict:
    """Version and commit SHA written by the deploy workflow; 'dev' when run locally."""
    if BUILD_INFO_FILE.exists():
        return json.loads(BUILD_INFO_FILE.read_text(encoding="utf-8"))
    return {"version": "dev", "sha": "dev"}


@app.get("/", include_in_schema=False)
def dashboard():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
def health():
    return {"status": "ok", **build_info()}


@app.get("/api/resumen", response_model=Resumen)
def resumen():
    return service.resumen()


@app.get("/api/plazas", response_model=List[Plaza])
def plazas():
    return service.list_plazas()


@app.get("/api/incidencias", response_model=List[Incidencia])
def incidencias():
    return service.list_incidencias()


@app.get("/api/incidencias.csv")
def incidencias_csv():
    return Response(
        content=service.incidencias_csv(),
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="incidencias.csv"'},
    )
