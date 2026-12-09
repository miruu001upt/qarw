"""Experiment registry: experiment ids, allowed parameters, circuit builders.

This module is the single source of truth for which experiments exist and what
parameter ranges are allowed. Validation (app/validation.py) and circuit
construction both read from here, so they cannot drift apart.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Callable

from qiskit import QuantumCircuit

TWO_PI = 2 * math.pi


@dataclass(frozen=True)
class ParamSpec:
    """An allowed parameter and its inclusive numeric range."""

    name: str
    min: float
    max: float

    def contains(self, value: float) -> bool:
        return self.min <= value <= self.max


@dataclass(frozen=True)
class ExperimentDef:
    """An experiment: its id, allowed parameters, and circuit builder."""

    id: str
    params: dict[str, ParamSpec]
    build: Callable[[dict[str, float]], QuantumCircuit]


def build_rabi(params: dict[str, float]) -> QuantumCircuit:
    """Idealized single-qubit Rabi circuit.

    Initialize the qubit in |0> (implicit), apply Ry(theta) as the idealized
    effect of a control pulse, then measure in the Z basis.

    Note: Ry(theta) is an *idealized* control pulse. This does not model the
    physical spin-qubit device or its control electronics.
    """
    theta = params["theta"]
    qc = QuantumCircuit(1, 1)
    qc.ry(theta, 0)
    qc.measure(0, 0)
    return qc


REGISTRY: dict[str, ExperimentDef] = {
    "rabi_ry": ExperimentDef(
        id="rabi_ry",
        params={"theta": ParamSpec(name="theta", min=0.0, max=TWO_PI)},
        build=build_rabi,
    ),
}
