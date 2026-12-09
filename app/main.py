"""FastAPI application: static frontend + JSON API for the Rabi lesson.

A single local server serves the HTML/CSS/JS frontend and exposes endpoints for
the lesson catalog, lesson content, saved reference results, and live
simulation. No accounts, database, credentials, QPU access, or external
services are involved.
"""

from __future__ import annotations

import json
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from app.models import SimulateRequest
from app.simulation import ideal_p1, run_experiment
from app.validation import ValidationError, validate_simulate_request

BASE_DIR = Path(__file__).resolve().parents[1]
CONTENT_DIR = BASE_DIR / "content" / "lessons"
REFERENCE_DIR = BASE_DIR / "data" / "references"
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(title="Experiments as Tutorials", version="0.1.0")


def _read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


@app.exception_handler(ValidationError)
async def _validation_error_handler(_: Request, exc: ValidationError) -> JSONResponse:
    return JSONResponse(status_code=400, content={"error": str(exc)})


@app.exception_handler(RequestValidationError)
async def _request_validation_handler(_: Request, __: RequestValidationError) -> JSONResponse:
    return JSONResponse(
        status_code=400,
        content={"error": "The request was malformed. Please check the fields and try again."},
    )


@app.get("/api/lessons")
async def list_lessons() -> dict:
    """Return the lesson catalog (content layer)."""
    return _read_json(CONTENT_DIR / "catalog.json")


@app.get("/api/lessons/{lesson_id}")
async def get_lesson(lesson_id: str) -> JSONResponse:
    """Return one lesson's content, or a 404 for an unknown lesson."""
    path = CONTENT_DIR / f"{lesson_id}.json"
    if not path.is_file() or path.resolve().parent != CONTENT_DIR.resolve():
        return JSONResponse(status_code=404, content={"error": "Lesson not found."})
    return JSONResponse(content=_read_json(path))


@app.get("/api/reference/{experiment_id}")
async def get_reference(experiment_id: str) -> JSONResponse:
    """Return the saved reference result for an experiment (read-only)."""
    # Map experiment id to its reference file. Only known mappings are served.
    mapping = {"rabi_ry": "rabi_ry_pi_over_2.json"}
    filename = mapping.get(experiment_id)
    if filename is None:
        return JSONResponse(status_code=404, content={"error": "Reference not found."})
    path = REFERENCE_DIR / filename
    if not path.is_file():
        return JSONResponse(
            status_code=404,
            content={"error": "Reference not found. Run the reference generator first."},
        )
    return JSONResponse(content=_read_json(path))


@app.post("/api/simulate")
async def simulate(request: SimulateRequest) -> JSONResponse:
    """Validate, build, and run a live simulation; return real Aer counts."""
    validate_simulate_request(request.experimentId, request.params, request.shots)
    try:
        result = run_experiment(request.experimentId, request.params, shots=request.shots)
    except Exception:  # pragma: no cover - defensive: surface a clean English error
        return JSONResponse(
            status_code=500,
            content={"error": "The simulation failed to run. Please try again."},
        )
    result["idealP1"] = ideal_p1(request.params["theta"])
    return JSONResponse(content=result)


# Static frontend. Mounted last so it does not shadow the API routes above.
if STATIC_DIR.is_dir():

    @app.get("/")
    async def index() -> FileResponse:
        return FileResponse(STATIC_DIR / "index.html")

    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
