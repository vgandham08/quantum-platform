"""Starts worker.py as a separate process and kills it if it takes too long."""
import json
import subprocess
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[2]


class SimulationTimeout(Exception):
    pass


def run_simulation(circuit: dict, timeout: float = 5.0) -> list:
    try:
        proc = subprocess.run(
            [sys.executable, "-m", "app.engine.worker"],
            input=json.dumps(circuit),
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=BACKEND_DIR,
        )
    except subprocess.TimeoutExpired:
        raise SimulationTimeout("simulation exceeded the time limit")
    if proc.returncode != 0:
        lines = proc.stderr.strip().splitlines()
        raise ValueError(lines[-1] if lines else "simulation failed")
    return json.loads(proc.stdout)