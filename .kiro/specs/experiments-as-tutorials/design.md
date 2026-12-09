# Design — Experiments as Tutorials

This design covers the **first milestone**: one complete Rabi oscillations
lesson, served from a single local FastAPI server, with Qiskit Aer running the
simulations. Ramsey and Hahn echo are on the roadmap and are not designed in
detail here beyond the extension points that keep them cheap to add later.

Traceability note: requirement references like `(R5.2)` point to
`requirements.md` → Requirement 5, acceptance criterion 2.

---

## 1. Architecture overview

A single FastAPI process does three jobs:

1. Serves the static frontend (one HTML page, CSS, JS) as static files.
2. Exposes a small JSON API for catalog, lesson content, reference results, and
   live simulation.
3. Runs validated circuits on Qiskit Aer and returns real counts.

```
Browser (static HTML/CSS/JS)
        │  fetch() JSON
        ▼
FastAPI app  ──────────────────────────────────────────────┐
  GET  /                      → index.html                  │
  GET  /static/*              → css, js                      │
  GET  /api/lessons           → catalog (content layer)     │
  GET  /api/lessons/{id}      → one lesson (content layer)  │
  GET  /api/reference/{id}    → saved reference (result layer)
  POST /api/simulate          → validate → build → run Aer  │
        │                                                     │
        ▼                                                     │
  Experiment registry (definitions) ── build QuantumCircuit ─┤
        │                                                     │
        ▼                                                     │
  Qiskit Aer (AerSimulator) ── real counts ──────────────────┘

Local files (version-controlled):
  content/lessons/*.json     ← lesson content (editable, no code change)
  data/references/*.json     ← saved reference results (never overwritten at runtime)
```

### Why this shape

- **Single server, no frontend build (R11.1, R11.2):** the UI is intentionally
  small (one lesson layout driven by JSON). Plain HTML/CSS/vanilla JS avoids a
  Node toolchain and keeps the prototype easy to run and review. If a later
  phase needs a component framework, that is a documented decision then, not
  now (YAGNI).
- **Three separated layers (R10):** content, experiment definitions, and saved
  results are different kinds of data with different change cadences. Keeping
  them apart is what lets lesson text change without touching simulator code
  (R10.5).
- **Reusable renderer, not an engine (R10.6):** the frontend reads a fixed
  lesson schema and renders known step types. It does not interpret arbitrary
  logic.

---

## 2. Layer separation

### 2.1 Lesson content layer (`content/lessons/*.json`)

Editable JSON describing what the learner reads and is asked. No circuit logic.

```jsonc
// content/lessons/rabi.json
{
  "id": "rabi",
  "title": "Rabi oscillations",
  "status": "available",            // "available" | "roadmap"
  "experimentId": "rabi_ry",        // links to an experiment definition
  "objective": "See how the rotation angle θ of an idealized control pulse changes the probability of measuring 1.",
  "disclaimer": "Ry(θ) represents the idealized effect of a control pulse. This app does not simulate the physical spin-qubit device or its control electronics.",
  "settings": {
    "shots": 1024,
    "simulatorLabel": "Qiskit Aer (AerSimulator)",
    "shotExplanation": "A shot is one execution and measurement of the circuit."
  },
  "parameter": {
    "name": "theta",
    "label": "θ (rotation angle)",
    "min": 0,
    "max": 6.283185307179586,     // 2π
    "step": 0.0392699,            // ≈ 2π/160, slider granularity
    "unit": "radians"
  },
  "steps": [
    { "type": "intro", "body": "..." },
    { "type": "predict", "prompt": "Before running: at θ = π/2, how often do you expect to measure 1?" },
    { "type": "reveal_reference", "body": "This reference was simulated in advance at θ = π/2 and saved locally." },
    { "type": "run_live", "body": "Move the slider to choose θ, then click Run simulation." },
    { "type": "compare", "body": "Theoretical P(1) = sin²(θ/2). Observed frequency = counts['1'] / shots, and it varies between runs." },
    {
      "type": "quiz",
      "question": "What happens to the probability of measuring 1 when θ changes from π to 2π?",
      "choices": [
        "It stays at 1",
        "It goes from 1 to 0",
        "It goes from 0 to 1",
        "It oscillates many times"
      ],
      "answerIndex": 1,
      "feedbackCorrect": "Correct. In the ideal model P(1) goes from 1 at θ = π to 0 at θ = 2π.",
      "feedbackIncorrect": "Not quite. In the ideal model P(1) = sin²(θ/2), so it goes from 1 at θ = π down to 0 at θ = 2π."
    }
  ]
}
```

