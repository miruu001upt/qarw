"""API tests (R13.3, R13.4, R13.5).

Verifies that unsupported experiment ids and out-of-range angles are rejected,
and that a live run never overwrites the saved reference.
"""

import math

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_simulate_rejects_unsupported_experiment_id():
    resp = client.post(
        "/api/simulate",
        json={"experimentId": "not_a_real_experiment", "params": {"theta": 1.0}, "shots": 1024},
    )
    assert resp.status_code == 400
    assert "Unsupported experiment id." in resp.json()["error"]


def test_simulate_rejects_angle_above_two_pi():
    resp = client.post(
        "/api/simulate",
        json={"experimentId": "rabi_ry", "params": {"theta": 7.0}, "shots": 1024},
    )
    assert resp.status_code == 400
    assert "between 0 and 2" in resp.json()["error"]


def test_simulate_rejects_negative_angle():
    resp = client.post(
        "/api/simulate",
        json={"experimentId": "rabi_ry", "params": {"theta": -0.1}, "shots": 1024},
    )
    assert resp.status_code == 400


def test_simulate_accepts_valid_request_and_returns_real_counts():
    resp = client.post(
        "/api/simulate",
        json={"experimentId": "rabi_ry", "params": {"theta": math.pi / 2}, "shots": 1024},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["shots"] == 1024
    assert sum(body["counts"].values()) == 1024
    assert body["idealP1"] == __import__("pytest").approx(0.5, abs=1e-9)
    assert body["simulator"] == "AerSimulator"


def test_live_run_does_not_overwrite_reference():
    before = client.get("/api/reference/rabi_ry").json()
    # Run a live simulation at a different angle.
    run = client.post(
        "/api/simulate",
        json={"experimentId": "rabi_ry", "params": {"theta": math.pi}, "shots": 1024},
    )
    assert run.status_code == 200
    after = client.get("/api/reference/rabi_ry").json()
    assert after == before


def test_catalog_lists_rabi_available_and_others_roadmap():
    resp = client.get("/api/lessons")
    assert resp.status_code == 200
    lessons = {lesson["id"]: lesson for lesson in resp.json()["lessons"]}
    assert lessons["rabi"]["status"] == "available"
    assert lessons["ramsey"]["status"] == "roadmap"
    assert lessons["hahn_echo"]["status"] == "roadmap"


def test_unknown_lesson_returns_404():
    resp = client.get("/api/lessons/does_not_exist")
    assert resp.status_code == 404
