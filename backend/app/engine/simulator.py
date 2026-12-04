"""Quantum engine: the single source of truth for every number in the platform.

QUBIT ORDERING (important): Qiskit is little-endian. Qubit 0 is the RIGHTMOST
bit of a basis-state label, and probabilities[i] has index i = sum(q_k * 2**k).
For 2 qubits the order is: index 0 = |00>, 1 = |01> (q0=1), 2 = |10> (q1=1), 3 = |11>.
"""
import numpy as np
from qiskit import QuantumCircuit, qasm3
from qiskit.quantum_info import Statevector, partial_trace

ONE_Q = {"h", "x", "y", "z", "s", "t"}
ROT = {"rx", "ry", "rz"}
TWO_Q = {"cx", "cz", "swap"}
THREE_Q = {"ccx"}
ALL_GATES = ONE_Q | ROT | TWO_Q | THREE_Q

MAX_QUBITS = 12
MAX_GATES = 200


def validate(c: dict) -> None:
    """Raise ValueError if the circuit is malformed or exceeds limits."""
    if not isinstance(c, dict) or "n_qubits" not in c or "gates" not in c:
        raise ValueError("circuit needs 'n_qubits' and 'gates'")
    n = c["n_qubits"]
    if not isinstance(n, int) or not 1 <= n <= MAX_QUBITS:
        raise ValueError(f"n_qubits must be an integer from 1 to {MAX_QUBITS}")
    if not isinstance(c["gates"], list) or len(c["gates"]) > MAX_GATES:
        raise ValueError(f"gates must be a list of at most {MAX_GATES}")

    for g in c["gates"]:
        name = g.get("name")
        if name not in ALL_GATES:
            raise ValueError(f"gate not allowed: {name}")
        targets = g.get("targets", [])
        controls = g.get("controls", [])
        qubits = targets + controls
        if any((not isinstance(q, int)) or q < 0 or q >= n for q in qubits):
            raise ValueError("qubit index out of range")
        if len(set(qubits)) != len(qubits):
            raise ValueError("a gate cannot use the same qubit twice")
        need_t = 2 if name == "swap" else 1
        need_c = {"cx": 1, "cz": 1, "ccx": 2}.get(name, 0)
        if len(targets) != need_t or len(controls) != need_c:
            raise ValueError(f"wrong number of qubits for gate {name}")
        if name in ROT and not isinstance(g.get("angle"), (int, float)):
            raise ValueError(f"{name} needs a numeric 'angle'")


def apply_gate(qc: QuantumCircuit, g: dict) -> None:
    """Add one gate (from the JSON format) to a Qiskit circuit."""
    name, t, ctl = g["name"], g["targets"], g.get("controls", [])
    if name in ONE_Q:
        getattr(qc, name)(t[0])
    elif name in ROT:
        getattr(qc, name)(float(g["angle"]), t[0])
    elif name == "cx":
        qc.cx(ctl[0], t[0])
    elif name == "cz":
        qc.cz(ctl[0], t[0])
    elif name == "swap":
        qc.swap(t[0], t[1])
    elif name == "ccx":
        qc.ccx(ctl[0], ctl[1], t[0])


def bloch_vector(sv: Statevector, qubit: int, n: int) -> list:
    """Bloch vector [x, y, z] of one qubit. Length below 1 means it is entangled."""
    others = [q for q in range(n) if q != qubit]
    rho = partial_trace(sv, others).data if others else np.outer(sv.data, sv.data.conj())
    x = 2 * rho[0, 1].real
    y = -2 * rho[0, 1].imag
    z = (rho[0, 0] - rho[1, 1]).real
    return [float(x), float(y), float(z)]


def _step(qc: QuantumCircuit, gate) -> dict:
    """Snapshot of the quantum state right now."""
    n = qc.num_qubits
    sv = Statevector.from_instruction(qc)
    blochs = [bloch_vector(sv, q, n) for q in range(n)]
    entangled = n > 1 and any(np.linalg.norm(b) < 0.999 for b in blochs)
    return {
        "gate": gate,
        "amplitudes": [[float(a.real), float(a.imag)] for a in sv.data],
        "probabilities": [float(p) for p in sv.probabilities()],
        "bloch": blochs,
        "entangled": bool(entangled),
    }


def simulate_steps(c: dict) -> list:
    """Step 0 is the starting state |00...0>; step i+1 is the state after gate i."""
    validate(c)
    qc = QuantumCircuit(c["n_qubits"])
    steps = [_step(qc, None)]
    for g in c["gates"]:
        apply_gate(qc, g)
        steps.append(_step(qc, g))
    return steps


def build_circuit(c: dict) -> QuantumCircuit:
    """Validate the JSON circuit and return it as a Qiskit circuit."""
    validate(c)
    qc = QuantumCircuit(c["n_qubits"])
    for g in c["gates"]:
        apply_gate(qc, g)
    return qc


def to_qasm(c: dict) -> str:
    """Export the circuit as OpenQASM 3 text."""
    return qasm3.dumps(build_circuit(c))