A `catalog.json` (or a scan of the lessons directory) lists lesson id/title/
status for the catalog (R1). Ramsey and Hahn appear as `status: "roadmap"`
entries so the catalog can show them as not-yet-available (R1.4).

**Decision — quiz format:** multiple choice with an `answerIndex`. This makes
"reveal explanation after the learner answers" (R7.2) unambiguous to grade in
the renderer and keeps feedback deterministic. (This resolves the open question
from the requirements review.) Free-text answers would need fuzzy grading and
are not worth it for one question.

### 2.2 Experiment definition layer (`app/experiments/`)

Python registry mapping an experiment ID to its allowed parameters and a
circuit builder. This is the **only** place circuits are constructed (R10.2,
R8.6).

```python
# app/experiments/registry.py
@dataclass(frozen=True)
class ParamSpec:
    name: str
    min: float
    max: float

@dataclass(frozen=True)
class ExperimentDef:
    id: str
    params: dict[str, ParamSpec]
    build: Callable[[dict[str, float]], QuantumCircuit]

def build_rabi(params: dict[str, float]) -> QuantumCircuit:
    theta = params["theta"]
    qc = QuantumCircuit(1, 1)      # |0> initial state is implicit
    qc.ry(theta, 0)               # Ry(θ): idealized control pulse
    qc.measure(0, 0)              # Z-basis measurement
    return qc

REGISTRY: dict[str, ExperimentDef] = {
    "rabi_ry": ExperimentDef(
        id="rabi_ry",
        params={"theta": ParamSpec("theta", 0.0, 2 * math.pi)},
        build=build_rabi,
    ),
}
```

The registry is the single source of truth for which experiment IDs exist and
what θ range is allowed, so validation (R8) and circuit construction cannot
drift apart.

### 2.3 Saved result layer (`data/references/*.json`)

A reference result records everything needed to reproduce and label it (R10.3,
R4.3). It is produced by a checked-in script (R4.1) and read-only at runtime
(R4.4, R5.7).

```jsonc
// data/references/rabi_ry_pi_over_2.json
{
  "experimentId": "rabi_ry",
  "params": { "theta": 1.5707963267948966 },   // π/2
  "shots": 1024,
  "seed": 1234,
  "counts": { "0": 507, "1": 517 },            // actual Aer output, filled by the generator
  "simulator": "AerSimulator",
  "packageVersions": { "qiskit": "x.y.z", "qiskit-aer": "x.y.z" }
}
```

---

## 3. Simulation core

```python
# app/simulation.py
def run_experiment(experiment_id: str, params: dict[str, float],
                   shots: int, seed: int | None = None) -> dict:
    exp = REGISTRY[experiment_id]            # caller validated id already
    qc = exp.build(params)
    sim = AerSimulator()
    result = sim.run(qc, shots=shots, seed_simulator=seed).result()
    counts = result.get_counts()             # e.g. {"0": 500, "1": 524}
    return {"counts": counts, "shots": shots, "params": params,
            "simulator": "AerSimulator"}
```

- Counts come straight from Aer (R5.5). The frontend never synthesizes counts
  (R5.6).
- `seed_simulator` is used for the **reference generation** so the saved file is
  reproducible; live runs may omit the seed so the learner sees run-to-run
  variation (R6.4). This choice is stated in the reference generator and README.

### Ideal probability helper (pure, for tests and the compare step)

```python
def ideal_p1(theta: float) -> float:
    return math.sin(theta / 2) ** 2          # P(1) = sin²(θ/2)
```

This is the function the physics tests pin (R13.1) and the value the UI shows as
"theoretical P(1)" alongside the observed frequency (R6.3).

---

## 4. API design

All responses are JSON. All user-facing strings are English (R-wide).

| Method | Path | Purpose | Key behavior |
|---|---|---|---|
| GET | `/` | Serve `index.html` | — |
| GET | `/static/{file}` | CSS/JS | — |
| GET | `/api/lessons` | Catalog | Returns id, title, status for each lesson (R1) |
| GET | `/api/lessons/{id}` | One lesson's content | 404 if unknown |
| GET | `/api/reference/{experiment_id}` | Saved reference | Reads JSON from `data/references/`; never writes (R4.2, R4.4) |
| POST | `/api/simulate` | Live run | Validate → build → run Aer → counts (R5) |

