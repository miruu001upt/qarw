"use strict";

/*
 * Reusable lesson renderer for "Experiments as Tutorials".
 *
 * This is a renderer, not a general-purpose engine: it understands a fixed set
 * of step types (intro, predict, reveal_reference, run_live, compare, quiz) and
 * renders each. It never executes arbitrary lesson logic.
 *
 * All simulation counts come from the backend (Qiskit Aer). The frontend never
 * synthesizes counts.
 */

const PI = Math.PI;

// ---------- small DOM helpers ----------
function el(tag, attrs = {}, children = []) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(attrs)) {
    if (key === "class") node.className = value;
    else if (key === "text") node.textContent = value;
    else if (key === "html") node.innerHTML = value;
    else if (key.startsWith("on") && typeof value === "function") {
      node.addEventListener(key.slice(2).toLowerCase(), value);
    } else node.setAttribute(key, value);
  }
  for (const child of [].concat(children)) {
    if (child == null) continue;
    node.appendChild(typeof child === "string" ? document.createTextNode(child) : child);
  }
  return node;
}

function clear(node) {
  while (node.firstChild) node.removeChild(node.firstChild);
}

// Format an angle in radians, also showing a readable multiple of pi.
function formatTheta(theta) {
  const inPi = theta / PI;
  let piPart;
  if (Math.abs(inPi) < 1e-9) piPart = "0";
  else if (Math.abs(inPi - 1) < 1e-9) piPart = "\u03c0";
  else if (Math.abs(inPi - 2) < 1e-9) piPart = "2\u03c0";
  else if (Math.abs(inPi - 0.5) < 1e-9) piPart = "\u03c0/2";
  else piPart = `${inPi.toFixed(2)}\u03c0`;
  return `${theta.toFixed(3)} rad (${piPart})`;
}

// ---------- API ----------
async function api(path, options) {
  const resp = await fetch(path, options);
  let body = null;
  try {
    body = await resp.json();
  } catch (_) {
    body = null;
  }
  if (!resp.ok) {
    const message = body && body.error ? body.error : "The request failed. Please try again.";
    throw new Error(message);
  }
  return body;
}

// ---------- chart rendering (same scale for reference and live) ----------
function barChart(title, subtitle, counts, shots, cssClass, maxScale) {
  const groups = ["0", "1"].map((outcome) => {
    const count = counts[outcome] || 0;
    const heightPct = maxScale > 0 ? (count / maxScale) * 100 : 0;
    return el("div", { class: "bar-group" }, [
      el("div", { class: "bar-count", text: String(count) }),
      el("div", { class: `bar ${cssClass}`, style: `height:${heightPct}%` }),
      el("div", { class: "bar-label", text: `|${outcome}\u27e9` }),
    ]);
  });
  return el("div", { class: "chart-card" }, [
    el("h4", { text: title }),
    el("p", { class: "chart-sub", text: subtitle }),
    el("div", { class: "bars" }, groups),
  ]);
}

// ---------- views ----------
const catalogView = document.getElementById("catalog-view");
const lessonView = document.getElementById("lesson-view");
const catalogList = document.getElementById("catalog-list");
const lessonContent = document.getElementById("lesson-content");
document.getElementById("back-button").addEventListener("click", showCatalog);

function showCatalog() {
  lessonView.classList.add("hidden");
  catalogView.classList.remove("hidden");
}

async function loadCatalog() {
  try {
    const data = await api("/api/lessons");
    clear(catalogList);
    for (const lesson of data.lessons) {
      const isAvailable = lesson.status === "available";
      const card = el("li", { class: `catalog-card ${lesson.status}` }, [
        el("div", {}, [
          el("div", { class: "title", text: lesson.title }),
          el("div", { class: "summary", text: lesson.summary || "" }),
        ]),
        el("span", {
          class: `badge ${lesson.status}`,
          text: isAvailable ? "Available" : "Coming soon",
        }),
      ]);
      if (isAvailable) card.addEventListener("click", () => openLesson(lesson.id));
      catalogList.appendChild(card);
    }
  } catch (err) {
    clear(catalogList);
    catalogList.appendChild(el("div", { class: "error-banner", text: err.message }));
  }
}

async function openLesson(lessonId) {
  try {
    const lesson = await api(`/api/lessons/${lessonId}`);
    renderLesson(lesson);
    catalogView.classList.add("hidden");
    lessonView.classList.remove("hidden");
    window.scrollTo(0, 0);
  } catch (err) {
    alert(err.message);
  }
}

// Per-lesson mutable interaction state.
function createState(lesson) {
  return {
    lesson,
    predicted: false,
    referenceRevealed: false,
    reference: null, // {counts, shots, params}
    live: null, // {counts, shots, params, idealP1}
    chosenTheta: lesson.parameter.min,
    answered: false,
  };
}

