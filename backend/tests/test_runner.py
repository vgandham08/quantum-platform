import pytest
from app.engine.runner import run_simulation, SimulationTimeout

BELL = {"n_qubits": 2, "gates": [
    {"name": "h", "targets": [0]},
    {"name": "cx", "controls": [0], "targets": [1]},
]}


def test_runner_returns_three_steps():
    steps = run_simulation(BELL)
    assert len(steps) == 3
    assert abs(steps[-1]["probabilities"][0] - 0.5) < 1e-9


def test_runner_rejects_invalid_circuit():
    with pytest.raises(ValueError):
        run_simulation({"n_qubits": 1, "gates": [{"name": "evil", "targets": [0]}]})


def test_runner_kills_slow_simulation():
    # An absurdly small time limit forces the timeout path
    with pytest.raises(SimulationTimeout):
        run_simulation(BELL, timeout=0.001)