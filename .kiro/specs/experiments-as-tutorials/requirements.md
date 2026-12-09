# Requirements — Experiments as Tutorials

## Overview

"Experiments as Tutorials" is an academic prototype of a local web app that
teaches quantum concepts through simulated experiments. It presents short,
single-interaction lessons in which a learner predicts an outcome, reveals a
pre-computed reference result, runs a live simulation with changed parameters,
and compares the two before answering a short question.

The MVP targets three lessons relevant to spin qubits. This specification and
the first milestone deliver **one complete lesson on Rabi oscillations**. The
other two lessons (Ramsey interferometry and Hahn echo) are on the roadmap and
are explicitly deferred until the lesson structure is validated as reusable.

The app runs entirely locally: Python + FastAPI serve the API and the static
frontend, and Qiskit Aer runs the simulations. There are no accounts, no
database, no IBM credentials, no QPU access, and no external runtime services.

### Teaching stance (scope honesty)

- `Ry(θ)` represents the **idealized** effect of a control pulse. The app does
  not simulate the physical spin-qubit device or its control electronics.
- The prototype does **not** estimate T₂, hardware fidelity, or any
  device-level quantity. Lessons that touch decoherence (Ramsey, Hahn echo)
  are simplified models and are out of scope for the first milestone.

### Terminology

- **Lesson content** — learning objectives, steps, questions, and feedback text.
- **Experiment definition** — experiment ID, allowed parameters, parameter
  ranges, and circuit-building logic.
- **Saved reference result** — a pre-computed execution result (parameter
  values, shot count, seed, measurement counts, simulator name, package
  versions) checked into version control.
- **Live result** — measurement counts returned by Qiskit Aer for a run the
  learner triggers by clicking the button.
- **Shot** — one execution and measurement of the circuit.

---

## Requirements

### Requirement 1 — Lesson catalog and navigation

**User story:** As a learner, I want to open a lesson catalog and select a
lesson, so that I can start a focused tutorial.

#### Acceptance criteria

1. WHEN the learner opens the app THEN the system SHALL display a lesson catalog
   listing the available lessons with their titles.
2. WHEN the learner selects a lesson from the catalog THEN the system SHALL open
   that lesson's view.
3. The catalog SHALL show the Rabi oscillations lesson as available in the first
   milestone.
4. The catalog SHALL present Ramsey interferometry and Hahn echo as roadmap
   items that are clearly marked as not yet available (deferred).
5. All catalog and navigation text SHALL be in English.

### Requirement 2 — Lesson framing before interaction

**User story:** As a learner, I want to see what the lesson is about before I
interact, so that I understand the objective and the setup.

#### Acceptance criteria

1. WHEN a lesson view opens THEN the system SHALL display the learning objective.
2. The lesson view SHALL display the circuit used in the lesson.
3. The lesson view SHALL display the parameter being varied and the simulation
   settings (shot count, and that the simulator is Qiskit Aer).
4. The lesson SHALL present one meaningful interaction at a time with short
   explanations.

### Requirement 3 — Predict before reveal

**User story:** As a learner, I want to make a prediction before seeing any
result, so that I engage with the concept actively.

#### Acceptance criteria

1. WHEN the lesson reaches the prediction step THEN the system SHALL prompt the
   learner for a prediction before revealing any result.
2. The system SHALL NOT reveal the reference result until the learner has made
   a prediction (or explicitly chosen to proceed).

### Requirement 4 — Reveal the saved reference result

**User story:** As a learner, I want to reveal a reference result that was
simulated in advance, so that I have a stable baseline to compare against.

#### Acceptance criteria

1. The saved reference for the Rabi lesson SHALL be generated at θ = π/2 by a
   script checked into version control.
2. WHEN the lesson loads THEN the system SHALL load the saved reference from a
   local file rather than rerunning the simulation on page load.
3. WHEN the learner reveals the reference THEN the system SHALL display the
   reference outcome distribution, labeled with its angle (π/2) and shot count.
4. The system SHALL NOT overwrite or modify the saved reference as a result of
   any learner action in the lesson.

### Requirement 5 — Run a live simulation with a changed parameter

**User story:** As a learner, I want to change a parameter and run a live
simulation, so that I can see how the result changes.

#### Acceptance criteria

1. The lesson SHALL provide a slider for θ ranging from 0 to 2π radians.
2. WHEN the learner moves the slider THEN the system SHALL NOT run the
   simulation; the simulation SHALL run only when the learner clicks the
   "Run simulation" button.
3. WHEN the learner clicks "Run simulation" THEN the backend SHALL build and run
   the single-qubit circuit (initialize |0>, apply Ry(θ), measure in Z basis)
   with Qiskit Aer using the selected θ.
4. The first milestone SHALL use 1,024 shots per run, and the lesson SHALL
   explain that a shot is one execution and measurement of the circuit.
5. WHEN a live run completes THEN the system SHALL return and display live
   measurement counts obtained from Qiskit Aer.
6. The system SHALL NOT generate placeholder or synthetic counts in the
   frontend.
7. A live run at any angle SHALL NOT overwrite the saved reference.

### Requirement 6 — Compare reference and live results

**User story:** As a learner, I want to compare the reference and live results
on the same scale, so that I can reason about the difference.

#### Acceptance criteria

1. WHEN both a reference and a live result are available THEN the system SHALL
   display their outcome distributions on the same scale.
