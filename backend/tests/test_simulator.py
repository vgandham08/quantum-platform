import numpy as np
from app.engine.simulator import simulate_steps

BELL = {"n_qubits": 2, "gates": [
    {"name": "h", "targets": [0]},
    {"name": "cx", "controls": [0], "targets": [1]},
]}


def test_empty_circuit_has_one_step():
    steps = simulate_steps({"n_qubits": 2, "gates": []})
    assert len(steps) == 1
    assert np.isclose(steps[0]["probabilities"][0], 1.0)   # starts in |00>


def test_step_count_is_gates_plus_one():
    assert len(simulate_steps(BELL)) == 3


def test_x_gate_flips_the_qubit():
    c = {"n_qubits": 1, "gates": [{"name": "x", "targets": [0]}]}
    p = simulate_steps(c)[-1]["probabilities"]
    assert np.isclose(p[1], 1.0)


def test_hadamard_gives_equal_probabilities():
    c = {"n_qubits": 1, "gates": [{"name": "h", "targets": [0]}]}
    p = simulate_steps(c)[-1]["probabilities"]
    assert np.isclose(p[0], 0.5) and np.isclose(p[1], 0.5)


def test_bell_state_probabilities():
    p = simulate_steps(BELL)[-1]["probabilities"]   # order: 00, 01, 10, 11
    assert np.isclose(p[0], 0.5) and np.isclose(p[3], 0.5)
    assert np.isclose(p[1], 0.0) and np.isclose(p[2], 0.0)