function renderLesson(lesson) {
  const state = createState(lesson);
  clear(lessonContent);

  lessonContent.appendChild(el("h2", { text: lesson.title }));
  lessonContent.appendChild(el("div", { class: "panel objective" }, [
    el("h3", { text: "Learning objective" }),
    el("p", { text: lesson.objective }),
  ]));

  // Circuit + settings framing.
  const s = lesson.settings;
  lessonContent.appendChild(el("div", { class: "panel" }, [
    el("h3", { text: "The circuit" }),
    el("p", { text: lesson.circuit.description }),
    el("div", { class: "circuit-diagram", text: lesson.circuit.diagram }),
    el("dl", { class: "settings-grid" }, [
      el("dt", { text: "Parameter varied" }),
      el("dd", { text: `${lesson.parameter.label}, ${lesson.parameter.min} to ${lesson.parameter.max.toFixed(3)} ${lesson.parameter.unit}` }),
      el("dt", { text: "Shots per run" }),
      el("dd", { text: String(s.shots) }),
      el("dt", { text: "Simulator" }),
      el("dd", { text: s.simulatorLabel }),
    ]),
    el("p", { class: "muted", text: s.shotExplanation }),
  ]));

  lessonContent.appendChild(el("div", { class: "panel disclaimer" }, [
    el("strong", { text: "Scope: " }),
    el("span", { text: lesson.disclaimer }),
  ]));

  // Render each step by its type.
  for (const step of lesson.steps) {
    const renderer = STEP_RENDERERS[step.type];
    if (!renderer) continue; // unknown step types are ignored by the renderer
    lessonContent.appendChild(renderer(step, state));
  }
}

// ---------- step renderers ----------
const STEP_RENDERERS = {
  intro(step) {
    return el("div", { class: "panel step" }, [
      el("div", { class: "step-title", text: step.title || "Intro" }),
      el("p", { text: step.body }),
    ]);
  },

  predict(step, state) {
    const panel = el("div", { class: "panel step" });
    panel.appendChild(el("div", { class: "step-title", text: step.title || "Predict" }));
    panel.appendChild(el("p", { text: step.prompt }));
    const choices = el("div", { class: "choices" });
    (step.choices || []).forEach((choice) => {
      const btn = el("button", { class: "choice", text: choice });
      btn.addEventListener("click", () => {
        state.predicted = true;
        choices.querySelectorAll(".choice").forEach((c) => c.classList.remove("selected"));
        btn.classList.add("selected");
        // Enable the reference reveal now that a prediction exists.
        const reveal = document.getElementById("reveal-reference-btn");
        if (reveal) reveal.disabled = false;
      });
      choices.appendChild(btn);
    });
    panel.appendChild(choices);
    return panel;
  },

  reveal_reference(step, state) {
    const panel = el("div", { class: "panel step" });
    panel.appendChild(el("div", { class: "step-title", text: step.title || "Reference" }));
    panel.appendChild(el("p", { text: step.body }));

    const chartHolder = el("div");
    const revealBtn = el("button", {
      class: "primary",
      id: "reveal-reference-btn",
      text: "Reveal reference result",
      disabled: "disabled",
    });
    const skip = el("button", {
      class: "link-button link-skip",
      text: "Skip prediction",
    });
    skip.addEventListener("click", () => {
      state.predicted = true;
      revealBtn.disabled = false;
    });

    revealBtn.addEventListener("click", async () => {
      revealBtn.disabled = true;
      revealBtn.textContent = "Loading reference\u2026";
      try {
        const ref = await api(`/api/reference/${state.lesson.referenceId}`);
        state.reference = ref;
        state.referenceRevealed = true;
        clear(chartHolder);
        const theta = ref.params.theta;
        chartHolder.appendChild(
          barChart(
            "Reference distribution",
            `\u03b8 = ${formatTheta(theta)}, ${ref.shots} shots`,
            ref.counts,
            ref.shots,
            "ref",
            ref.shots
          )
        );
        revealBtn.classList.add("hidden");
        skip.classList.add("hidden");
        // Enable the run button now that a reference baseline exists.
        const runBtn = document.getElementById("run-sim-btn");
        if (runBtn) runBtn.disabled = false;
      } catch (err) {
        clear(chartHolder);
        chartHolder.appendChild(el("div", { class: "error-banner", text: err.message }));
        revealBtn.disabled = false;
        revealBtn.textContent = "Reveal reference result";
      }
    });

    panel.appendChild(el("div", {}, [revealBtn, skip]));
    panel.appendChild(chartHolder);
    return panel;
  },

  run_live(step, state) {
    const lesson = state.lesson;
    const p = lesson.parameter;
    const panel = el("div", { class: "panel step" });
    panel.appendChild(el("div", { class: "step-title", text: step.title || "Run" }));
    panel.appendChild(el("p", { text: step.body }));

    const readout = el("span", { class: "theta-readout", text: formatTheta(state.chosenTheta) });
    const slider = el("input", {
      type: "range",
      min: String(p.min),
      max: String(p.max),
      step: String(p.step),
      value: String(state.chosenTheta),
    });
    // Slider only updates the chosen angle; it never runs the simulation.
    slider.addEventListener("input", () => {
      state.chosenTheta = parseFloat(slider.value);
      readout.textContent = formatTheta(state.chosenTheta);
    });

    const runBtn = el("button", {
      class: "primary",
      id: "run-sim-btn",
      text: "Run simulation",
      disabled: "disabled",
    });
    const status = el("span", { class: "status-running hidden", text: "Running\u2026" });
    const errorHolder = el("div");
    const liveChartHolder = el("div", { class: "charts" });

    runBtn.addEventListener("click", async () => {
      clear(errorHolder);
      runBtn.disabled = true;
      status.classList.remove("hidden");
      try {
        const result = await api("/api/simulate", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            experimentId: lesson.experimentId,
            params: { theta: state.chosenTheta },
            shots: lesson.settings.shots,
          }),
        });
        state.live = result;
        renderComparison(state, liveChartHolder);
        refreshCompareStep(state);
      } catch (err) {
        errorHolder.appendChild(el("div", { class: "error-banner", text: err.message }));
      } finally {
        status.classList.add("hidden");
        runBtn.disabled = false;
      }
    });

    panel.appendChild(el("div", { class: "slider-row" }, [
      el("label", { text: p.label }),
      slider,
      readout,
    ]));
    panel.appendChild(el("p", { class: "muted", text: "Moving the slider only chooses the angle. Click the button to run." }));
    panel.appendChild(el("div", {}, [runBtn, status]));
    panel.appendChild(errorHolder);
    panel.appendChild(liveChartHolder);
    return panel;
  },

  compare(step, state) {
    const panel = el("div", { class: "panel step", id: "compare-step" });
    panel.appendChild(el("div", { class: "step-title", text: step.title || "Compare" }));
    panel.appendChild(el("p", { text: step.body }));
    panel.appendChild(el("div", { id: "compare-table-holder" }, [
      el("p", { class: "muted", text: "Run a simulation above to compare theory with your observed result." }),
    ]));
    return panel;
  },

  quiz(step, state) {
    const panel = el("div", { class: "panel step" });
    panel.appendChild(el("div", { class: "step-title", text: step.title || "Quiz" }));
    panel.appendChild(el("h3", { text: step.question }));
    const choices = el("div", { class: "choices" });
    const feedback = el("div");
    (step.choices || []).forEach((choice, index) => {
      const btn = el("button", { class: "choice", text: choice });
      btn.addEventListener("click", () => {
        if (state.answered) return;
        state.answered = true;
        const correct = index === step.answerIndex;
        choices.querySelectorAll(".choice").forEach((c, i) => {
          c.disabled = true;
          if (i === step.answerIndex) c.classList.add("correct");
        });
        if (!correct) btn.classList.add("incorrect");
        clear(feedback);
        feedback.appendChild(el("div", {
          class: `feedback ${correct ? "correct" : "incorrect"}`,
          text: correct ? step.feedbackCorrect : step.feedbackIncorrect,
        }));
      });
      choices.appendChild(btn);
    });
    panel.appendChild(choices);
    panel.appendChild(feedback);
    return panel;
  },
};