2. Each displayed run SHALL be labeled with its angle and shot count.
3. For the selected angle, the system SHALL distinguish the theoretical
   probability P(1) = sin²(θ/2) from the observed frequency
   counts["1"] / shots.
4. The lesson SHALL make clear that the observed frequency can vary between runs.
5. All circuit labels and chart labels SHALL be in English.

### Requirement 7 — Question and explanatory feedback

**User story:** As a learner, I want to answer a short question and receive
feedback, so that I confirm my understanding.

#### Acceptance criteria

1. The Rabi lesson SHALL ask: "What happens to the probability of measuring 1
   when θ changes from π to 2π?"
2. WHEN the learner answers THEN the system SHALL reveal explanatory feedback.
3. The revealed explanation SHALL state that P(1) goes from 1 to 0 in the ideal
   model as θ changes from π to 2π.
4. The lesson SHALL state explicitly that Ry(θ) represents the idealized effect
   of a control pulse and that the app does not simulate the physical
   spin-qubit device or its control electronics.
5. All quiz feedback SHALL be in English.

### Requirement 8 — Backend validation and safety

**User story:** As a maintainer, I want the backend to accept only supported
inputs, so that the app never runs arbitrary circuits.

#### Acceptance criteria

1. The frontend SHALL send only a supported experiment ID and allowed parameter
   values.
2. WHEN the backend receives a request THEN it SHALL validate the experiment ID
   against the set of supported experiments.
3. WHEN the backend receives a θ value THEN it SHALL validate that θ is within
   the allowed range [0, 2π].
4. WHEN the backend receives an unsupported experiment ID THEN it SHALL reject
   the request with an appropriate error response.
5. WHEN the backend receives an out-of-range θ THEN it SHALL reject the request
   with an appropriate error response.
6. The backend SHALL NOT accept or execute arbitrary circuits supplied by the
   client.

### Requirement 9 — Error and running states in the UI

**User story:** As a learner, I want clear feedback while a simulation runs and
if it fails, so that I am never left guessing.

#### Acceptance criteria

1. WHEN the learner triggers a live run THEN the UI SHALL show a running state
   while the request is in progress.
2. IF the simulation fails THEN the UI SHALL show a clear, English-language
   error message.
3. The UI SHALL remain usable (able to retry) after an error.

### Requirement 10 — Separation of content, experiments, and results

**User story:** As a maintainer, I want lesson content, experiment definitions,
and saved results kept separate, so that I can edit each independently.

#### Acceptance criteria

1. Lesson content SHALL be stored separately from experiment definitions and
   saved results.
2. Experiment definitions SHALL define experiment IDs, allowed parameters, and
   circuit-building logic.
3. Saved execution results SHALL record parameter values, shot count, seed,
   measurement counts, simulator name, and package versions.
4. Lesson content and saved results SHALL be stored in local JSON files.
5. Lesson text and quiz feedback SHALL be editable without changing the
   simulator code.
6. The system SHALL use a reusable lesson renderer, not a general-purpose
   lesson engine.

### Requirement 11 — Local-only operation and single server

**User story:** As a maintainer, I want the app to run locally from a single
server with no external dependencies at runtime, so that it is easy to run and
review.

#### Acceptance criteria

1. The system SHALL serve HTML, CSS, and JavaScript from FastAPI.
2. The system SHALL use a single local server and SHALL avoid a separate
   frontend build unless there is a clear, documented reason for one.
3. The system SHALL NOT require accounts, a database, IBM credentials, QPU
   access, hosting, or external services at runtime.

### Requirement 12 — Documentation (README)

**User story:** As a new user or reviewer, I want a README that explains how to
set up and run everything, so that I can reproduce the prototype.

#### Acceptance criteria

1. The README SHALL document how to install dependencies.
2. The README SHALL document how to start the app locally.
3. The README SHALL document how to regenerate the saved reference.
4. The README SHALL document how to run the tests.
5. The README SHALL be written in English.

### Requirement 13 — Correctness and test coverage (first milestone)

**User story:** As a maintainer, I want tests that lock in the ideal physics and
the API contract, so that regressions are caught.

#### Acceptance criteria

1. Tests SHALL verify the ideal probabilities P(1) = 0, 0.5, 1, and 0 at
   θ = 0, π/2, π, and 2π respectively, using exact probabilities and a numerical
   tolerance.
2. Shot-based tests SHALL verify that measurement counts sum to 1,024 and SHALL
   NOT require an exact 50/50 split at θ = π/2.
3. API tests SHALL verify that unsupported experiment IDs are rejected.
4. API tests SHALL verify that out-of-range θ values are rejected.
5. A learner SHALL be able to complete the Rabi lesson in the browser, and
   running a simulation at a different angle SHALL NOT overwrite the reference.

---

## Out of scope (deferred beyond the first milestone)

The following are explicitly **deferred** and SHALL NOT be implemented in the
first milestone:

1. **Ramsey interferometry lesson** (phase accumulation) — roadmap only.
2. **Hahn echo lesson** (refocusing a static detuning in a simplified model) —
   roadmap only.
3. Any claim or feature that estimates T₂ or hardware fidelity.
4. Experiment import and automatic lesson generation (phase two).
5. Accounts, databases, IBM credentials, QPU access, hosting, and external
   runtime services.

The two deferred lessons SHALL be added only after the Rabi lesson validates
that the lesson structure (content / experiment / result separation and the
reusable renderer) is reusable.
