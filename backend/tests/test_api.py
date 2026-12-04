from fastapi.testclient import TestClient
from app.api.main import app

client = TestClient(app)

BELL = {"n_qubits": 2, "gates": [
    {"name": "h", "targets": [0]},
    {"name": "cx", "controls": [0], "targets": [1]},
]}


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_simulate_returns_three_steps_for_bell():
    r = client.post("/simulate", json=BELL)
    assert r.status_code == 200
    assert len(r.json()["steps"]) == 3


def test_simulate_bell_probabilities():
    p = client.post("/simulate", json=BELL).json()["steps"][-1]["probabilities"]
    assert abs(p[0] - 0.5) < 1e-9 and abs(p[3] - 0.5) < 1e-9


def test_unknown_gate_is_rejected():
    bad = {"n_qubits": 1, "gates": [{"name": "evil", "targets": [0]}]}
    assert client.post("/simulate", json=bad).status_code == 422


def test_too_many_qubits_is_rejected():
    assert client.post("/simulate", json={"n_qubits": 99, "gates": []}).status_code == 422


def test_qasm_endpoint():
    r = client.post("/export/qasm", json=BELL)
    assert r.status_code == 200
    assert "OPENQASM" in r.json()["qasm"]