// Render both distributions on the same scale (max = shots).
function renderComparison(state, holder) {
  clear(holder);
  const scale = state.lesson.settings.shots;
  if (state.reference) {
    const t = state.reference.params.theta;
    holder.appendChild(
      barChart(
        "Reference",
        `\u03b8 = ${formatTheta(t)}, ${state.reference.shots} shots`,
        state.reference.counts,
        state.reference.shots,
        "ref",
        scale
      )
    );
  }
  if (state.live) {
    const t = state.live.params.theta;
    holder.appendChild(
      barChart(
        "Your live run",
        `\u03b8 = ${formatTheta(t)}, ${state.live.shots} shots`,
        state.live.counts,
        state.live.shots,
        "live",
        scale
      )
    );
  }
}

// Fill the compare step's theory-vs-observed table after a live run.
function refreshCompareStep(state) {
  const holder = document.getElementById("compare-table-holder");
  if (!holder || !state.live) return;
  const theta = state.live.params.theta;
  const shots = state.live.shots;
  const ones = state.live.counts["1"] || 0;
  const observed = ones / shots;
  const ideal = state.live.idealP1;
  clear(holder);
  holder.appendChild(
    el("table", { class: "compare-table" }, [
      el("tr", {}, [el("th", { text: "Quantity" }), el("th", { text: "Value" })]),
      el("tr", {}, [
        el("td", { text: "Angle \u03b8" }),
        el("td", { text: formatTheta(theta) }),
      ]),
      el("tr", {}, [
        el("td", { text: "Theoretical P(1) = sin\u00b2(\u03b8/2)" }),
        el("td", { text: ideal.toFixed(4) }),
      ]),
      el("tr", {}, [
        el("td", { text: "Observed frequency = counts['1'] / shots" }),
        el("td", { text: `${ones} / ${shots} = ${observed.toFixed(4)}` }),
      ]),
    ])
  );
  holder.appendChild(
    el("p", {
      class: "muted",
      text: "The observed frequency is random and varies between runs, so it will rarely equal the theoretical value exactly. Run again to see it change.",
    })
  );
}

// ---------- boot ----------
loadCatalog();
