"""Input validation producing clear, English error messages.

The frontend sends only a supported experiment id plus allowed parameter
values. This module rejects unsupported ids, unknown parameters, and
out-of-range values before any circuit is built or run.
"""

from __future__ import annotations

import math

from app.experiments.registry import REGISTRY

ALLOWED_SHOTS = {1024}


class ValidationError(Exception):
    """Raised with an English, learner-facing message when input is invalid."""


def validate_simulate_request(
    experiment_id: str,
    params: dict[str, float],
    shots: int,
) -> None:
    """Validate a simulate request. Raises ValidationError on any problem."""
    if experiment_id not in REGISTRY:
        raise ValidationError("Unsupported experiment id.")

    exp = REGISTRY[experiment_id]

    for name in params:
        if name not in exp.params:
            raise ValidationError(f"Unknown parameter: {name}.")

    for name, spec in exp.params.items():
        if name not in params:
            raise ValidationError(f"Missing parameter: {name}.")
        value = params[name]
        if not isinstance(value, (int, float)) or not math.isfinite(value):
            raise ValidationError(f"Parameter {name} must be a finite number.")
        if not spec.contains(value):
            if name == "theta":
                raise ValidationError("Angle \u03b8 must be between 0 and 2\u03c0.")
            raise ValidationError(
                f"Parameter {name} must be between {spec.min} and {spec.max}."
            )

    if shots not in ALLOWED_SHOTS:
        allowed = ", ".join(str(s) for s in sorted(ALLOWED_SHOTS))
        raise ValidationError(f"Shots must be one of: {allowed}.")
