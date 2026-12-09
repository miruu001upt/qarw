# Tasks — Experiments as Tutorials (First Milestone)

Implementation plan for the **Rabi oscillations** lesson only. Ordered exactly
as specified: (1) circuit + ideal probabilities, (2) reference generation +
simulation API, (3) browser lesson + full learner flow.

Deferred items (Ramsey, Hahn echo, T₂/fidelity, import, auto-generation,
accounts/DB/QPU/hosting) are **not** tasks in this milestone.

---

## Phase 1 — Rabi circuit and ideal probabilities

- [x] 1. Project scaffold and dependencies
  - Create project structure, `requirements.txt`, package `__init__` files.
  - _Requirements: R11_

- [x] 2. Experiment registry and Rabi circuit builder
  - `app/experiments/registry.py`: `ParamSpec`, `ExperimentDef`, `build_rabi`
    (|0> → Ry(θ) → measure Z), `REGISTRY` with `rabi_ry` and θ ∈ [0, 2π].
  - _Requirements: R8.6, R10.2, R5.3_

- [x] 3. Ideal probability helper and physics tests
  - `app/simulation.py`: `ideal_p1(θ) = sin²(θ/2)`.
  - `tests/test_physics.py`: assert 0, 0.5, 1, 0 at θ = 0, π/2, π, 2π with
    tolerance.
  - _Requirements: R6.3, R13.1_

## Phase 2 — Saved reference and simulation API

- [x] 4. Simulation core on Qiskit Aer
  - `run_experiment()` builds via registry, runs `AerSimulator`, returns real
    `get_counts()`.
  - `tests/test_simulation.py`: counts sum to 1024; no 50/50 requirement at π/2.
  - _Requirements: R5.5, R5.6, R13.2_

- [x] 5. Reference generation script
  - `scripts/generate_reference.py`: θ = π/2, shots = 1024, fixed seed, capture
    package versions, write `data/references/rabi_ry_pi_over_2.json`.
  - _Requirements: R4.1, R10.3_

- [x] 6. FastAPI app: validation, models, routes, error handler
  - `app/models.py`, `app/validation.py` (English errors), `app/main.py` with
    `/api/lessons`, `/api/lessons/{id}`, `/api/reference/{id}`, `/api/simulate`,
    static mount.
  - _Requirements: R1, R4.2, R4.4, R5, R8, R9.2, R11.1_

- [x] 7. API tests
  - `tests/test_api.py`: unsupported id → 400, out-of-range θ → 400, reference
    unchanged after a live run.
  - _Requirements: R8.4, R8.5, R13.3, R13.4, R13.5_

## Phase 3 — Browser lesson and full learner flow

- [x] 8. Lesson content JSON
  - `content/lessons/rabi.json` + catalog (Rabi available; Ramsey/Hahn roadmap).
  - _Requirements: R1.3, R1.4, R2, R7.1, R10.1, R10.4, R10.5_

- [x] 9. Frontend renderer (HTML/CSS/JS)
  - Reusable step renderer, catalog, slider (no run on move), run button,
    same-scale charts, compare, quiz, running/error states, disclaimer.
  - _Requirements: R2, R3, R5.1, R5.2, R6, R7, R9_

- [x] 10. README and end-to-end verification
  - README (install, run, regenerate reference, test). Run full test suite;
    smoke-test the server; confirm reference not overwritten.
  - _Requirements: R12, R13.5_
```

