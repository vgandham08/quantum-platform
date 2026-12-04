# Quantum Engine Notes

## What it does
The engine (backend/app/engine/simulator.py) is the single source of truth
for every number shown to the learner: amplitudes, probabilities, Bloch
vectors and entanglement. The AI layer never computes these values.

## Circuit format (JSON)
{"n_qubits": 2, "gates": [
  {"name": "h",  "targets": [0]},
  {"name": "cx", "controls": [0], "targets": [1]}
]}

Rotation gates (rx, ry, rz) also carry "angle" in radians.
ccx (Toffoli) has two controls.

## Allowed gates
h, x, y, z, s, t, rx, ry, rz, cx, cz, swap, ccx

## Limits
- Maximum 12 qubits
- Maximum 200 gates
- Simulation runs in a separate process with a 5-second time limit

## Qubit ordering (little-endian)
Qubit 0 is the rightmost bit of a basis-state label.
For 2 qubits: index 0 = |00>, 1 = |01> (q0=1), 2 = |10> (q1=1), 3 = |11>.

## Output of simulate_steps
A list with one entry per step. Step 0 is the starting state |0...0>;
step i+1 is the state after gate i. Each entry has:
gate, amplitudes [re, im], probabilities, bloch [x, y, z] per qubit,
entangled (true when any qubit's Bloch vector is shorter than 1).

## API endpoints
- GET  /health
- POST /simulate     (runs in an isolated process, 408 on timeout, 422 on bad input)
- POST /export/qasm  (OpenQASM 3 text)

## How to run
cd backend
venv\Scripts\Activate.ps1
python -m pytest -q
python -m uvicorn app.api.main:app --reload

## Tests
Validator, simulator, Bloch vectors, gates, algorithms (Deutsch-Jozsa,
Grover), API and runner timeout. All run automatically in GitHub Actions.