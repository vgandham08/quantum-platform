"""Runs ONE simulation in its own process. Reads a circuit from stdin, prints JSON."""
import json
import sys

from app.engine.simulator import simulate_steps

if __name__ == "__main__":
    circuit = json.load(sys.stdin)
    print(json.dumps(simulate_steps(circuit)))