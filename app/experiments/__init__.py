"""Experiment definitions layer.

The *only* place in the app where quantum circuits are constructed. The API
never accepts arbitrary circuits; it accepts an experiment id plus allowed
parameters, which this registry maps to a validated circuit builder.
"""

from app.experiments.registry import (
    REGISTRY,
    ExperimentDef,
    ParamSpec,
    build_rabi,
)

__all__ = ["REGISTRY", "ExperimentDef", "ParamSpec", "build_rabi"]
