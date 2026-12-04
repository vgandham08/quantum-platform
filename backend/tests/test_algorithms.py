import numpy as np
from app.engine.simulator import simulate_steps


def g(name, t, c=None, **kw):
    d = {"name": name, "targets": [t]}
    if c is not None:
        d["controls"] = c
    d.update(kw)
    return d


def ccz(a, b, t):
    """CCZ built from H, Toffoli, H on the target."""
    return [g("h", t), g("ccx", t, [a, b]), g("h", t)]


def test_deutsch_jozsa_balanced():
    # q0 = input, q1 = ancilla. Oracle f(x)=x is a CX. Balanced => q0 measures 1.
    gates = [g("x", 1), g("h", 0), g("h", 1), g("cx", 1, [0]), g("h", 0)]
    p = simulate_steps({"n_qubits": 2, "gates": gates})[-1]["probabilities"]
    assert np.isclose(p[1] + p[3], 1.0)    # q0 = 1 with certainty


def test_deutsch_jozsa_constant():
    # f(x)=0: identity oracle. Constant => q0 measures 0.
    gates = [g("x", 1), g("h", 0), g("h", 1), g("h", 0)]
    p = simulate_steps({"n_qubits": 2, "gates": gates})[-1]["probabilities"]
    assert np.isclose(p[0] + p[2], 1.0)    # q0 = 0 with certainty


def grover_iteration():
    n = 3
    oracle = ccz(0, 1, 2)                  # marks |111>
    diffusion = (
        [g("h", q) for q in range(n)] + [g("x", q) for q in range(n)]
        + ccz(0, 1, 2)
        + [g("x", q) for q in range(n)] + [g("h", q) for q in range(n)]
    )
    return oracle + diffusion


def test_grover_two_iterations_peak_at_marked_item():
    gates = [g("h", q) for q in range(3)] + grover_iteration() * 2
    p = simulate_steps({"n_qubits": 3, "gates": gates})[-1]["probabilities"]
    assert int(np.argmax(p)) == 7
    assert p[7] > 0.9                      # theory: about 0.945


def test_grover_one_iteration_is_lower_than_two():
    base = [g("h", q) for q in range(3)]
    p1 = simulate_steps({"n_qubits": 3, "gates": base + grover_iteration()})[-1]["probabilities"][7]
    p2 = simulate_steps({"n_qubits": 3, "gates": base + grover_iteration() * 2})[-1]["probabilities"][7]
    assert p2 > p1


def test_grover_overshoots_after_three_iterations():
    base = [g("h", q) for q in range(3)]
    p2 = simulate_steps({"n_qubits": 3, "gates": base + grover_iteration() * 2})[-1]["probabilities"][7]
    p3 = simulate_steps({"n_qubits": 3, "gates": base + grover_iteration() * 3})[-1]["probabilities"][7]
    assert p3 < p2                         # the "stop at the right time" lesson