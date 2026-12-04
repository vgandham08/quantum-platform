from typing import List, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.engine.simulator import to_qasm
from app.engine.runner import run_simulation, SimulationTimeout

app = FastAPI(title="Quantum Learning Platform API")

# Lets the React dev server (Week 3) call this API from the browser
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class Gate(BaseModel):
    name: str
    targets: List[int]
    controls: Optional[List[int]] = None
    angle: Optional[float] = None


class Circuit(BaseModel):
    n_qubits: int
    gates: List[Gate]

    def to_dict(self) -> dict:
        return {
            "n_qubits": self.n_qubits,
            "gates": [g.model_dump(exclude_none=True) for g in self.gates],
        }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/simulate")
def simulate(circuit: Circuit):
    try:
        return {"steps": run_simulation(circuit.to_dict())}
    except SimulationTimeout as e:
        raise HTTPException(status_code=408, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))


@app.post("/export/qasm")
def export_qasm(circuit: Circuit):
    try:
        return {"qasm": to_qasm(circuit.to_dict())}
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))