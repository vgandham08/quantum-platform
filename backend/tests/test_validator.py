import pytest
from app.engine.simulator import validate

BELL = {"n_qubits": 2, "gates": [
    {"name": "h", "targets": [0]},
    {"name": "cx", "controls": [0], "targets": [1]},
]}


def test_valid_circuit_passes():
    validate(BELL)          # should not raise


def test_too_many_qubits_rejected():
    with pytest.raises(ValueError):
        validate({"n_qubits": 99, "gates": []})


def test_unknown_gate_rejected():
    with pytest.raises(ValueError):
        validate({"n_qubits": 1, "gates": [{"name": "os.system", "targets": [0]}]})


def test_qubit_out_of_range_rejected():
    with pytest.raises(ValueError):
        validate({"n_qubits": 1, "gates": [{"name": "h", "targets": [5]}]})


def test_same_qubit_twice_rejected():
    with pytest.raises(ValueError):
        validate({"n_qubits": 2, "gates": [{"name": "cx", "controls": [0], "targets": [0]}]})


def test_rotation_needs_angle():
    with pytest.raises(ValueError):
        validate({"n_qubits": 1, "gates": [{"name": "rx", "targets": [0]}]})