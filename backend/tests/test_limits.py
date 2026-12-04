import pytest
from app.engine.simulator import validate, MAX_QUBITS, MAX_GATES


def test_max_qubits_is_accepted():
    validate({"n_qubits": MAX_QUBITS, "gates": []})


def test_one_more_than_max_qubits_is_rejected():
    with pytest.raises(ValueError):
        validate({"n_qubits": MAX_QUBITS + 1, "gates": []})


def test_zero_qubits_rejected():
    with pytest.raises(ValueError):
        validate({"n_qubits": 0, "gates": []})


def test_too_many_gates_rejected():
    gates = [{"name": "h", "targets": [0]}] * (MAX_GATES + 1)
    with pytest.raises(ValueError):
        validate({"n_qubits": 1, "gates": gates})


def test_missing_keys_rejected():
    with pytest.raises(ValueError):
        validate({"gates": []})


def test_text_instead_of_qubit_number_rejected():
    with pytest.raises(ValueError):
        validate({"n_qubits": "2", "gates": []})