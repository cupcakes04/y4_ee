# Practical 4 Guide: Trajectory Tracking and Robustness

This guide covers `EEEE4138 Practical 4 Guided Laboratory.pdf` (cited as **[P4 §n]**). It builds on your Lab 3 model `Practical3_Cascaded_PD.slx` with `student_id = 19`, X configuration.
**Lab 4 is CW Task 2** (35 of 100 marks, due 2026-12-20). The six baseline runs required here are the Task 2 evidence.

> **How this guide differs from Labs 1–3:** those guides gave you finished block code to read. Here **you write the code**, and the guide gives the facts, the target and a gate for each step.
> You move to the next step only after you pass the current step's gate.

---

## How we work

1. **One step at a time.** Open only the current step. Later steps are outlines, and I fill in their detail when you unlock them.
2. Each step has four parts. **🎯 Goal** says what the step adds. **📖 Facts** are what you need, with sources. **🛠 You do** is the work. **✅ Gate** is how we both know you're competent.
3. **You** build and answer. Send me your code, plots or answers in chat. **I** check them against the brief and the slides, recompute numbers, and tick the gate in the [Gate log](#gate-log).
4. **When stuck**, say "stuck on X" and I give the smallest help first. The ladder is: which fact applies → skeleton with gaps → hint at the kind of gap → I fill it and you say why. "Just show me" is always allowed. It's logged, not judged.
5. A gate is passed when you can **do it and explain it without the guide open**. Checker passing alone is not the gate.

### Progress

| Step | What | Gate |
| :--- | :--- | :--- |
| 0 | Setup and what's new | ☐ |
| 1 | Reference: timing, Case C square, Case A circle | ☐ |
| 2 | Reference: Case B helix and yaw unwrapping | ☐ |
| 3 | Controller: feedforward | ☐ |
| 4 | Motor stage (first-order lag + bypass) | ☐ |
| 5 | Logs, settings, the seven runs | ☐ |
| 6 | Analysis: answer (a)–(f), payload / drag / lag → CW Task 2 text | ☐ |

---

## Step 0: Setup and what's new

### 🎯 Goal
Get a working copy of the model and know exactly which three things Lab 4 adds.

### 📖 Facts

**Lab 3 → Lab 4 changes** [P4 §2, §4, §5]. Grey = keep as is, blue = changed, red = new.

```mermaid
flowchart LR
    classDef reused fill:#e5e7eb,stroke:#6b7280,color:#111
    classDef changed fill:#dbeafe,stroke:#2563eb,color:#111
    classDef new fill:#fee2e2,stroke:#dc2626,color:#111

    CLK["Clock"]:::reused --> REF["Reference<br/>practical4_reference(t, caseId)<br/>r: 11x1"]:::new
    CID["caseId"]:::new --> REF
    REF -->|"pRef, vRef, aRef, yawRef"| POS["PositionPD<br/>+ feedforward"]:::changed
    REF -->|"yawRateRef"| ATT["AttitudePD<br/>+ yaw-rate feedforward"]:::changed
    POS -->|"attDes"| ATT
    POS -->|"Tcmd"| MUX["Mux"]:::reused
    ATT -->|"M"| MUX
    MUX --> AL["Allocation"]:::reused --> SAT["Saturation<br/>0..Omega_max"]:::reused
    SAT -->|"OmegaCmd"| MOT["Motor stage<br/>tau_m lag + Switch bypass"]:::new
    MOT -->|"Omega"| PLANT["RotorLoads → StateDerivative → Integrator (X0)"]:::reused
    PLANT -->|"X"| POS
    PLANT -->|"X"| ATT
```

| # | New in Lab 4 | Why |
| :--- | :--- | :--- |
| 1 | **Moving reference** `r` (11 elements: position, velocity, acceleration, yaw, yaw rate) replaces Lab 3's step `pRef`/`eRef` | The aircraft now follows a path, not a step |
| 2 | **Feedforward** in both PD blocks | A PD that only sees error always lags a moving target |
| 3 | **Motor lag** between Saturation and RotorLoads, with a Switch to bypass it | Real motors can't change speed instantly. The Switch isolates this effect |

**Not changed** [P4 §1]: plant, allocation, parameters, gains (`wnXY = 0.70`, `wnD = 1.00`, `wnAtt = 6.00`, `zeta = 1`), `Omega_max = 800`. Controller compensation always uses `m_nom`. Only the payload test changes the plant mass `m`.

**Supplied files** [P4 Prep 2]: `Student_Support.zip` holds `practical4_reference.m` (a template that errors on purpose until you implement it), `quintic_timing.m`, `check_practical4_reference.m`, `plot_practical4_reference.m`, `practical4_run.m` and `save_practical45.m`.
⚠️ **It is not in this repo or in your Downloads module zip. Get it from Moodle first.**

### 🛠 You do
1. Copy `practical3_setup.m` and `practical2_parameters.m` from `Lab3_S20617556/` into this folder. The PDF names the folder `Practical4_Sxx`; rename it if your submission needs that.
2. Open the Lab 3 model, then **Save As** `Practical4_Tracking.slx` in this folder. The Lab 3 file stays untouched.
3. Unzip `Student_Support.zip` here and select this folder in MATLAB's Current Folder.
4. Read the PDF once, end to end (6 pages). Don't build anything yet.

### ✅ Gate 0
- [ ] `Practical4_Tracking.slx` opens and runs with Lab 3 settings (it still hovers).
- [ ] The support files are in the folder.
- [ ] Without looking, tell me the **three new things** and **which existing block each one touches**.

---

## Step 1: Reference generator: timing, Case C (square), Case A (circle)

### 🎯 Goal
Write `practical4_reference.m` for Cases C and A. It returns the 11×1 `r` for any time `t`.

### 📖 Facts

**Output layout** [P4 §2]

| `r` elements | Meaning | Units |
| :--- | :--- | :--- |
| 1–3 | desired N, E, D position | m |
| 4–6 | desired NED velocity | m/s |
| 7–9 | desired NED acceleration | m/s² |
| 10 | desired yaw, **continuous (unwrapped)** | rad |
| 11 | desired yaw rate | rad/s |

**Quintic timing** [P4 §2; T6-I p35–38; T6-II p3]. This is the same S(s) you met in T6. With $s = \text{clamp}\big((t-t_0)/D,\,0,\,1\big)$:

$$S = 10s^3 - 15s^4 + 6s^5,\qquad \dot S = \frac{S'(s)}{D} = \frac{30s^2-60s^3+30s^4}{D},\qquad \ddot S = \frac{S''(s)}{D^2} = \frac{60s-180s^2+120s^3}{D^2}$$

- `quintic_timing(t,t0,D)` returns $S, \dot S, \ddot S$ **already per second**, so don't divide by D again. The $1/D$ is the chain rule ($ds/dt = 1/D$, T6-I p37).
- The clamp makes $S = 0$ before the segment and $S = 1$ after it, with $\dot S = \ddot S = 0$ in both. So **outside its time window a segment holds its endpoint at rest**.

**Straight segment a → b** [P4 §2]:
$$p = a + (b-a)S,\qquad v = (b-a)\dot S,\qquad a_{\text{ref}} = (b-a)\ddot S$$

**Circle of radius R at angle α(t)** [P4 §3; T6-II p23–24]:
$$N = R\cos\alpha,\quad E = R\sin\alpha$$
$$\dot N = -R\sin\alpha\,\dot\alpha,\quad \dot E = R\cos\alpha\,\dot\alpha$$
$$\ddot N = -R\cos\alpha\,\dot\alpha^2 - R\sin\alpha\,\ddot\alpha,\quad \ddot E = -R\sin\alpha\,\dot\alpha^2 + R\cos\alpha\,\ddot\alpha$$

**The cases** [P4 §2–3]. NED: height $h = -p_D$.

| Case | Sequence | Yaw | Stop |
| :--- | :--- | :--- | :--- |
| **C square** | Start (0,0,0). Climb to h = 100 in 60 s. Then 4 straight sides, 30 s each: (0,0)→(50,0)→(50,50)→(0,50)→(0,0) at $p_D = -100$. Hold 10 s | 0, rate 0 | 190 s |
| **A circle** | Start (N,E,h) = (25,0,0). Climb to h = 100 in 60 s at N = 25, E = 0, $p_D = -100S$. Then $t_0 = 60$, $D = 120$: $\alpha = 2\pi S$, $\dot\alpha = 2\pi\dot S$, $\ddot\alpha = 2\pi\ddot S$, R = 25. Hold 10 s | climb: π, rate 0. Circle: $\pi + \alpha$, rate $\dot\alpha$ | 190 s |

**Code shape** (a hint, not the answer): `r` is piecewise in time, so the function is `if caseId == … / if t < … / elseif …` blocks. Each block computes `p`, `v`, `a`, `yaw`, `yawRate`, and one line at the end stacks them into `r`.

### 🛠 You do
1. Write Case C first (straight lines only), then Case A.
2. Run `check_practical4_reference`. It tests all three cases, so Case B failures are expected until Step 2. Fix every A/C failure.
3. Run `plot_practical4_reference(1)` and `plot_practical4_reference(3)` and **look** at them. The checker only samples some instants [P4 §3].

### ✅ Gate 1
- [ ] The checker passes for A and C. The plots look right, and you tell me **one thing you checked by eye**.
- [ ] **Predict before plotting:** at what time is Case A's circle speed highest, and is the acceleration there tangential, centripetal or both?
- [ ] Answer **(a)** Why is D negative during a climb? **(b)** Which terms in the circle acceleration are tangential and which are centripetal? [P4 §7]
- [ ] Explain why yaw = π + α makes the aircraft **face the centre**. Use α = 0 (where is the aircraft, and which way does yaw = π point?).

---

## Step 2: Case B helix and yaw unwrapping

### 🎯 Goal
Add Case B, the longest and fiddliest case, and understand why yaw must be unwrapped.

### 📖 Facts

**Climb speed profile** [P4 §3]: $v_h$ ramps 0 → $v_c = 1/6$ m/s over 0–30 s, holds $v_c$ to 600 s, then ramps to 0 over 600–630 s. $I(s) = 2.5s^4 - 3s^5 + s^6$ is $\int_0^s S\,ds$.

| Interval | $h$ | $v_h$ | $a_h$ |
| :--- | :--- | :--- | :--- |
| 0–30 s, $s = t/30$ | $v_c\cdot 30\, I(s)$ | $v_c S(s)$ | $v_c S'(s)/30$ |
| 30–600 s | $2.5 + v_c(t-30)$ | $v_c$ | 0 |
| 600–630 s, $s = (t-600)/30$ | $97.5 + v_c\cdot 30\,(s - I(s))$ | $v_c(1-S(s))$ | $-v_c S'(s)/30$ |

Then $p_D = -h$, $V_D = -v_h$, $A_D = -a_h$.

**Helix** (0–630 s): R = 20, $\alpha = 2\pi h/20$, $\dot\alpha = 2\pi v_h/20$, $\ddot\alpha = 2\pi a_h/20$, plugged into the Step 1 circle equations. Yaw = π + α.
**Radial transfer** (630–660 s): straight segment [20; 0; −100] → [25; 0; −100]. Hold yaw = 11π.
**Final circle** (660–780 s): $\alpha = 10\pi + 2\pi S\big((t-660)/120\big)$, yaw = π + α, ending at 13π. Then hold to 790 s.

**Unwrapped yaw** [P4 §3, §4]: the reference yaw keeps counting (π → 13π). The **error** is wrapped inside AttitudePD with `atan2(sin e, cos e)`, as in Lab 3.

### 🛠 You do
1. Implement Case B. Rerun the checker until everything passes, then `plot_practical4_reference(2)`.
2. Work the checkpoint below **by hand first**, then compare with the plot.

### ✅ Gate 2
- [ ] The checker fully passes, and all three plots have been inspected.
- [ ] **Checkpoint [P4 §3]:** compute h at 30, 600 and 630 s. Explain why the climb is **not** $v_c \times 630$.
- [ ] Explain why adding 2π changes the unwrapped yaw but not the direction the aircraft physically points.
- [ ] Answer **(c)** Why is an unwrapped yaw reference needed? Give a concrete failure if you wrapped `r(10)` itself.

---

## Step 3: Controller feedforward

> 🔒 **Outline.** I'll expand this when Gate 2 is passed.

### 🎯 Goal
Change PositionPD and AttitudePD so they use the reference's velocity, acceleration and yaw rate, not just its position.

### 📖 Facts (headline)
- New outer law [P4 §4]: $a_{\text{cmd}} = a_{\text{ref}} + k_p(p_{\text{ref}} - p) + k_d(v_{\text{ref}} - v_{\text{NED}})$, with $k_p = [\omega_{XY}^2; \omega_{XY}^2; \omega_D^2]$ and $k_d = 2\zeta[\omega_{XY}; \omega_{XY}; \omega_D]$. Compare it with your Lab 3 PositionPD line by line.
- Keep everything else from Lab 3: vertical accel limit, tilt compensation $T = m_{\text{nom}}(g - a_D)/(\cos\phi\cos\theta)$, the guarded denominator, tilt limits, the yaw rotation into heading axes, and **negative pitch for forward**.
- AttitudePD damping becomes $(\omega - \omega_f)$, where $\omega_f = [-\sin\theta;\ \sin\phi\cos\theta;\ \cos\phi\cos\theta]\,\dot\psi_{\text{ref}}$. That vector is the **ψ̇ column of the Euler-rate → body-rate map** from T2 panel 3.

### ✅ Gate 3 (preview)
- PDF checkpoint: why $v_{\text{ref}} - v_{\text{NED}}$ and not $-v_{\text{NED}}$? Which terms would be missing with the unchanged Lab 3 controller?
- **Predict a number:** in Case B's steady climb ($v_c = 1/6$ m/s) with the **Lab 3** vertical law, what steady height error does the D-term cause?
- Walk me through your edited PositionPD: where each element of `r` enters.

---

## Step 4: Motor stage

> 🔒 **Outline.**

- $\tau_m \dot\Omega + \Omega = \Omega_{\text{cmd}}$, $\tau_m = 0.020$ s: a vector Integrator, IC `Omega0 = ones(4,1)*sqrt(m_nom*g/(4*kT))` [P4 §5].
- Switch: top = lagged Ω, middle = `lagEnabled`, bottom = clipped Ω_cmd, criterion `u2 >= 0.5`.
- Gate preview: apply the T5-I motor-lag stability rule ($k_d > \tau k_p$) to your **attitude** loop. Stable? Answer **(e)**: why measure the limit statistic **before** the lag?

## Step 5: Logs, settings, runs

> 🔒 **Outline.**

- 7 logs with exact names and widths [P4 §6]. `cmd_log` → `load_log`. `Omega_cmd_log` (before lag) and `Omega_log` (after the Switch) are new and moved.
- ode4, fixed step 0.005 s, logging 0.02 s. Set `X0` from the path start every run.
- Runs: nominal A, B, C, plus Case A payload, drag and motor (6 baseline runs), plus `motor` with `solverStep = 0.0025`, `runTag = 'fine'`. Full 190/790/190 s.
- Gate preview: all 7 `results/PD_*` folders exist, you have filled a metrics table from `summary.csv`, and you can answer **(f)**.

## Step 6: Analysis → CW Task 2

> 🔒 **Outline.**

- Answer **(d)**: why can payload leave a **persistent** error with PD? Predict its size and sign before reading the run.
- For drag and motor lag, explain each effect **using the logged signals** (which log shows it, and when).
- For Case B, give metrics per phase. Decide whether to retune; if you do, keep the original run as well.
- Gate: your own short paragraphs, which I check against the runs. They become the CW Task 2 discussion.

---

## Gate log

| Step | Passed | Notes (what landed, what needed help) |
| :--- | :--- | :--- |
| 0 | | |
| 1 | | |
| 2 | | |
| 3 | | |
| 4 | | |
| 5 | | |
| 6 | | |
