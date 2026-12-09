"""Generate the saved reference result for the Rabi lesson.

Runs the rabi_ry experiment at theta = pi/2 with 1024 shots and a fixed seed,
captures package versions, and writes a reproducible JSON reference to
data/references/rabi_ry_pi_over_2.json.

This is run explicitly by a maintainer. The app never runs it on page load and
never writes to the reference file at runtime.

Usage:
    python -m scripts.generate_reference
"""

from __future__ import annotations

import importlib.metadata as metadata
import json
import math
from pathlib import Path

from app.simulation import DEFAULT_SHOTS, SIMULATOR_NAME, run_experiment

SEED = 1234
THETA = math.pi / 2
OUTPUT = Path(__file__).resolve().parents[1] / "data" / "references" / "rabi_ry_pi_over_2.json"


def _package_versions() -> dict[str, str]:
    versions: dict[str, str] = {}
    for package in ("qiskit", "qiskit-aer"):
        try:
            versions[package] = metadata.version(package)
        except metadata.PackageNotFoundError:
            versions[package] = "unknown"
    return versions


def main() -> None:
    result = run_experiment("rabi_ry", {"theta": THETA}, shots=DEFAULT_SHOTS, seed=SEED)
    reference = {
        "experimentId": "rabi_ry",
        "params": {"theta": THETA},
        "shots": DEFAULT_SHOTS,
        "seed": SEED,
        "counts": result["counts"],
        "simulator": SIMULATOR_NAME,
        "packageVersions": _package_versions(),
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(reference, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote reference to {OUTPUT}")
    print(json.dumps(reference, indent=2))


if __name__ == "__main__":
    main()
