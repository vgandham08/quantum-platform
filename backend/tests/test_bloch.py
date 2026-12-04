import numpy as np
from app.engine.simulator import simulate_steps

BELL = {"n_qubits": 2, "gates": [
    {"name": "h", "targets": [0]},
    {"name": "cx", "controls": [0], "targets": [1]},
]}


def bloch_after(gates, n=1, qubit=0):
    return simulate_steps({"n_qubits": n, "gates": gates})[-1]["bloch"][qubit]


def test_start_state_points_to_north_pole():
    assert np.allclose(bloch_after([]), [0, 0, 1], atol=1e-9)


def test_hadamard_points_along_x():
    assert np.allclose(bloch_after([{"name": "h", "targets": [0]}]), [1, 0, 0], atol=1e-9)


def test_x_gate_points_to_south_pole():
    assert np.allclose(bloch_after([{"name": "x", "targets": [0]}]), [0, 0, -1], atol=1e-9)


def test_s_after_h_points_along_y():
    gates = [{"name": "h", "targets": [0]}, {"name": "s", "targets": [0]}]
    assert np.allclose(bloch_after(gates), [0, 1, 0], atol=1e-9)


def test_rx_pi_equals_x():
    gates = [{"name": "rx", "targets": [0], "angle": float(np.pi)}]
    assert np.allclose(bloch_after(gates), [0, 0, -1], atol=1e-9)


def test_hadamard_alone_is_not_entangled():
    assert simulate_steps(BELL)[1]["entangled"] is False


def test_bell_state_is_entangled():
    last = simulate_steps(BELL)[-1]
    assert last["entangled"] is True
    # both qubits sit at the center of the sphere
    assert np.allclose(last["bloch"][0], [0, 0, 0], atol=1e-9)
    assert np.allclose(last["bloch"][1], [0, 0, 0], atol=1e-9)


def test_little_endian_ordering():
    # X on qubit 0 gives index 1 (label '01'), not index 2
    c = {"n_qubits": 2, "gates": [{"name": "x", "targets": [0]}]}
    p = simulate_steps(c)[-1]["probabilities"]
    assert np.isclose(p[1], 1.0)