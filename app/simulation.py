"""Simulation core and ideal-physics helpers.

Live runs return real measurement counts from Qiskit Aer. The ideal probability
helper is pure (no simulation) and is used both by tests and by the compare
step to show theory alongside observed frequency.
"""

from __future__ import annotations

import math

from qiskit_aer import AerSimulator

from app.experiments.registry import REGISTRY

DEFAULT_SHOTS = 1024
SIMULATOR_NAME = "AerSimulator"


def ideal_p1(theta: float) -> float:
    """Ideal probability of measuring 1 for Ry(theta) on |0>: P(1) = sin^2(theta/2)."""
    return math.sin(theta / 2) ** 2


def run_experiment(
    experiment_id: str,
    params: dict[str, float],
    shots: int = DEFAULT_SHOTS,
    seed: int | None = None,
) -> dict:
    """Build the experiment's circuit and run it on Qiskit Aer.

    The caller is responsible for validating ``experiment_id`` and ``params``
    (see app/validation.py). Counts come straight from Aer; nothing here
    synthesizes outcomes.

    When ``seed`` is None (the default for live learner runs), results vary from
    run to run. A fixed seed is used by the reference generator for
    reproducibility.
    """
    exp = REGISTRY[experiment_id]
    circuit = exp.build(params)
    simulator = AerSimulator()
    result = simulator.run(circuit, shots=shots, seed_simulator=seed).result()
    counts = result.get_counts()
    # Normalize keys to plain "0"/"1" strings for a single classical bit.
    normalized = {str(key).replace(" ", ""): int(value) for key, value in counts.items()}
    return {
        "experimentId": experiment_id,
        "params": params,
        "shots": shots,
        "counts": normalized,
        "simulator": SIMULATOR_NAME,
    }
