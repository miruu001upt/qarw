# Presentation speech — Experiments as Tutorials

A spoken-style script in plain language. Speaker notes are in _italics_.
Aim: about 6–8 minutes. Say it in your own words; this is a guide, not a script
to read word-for-word.

---

## 1. Opening (about 30 seconds)

"Hi everyone. I built a small web app called **Experiments as Tutorials**. The
idea is simple: instead of learning quantum concepts only from equations on a
slide, you learn them by *doing a little experiment yourself* — you make a
guess, you run a simulation, and you see what actually happens.

Today I'll show you the first lesson, which is about something called **Rabi
oscillations**. Don't worry if that sounds intimidating — by the end of this,
it'll feel pretty intuitive."

_Have the app already open in the browser on the catalog page._

---

## 2. The big idea (about 1 minute)

"Here's the problem I wanted to solve. When you first learn quantum computing,
you get hit with a lot of math right away, and it's easy to memorize formulas
without really *feeling* what they mean.

So I took inspiration from learning apps like Brilliant, where you learn one
small idea at a time by interacting with it. My app does the same thing, but for
quantum experiments. Each lesson walks you through one concept with a single,
hands-on interaction — nothing overwhelming."

---

## 3. What is a qubit and this experiment (about 1.5 minutes)

_Keep this simple and confident. You don't need to be an expert — just explain
it the way you'd explain it to a friend._

"Quick background. A regular computer bit is either 0 or 1. A **qubit** — a
quantum bit — can be in a mix of both until you measure it. When you finally
measure it, it 'picks' a 0 or a 1, with some probability.

In this experiment we do three things to one qubit:
1. We start it in the state **0**.
2. We give it a nudge — a rotation. The amount we rotate it is an angle we call
   **theta** (θ).
3. We measure it, and see whether we get a 0 or a 1.

Here's the intuition: if we barely rotate it, it stays near 0, so we almost
always measure 0. If we rotate it halfway, it's a coin flip — about 50/50. If we
rotate it all the way, it flips to 1, so we always measure 1. As we keep turning
the angle, the chance of getting a 1 goes up and down in a smooth wave. **That
wave is the Rabi oscillation.**"

_If asked 'what's physically rotating it?' — answer: in a real device it's a
control pulse, like a precisely timed microwave signal. In this app we model
that as an idealized rotation. (See the honesty slide later.)_

---

## 4. Live demo (about 2.5 minutes) — the main event

_Click into the Rabi lesson now. Go slowly and narrate each step._

"Let me show you. I'll open the Rabi lesson.

**Step one — it asks me to predict.** Before I run anything, it asks: at a
half-rotation, how often do you think we'll measure a 1? I'll guess 'about half
the time.' Making a prediction first is the whole point — it makes you actually
think.

**Step two — it reveals a reference result.** This is a result I computed
*ahead of time* and saved, so there's always a stable example to compare
against. You can see it ran the experiment 1,024 times — each run is called a
**shot** — and it came out close to 50/50. So my guess was right.

**Step three — now I run my own.** I move this slider to pick a different angle,
and I click **Run simulation**. This isn't fake — behind the scenes it's running
a real quantum simulator called Qiskit Aer and giving me back real results.

Watch what happens at a full rotation: now it's measuring 1 almost every single
time. And here's the neat part —"

_Run the same angle two or three times in a row._

"— if I run it again at the same angle, the numbers are slightly different each
time. That's not a bug. That's quantum measurement being genuinely random. The
app shows you two numbers side by side: the **theory**, which is the exact
probability, and the **observed result**, which is what my runs actually got.
They're close but never exactly equal — just like flipping a real coin 1,000
times won't give you exactly 500 heads."

_This contrast — theory vs. observation — is the key teaching moment. Pause on
it._

"**Step four — a quick question** to check I understood it, and then it explains
the answer."

---

## 5. How it's built (about 1 minute) — keep it light

"Very briefly on how it works, since this is a technical crowd.

It's a single local web app. The backend is Python with FastAPI, and the actual
quantum simulation runs on Qiskit Aer. The frontend is just plain HTML and
JavaScript — no heavy frameworks.

The thing I'm most happy with is that I kept three things separate:
- the **lesson text** you read,
- the **experiment** that defines the circuit,
- and the **saved results**.

That means I can edit the lesson wording without ever touching the simulator
code. And it's locked down — the web page can only ask for experiments I've
approved, with valid settings. It can't run just anything. There's also a set of
tests that check the physics is correct and that bad inputs get rejected."

---

## 6. Being honest about what it is NOT (about 30 seconds)

_This slide earns you a lot of credit. Scientists respect knowing your limits._

"One thing I want to be upfront about. This is a teaching tool, not a hardware
simulator. That rotation I mentioned stands in for a real control pulse, but I'm
**not** modeling a real physical quantum device, its noise, or its electronics.
And it does **not** measure real-world things like qubit lifetimes or hardware
quality. It teaches the ideal concept, cleanly."

---

## 7. What's next (about 30 seconds)

"For now there's one finished lesson. Because I built the structure to be
reusable, two more are on the roadmap: **Ramsey interferometry** and the **Hahn
echo** — both about how qubits lose and recover information over time.

And the whole thing runs in your browser through GitHub Codespaces, so anyone
can try it without installing anything."

---

## 8. Closing (about 15 seconds)

"So that's **Experiments as Tutorials** — learning quantum ideas by actually
playing with them, one small experiment at a time. Thanks for watching, and I'm
happy to take any questions."

---

## Likely questions + simple answers

**"What's actually rotating the qubit?"**
In a real machine, a carefully timed pulse — think a microwave signal. Here I
model it as an ideal rotation by an angle, to keep the concept clean.

**"Why does the result change every time you run it?"**
Because measuring a qubit is random by nature. The angle sets the *probability*
of getting a 1, not a guaranteed answer. Run it many times and the average lines
up with the theory — like coin flips.

**"What's a 'shot'?"**
One run of the experiment: prepare the qubit, rotate it, measure it. I do 1,024
shots per experiment and count how many 0s and 1s I got.

**"Is this a real quantum computer?"**
No — it's a simulator running on a normal computer. It uses Qiskit Aer, which is
the standard tool for simulating quantum circuits. No real quantum hardware is
involved.

**"What does 'sin squared theta over two' mean?"**
It's just the formula for the probability of measuring a 1 at a given angle. You
don't need the math to use the app — the app shows you the number. At a
half-turn it's 0.5, at a full turn it's 1, and so on. It traces out that wave.

**"Could it run on real hardware later?"**
In principle the structure allows swapping the simulator for a real backend, but
that's out of scope. Right now it's purely a local teaching tool.
