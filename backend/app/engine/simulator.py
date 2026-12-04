"""Quantum engine: the single source of truth for every number in the platform.

QUBIT ORDERING (important): Qiskit is little-endian. Qubit 0 is the RIGHTMOST
bit of a basis-state label, and probabilities[i] has index i = sum(q_k * 2**k).
For 2 qubits the order is: index 0 = |00>, 1 = |01> (q0=1), 2 = |10> (q1=1), 3 = |11>.
"""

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