### `POST /api/simulate`

Request:

```json
{ "experimentId": "rabi_ry", "params": { "theta": 2.199 }, "shots": 1024 }
```

Validation order (R8):

1. `experimentId` must be in `REGISTRY` → else `400` with
   `{"error": "Unsupported experiment id."}` (R8.4).
2. Each param must be a finite number within its `ParamSpec` range; θ must be in
   `[0, 2π]` → else `400` with `{"error": "Angle θ must be between 0 and 2π."}`
   (R8.3, R8.5).
3. `shots` is fixed to 1024 for the first milestone; a request omitting it
   defaults to 1024, and values outside an allowed set are rejected. (Keeps the
   milestone's "1,024 shots" guarantee, R5.4, while leaving room to relax later.)

Pydantic models enforce types at the boundary; explicit range checks produce the
English error messages. The client only ever sends an ID + allowed params
(R8.1); arbitrary circuits are impossible to express through this contract
(R8.6).

Success response:

```json
{
  "experimentId": "rabi_ry",
  "params": { "theta": 2.199 },
  "shots": 1024,
  "counts": { "0": 312, "1": 712 },
  "idealP1": 0.802,
  "simulator": "AerSimulator"
}
```

Including `idealP1` lets the compare step show theory vs. observed without the
frontend reimplementing the physics.

### Error model

A FastAPI exception handler returns `{"error": "<English message>"}` with the
right status code (400 for validation, 500 for an unexpected simulation
failure). The UI maps any non-200 to a visible English message (R9.2).

---

## 5. Frontend design (reusable renderer)

One page, one lesson layout driven by the lesson JSON. The renderer knows a
fixed set of step types (`intro`, `predict`, `reveal_reference`, `run_live`,
`compare`, `quiz`) and renders each; it does not execute arbitrary content
(R10.6).

### Screens / flow (R2, R3, R4, R5, R6, R7)

1. **Catalog** — list from `/api/lessons`; Rabi is clickable, roadmap lessons
   are shown disabled with a "Coming soon" tag (R1.3, R1.4).
2. **Lesson header** — objective, circuit diagram, the varied parameter, and
   settings (shots + simulator), plus the shot explanation (R2).
3. **Predict step** — the learner records a prediction before any result is
   shown; the reference stays hidden until then (R3). Chosen gating: the reveal
   button is disabled until a prediction is selected (strict-but-light; a
   "Skip" link is available so a learner is never hard-stuck — matches the
   requirement's "or explicitly chosen to proceed").
4. **Reveal reference** — fetch `/api/reference/rabi_ry`, render its
   distribution labeled "θ = π/2, 1024 shots" (R4.3).
5. **Run live** — θ slider (0→2π) + "Run simulation" button. Moving the slider
   only updates a readout; it does **not** call the API (R5.2). Clicking the
   button shows a running state (R9.1), POSTs to `/api/simulate`, then renders
   the live distribution labeled with its angle and shot count (R6.2).
6. **Compare** — both distributions on a shared y-axis/scale (R6.1); show
   theoretical P(1) = sin²(θ/2) vs. observed counts['1']/shots, with a note that
   observed frequency varies between runs (R6.3, R6.4).
7. **Quiz** — the fixed question; on answer, reveal feedback and the ideal-model
   explanation (R7.1–R7.3). The disclaimer about Ry(θ)/idealized pulse is shown
   here and in the header (R7.4).

### Charts and circuit

- **Distributions:** a minimal bar chart (two bars: "0" and "1") drawn with
  plain SVG/canvas or a single tiny dependency. Both reference and live use the
  **same fixed y-scale** (0…shots or 0…1 as probability) so they are visually
  comparable (R6.1). Each chart carries an English title with its angle and shot
  count (R6.2, R6.5).
- **Circuit:** render a static labeled diagram (q0 → Ry(θ) → measure). Simplest
  reliable option is a server-provided ASCII/text or a small inline SVG with
  English labels (R2.2, R6.5). Using Qiskit's text drawer on the backend and
  returning it as a string is acceptable and keeps labels consistent.

### Running and error states (R9)

- Button enters a disabled "Running…" state during the request (R9.1).
- On failure, an inline English error banner appears; the button re-enables so
  the learner can retry (R9.2, R9.3).

---

## 6. Reference generation script (R4.1)

```
scripts/generate_reference.py
  - builds rabi_ry at θ = π/2 via the SAME registry builder
  - runs AerSimulator with shots=1024 and a fixed seed
  - captures qiskit / qiskit-aer versions (importlib.metadata)
  - writes data/references/rabi_ry_pi_over_2.json
```

Run explicitly by a maintainer (documented in README, R12.3). The app never
runs it on page load (R4.2) and never writes to the reference file at runtime
(R4.4, R5.7). Regenerating is an intentional, separate action.

---

## 7. Project structure

```
experiments-as-tutorials/
├─ README.md
├─ requirements.txt (or pyproject.toml)
├─ app/
│  ├─ main.py                 # FastAPI app, routes, static mount, error handler
│  ├─ models.py               # Pydantic request/response models
│  ├─ simulation.py           # run_experiment, ideal_p1
│  ├─ validation.py           # id + range validation → English errors
│  └─ experiments/
│     ├─ registry.py          # ExperimentDef, REGISTRY, build_rabi
│     └─ __init__.py
├─ content/
│  └─ lessons/
│     ├─ catalog.json         # or derived by scanning lessons/
│     └─ rabi.json
├─ data/
│  └─ references/
│     └─ rabi_ry_pi_over_2.json
├─ static/
│  ├─ index.html
│  ├─ styles.css
│  └─ app.js                  # renderer + fetch calls
├─ scripts/
│  └─ generate_reference.py
└─ tests/
   ├─ test_physics.py         # ideal_p1 at 0, π/2, π, 2π (R13.1)
   ├─ test_simulation.py      # counts sum to 1024; no 50/50 requirement (R13.2)
   └─ test_api.py             # bad id, out-of-range θ rejected (R13.3, R13.4)
```

---

## 8. Testing strategy (R13)

| Test | Asserts | Requirement |
|---|---|---|
| `ideal_p1(0)==0`, `ideal_p1(π/2)≈0.5`, `ideal_p1(π)≈1`, `ideal_p1(2π)≈0` | exact ideal physics with `math.isclose`/`pytest.approx` tolerance | R13.1 |
| run at some θ → `sum(counts.values()) == 1024` | shots accounted for; **no** 50/50 assertion at π/2 | R13.2 |
| `POST /api/simulate` with `experimentId:"nope"` → 400 + English error | unsupported id rejected | R13.3 |
| `POST /api/simulate` with `theta: 7.0` (>2π) and `theta: -0.1` → 400 | out-of-range θ rejected | R13.4 |
| `GET /api/reference/rabi_ry` before and after a live run → identical bytes | reference not overwritten | R13.5, R4.4 |

Tests use FastAPI's `TestClient`; no network, no QPU (R11.3). Seeded Aer runs
keep count-sum tests deterministic where helpful, without asserting a specific
split.

---

## 9. Dependencies

- `fastapi`, `uvicorn` (server), `pydantic` (validation).
- `qiskit`, `qiskit-aer` (simulation).
- `pytest`, `httpx` (tests, via `TestClient`).
- No frontend package manager or build step (R11.2). Charts/circuit use inline
  SVG/canvas or at most one tiny vendored JS file served statically.

Exact pinned versions go in `requirements.txt` and are also captured inside each
saved reference (`packageVersions`) for reproducibility (R10.3).

---

## 10. Extension points for deferred lessons (roadmap only — NOT built now)

These are design seams, not milestone-one work (explicitly deferred):

- Add a new `ExperimentDef` to `REGISTRY` with its own builder and `ParamSpec`s.
- Add a `content/lessons/<id>.json` with the same step schema.
- Add a `data/references/<id>_*.json` generated by extending
  `generate_reference.py`.
- The renderer and API need **no** new step types for Ramsey/Hahn if they reuse
  the existing step types; new visualizations would be additive.

**Deferred (restated):** Ramsey interferometry, Hahn echo, any T₂ / fidelity
estimation, experiment import, automatic lesson generation, and all
accounts/DB/credentials/QPU/hosting. None of these are designed or built in the
first milestone.
```

