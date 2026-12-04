import numpy as np
from app.engine.simulator import simulate_steps, to_qasm

BELL = {"n_qubits": 2, "gates": [
    {"name": "h", "targets": [0]},
    {"name": "cx", "controls": [0], "targets": [1]},
]}


def last_probs(n, gates):
    return simulate_steps({"n_qubits": n, "gates": gates})[-1]["probabilities"]


def test_rx_half_pi_gives_equal_probabilities():
    p = last_probs(1, [{"name": "rx", "targets": [0], "angle": float(np.pi / 2)}])
    assert np.isclose(p[0], 0.5) and np.isclose(p[1], 0.5)


def test_ry_pi_flips_the_qubit():
    p = last_probs(1, [{"name": "ry", "targets": [0], "angle": float(np.pi)}])
    assert np.isclose(p[1], 1.0)


def test_rz_does_not_change_probabilities():
    p = last_probs(1, [{"name": "rz", "targets": [0], "angle": 1.234}])
    assert np.isclose(p[0], 1.0)


def test_swap_moves_the_excitation():
    gates = [{"name": "x", "targets": [0]}, {"name": "swap", "targets": [0, 1]}]
    p = last_probs(2, gates)
    assert np.isclose(p[2], 1.0)       # q1=1 gives index 2, label '10'


def test_cz_adds_phase_only():
    gates = [{"name": "x", "targets": [0]}, {"name": "x", "targets": [1]},
             {"name": "cz", "controls": [0], "targets": [1]}]
    last = simulate_steps({"n_qubits": 2, "gates": gates})[-1]
    assert np.isclose(last["probabilities"][3], 1.0)
    assert np.isclose(last["amplitudes"][3][0], -1.0)   # sign flipped


def test_toffoli_truth_table():
    gates = [{"name": "x", "targets": [0]}, {"name": "x", "targets": [1]},
             {"name": "ccx", "controls": [0, 1], "targets": [2]}]
    p = last_probs(3, gates)
    assert np.isclose(p[7], 1.0)       # |111>


def test_toffoli_does_nothing_with_one_control_on():
    gates = [{"name": "x", "targets": [0]},
             {"name": "ccx", "controls": [0, 1], "targets": [2]}]
    p = last_probs(3, gates)
    assert np.isclose(p[1], 1.0)       # only q0 is 1, so target unchanged


def test_qasm_export_contains_gates():
    q = to_qasm(BELL)
    assert "OPENQASM 3" in q
    assert "h " in q and "cx " in q