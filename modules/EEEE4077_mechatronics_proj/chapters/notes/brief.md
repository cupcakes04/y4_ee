# Project brief — read this first

Everything a new session needs that isn't in the design: who, what was promised, what the supervisor wants, why things are the way they are.
Update the decision log when a decision changes; don't let it drift into a chat log.

## 0. The project in plain terms

**Problem.** Most indoor mobile robots (warehouse AMRs) navigate with a single-plane 2D LiDAR and Nav2-style costmaps. A costmap is a snapshot grid: a walking person is just occupied cells *now*, with no identity and no velocity. The local controller therefore plans against where people are, not where they will be — so it may brake, hesitate or detour for someone who will be gone by the time the robot arrives, or drive into the spot someone is about to walk into. 3D LiDAR / heavy GPU perception can help but is costly; the cheap robots are the ones stuck with this.

**Idea.** Add a cheap camera. The camera says *which* returns are people/objects and keeps their identity over time; the LiDAR gives their exact range. Fuse the two into tracks with position and velocity (Kalman filter), predict a couple of seconds ahead (constant velocity + growing uncertainty), and let Nav2's MPPI controller score its candidate trajectories against those predictions through a custom critic plugin. Static walls stay in the normal costmap.

**What the project delivers.** (1) A Gazebo simulation of a diff-drive robot with LiDAR + camera in aisle-like spaces with walking people; (2) the fusion/tracking pipeline; (3) the predictive MPPI critic; (4) an automated test harness that compares stock Nav2 against the system, separating "knowing what the obstacle is" from "predicting where it goes", under varying speeds, patterns, crowd density and perception error. Simulation only for the degree; real hardware later as a personal goal.

**Honest status of the idea.** The gap is real (no shipped Nav2 MPPI critic uses tracked obstacles [L1]) but the payoff is unproven: Nav2's maintainers say stock MPPI already copes with moving obstacles [L1]. Measuring that baseline first (Q1) decides how the contribution is framed. Details: [design.md](design.md).

## 1. Identity

| | |
|---|---|
| Title | Vision-Augmented Mobile Robot Navigation in Dynamic Environments |
| Code | SD-MEng-26-01 (spec: [`raw/general/FYP Specification - SD-MEng-26-01.docx`](../../raw/general/)) |
| Supervisor / Moderator | Dr Shalini Darmaraju / Ir Dr Daniel Pu |
| Ratio | HW 0% · SW 60% · Research 40% — simulation only, workstation only |
| Software named in spec | Ubuntu, ROS 2, Nav2, Gazebo; Python or C++; NumPy + Matplotlib |
| SDGs | 9 (Industry, Innovation, Infrastructure), 8 (Decent Work) |

## 2. Binding commitments

### 2a. Spec (supervisor-written, binding)

Objectives: (1) review literature on vision-augmented navigation, camera–range integration, tracking, motion prediction; (2) indoor robot sim + **adapt existing detection/tracking on simulated camera images** combined with planar range for obstacle position & velocity; (3) feed short-term motion predictions into local planning/collision avoidance **using an existing navigation framework**; (4) evaluate vs range-only navigation, plus comparisons separating **visual information** from **motion prediction**, varying speed, movement pattern, density.

Metrics named: **tracking accuracy, navigation success, collisions, travel time, waiting time, computation time**.
Deliverables: literature review · configurable sim + detection/tracking with documented code · navigation prototype · comparative results with **reproducible scenarios and video demos** · final report.

### 2b. Submitted proposal (Nov 2026)

Context only, in [`archive/`](../../archive/2026-11_proposal/). Its numeric targets were unsourced hypotheses: **not goals, don't tune or design toward them.** Only carry-over is naming: C0 / C1 / C2 = B0 / P-v0 / P.

## 3. Supervisor guidance (from meeting records 1–6)

Context, **not rules**. Adopt a point only where it holds on its own merits; the spec (§2a) is the only binding document.

- Baselines/SOTA considered before scope (mtg 2). Holds on merit — a weak baseline invalidates every result → tuned B0, B1, bounded prior-art pass.
- Literature review that "reverse engineers" the built system (mtg 4). Matches how we work: literature justifies choices after the fact.
- Agreed ablation: 2D LiDAR / + detection / + tracking & prediction (mtg 4).
- Presentation style: tables and charts up front, little text; diagrams **top-down**; objectives general (detail goes in methodology); Gantt big with autumn/spring shading; slide 1 should set up the established LiDAR-based space → freezing problem → methods (mtg 5–6).
- Hardware budget context: projects typically capped by hardware cost (~RM700) (mtg 1).
- Meetings roughly weekly, 1 h, recorded in `chapters/deliverables/meetings/`.

## 4. The student (how to work with them)

**Why they're doing this (2026-11-27).** The FYP is where they close the loop from perception to motion by building it themselves: depth at the perception ↔ control interface (fusion, prediction, the critic), working competence in ROS 2 / Nav2 / Gazebo, and real practice at shipping running systems instead of plans. Their earlier work leaned to planning and architecture; production is the gap. Academic reporting matters less to them and is delegated to the agent (AGENTS.md §4).

**So:** they build, the agent reviews. Concepts are learned by explain-back (they read, explain it back, get corrected until the concept map is right), which worked for ROS 2; what was missing there was writing the code. Depth per topic: [stack.md](stack.md).

- **Perception specialist** (detection, tracking, datasets, domain adaptation). Assume a tuned detector exists; don't teach or design detectors.
- Comfortable with fusion-type maths (homography, frames, control), not a fusion specialist. Strong Python and system architecture; C++ capable but slow — keep C++ to the critic.
- ROS 2 core, launch, tf2, URDF/RViz done (Nov 2026, `concepts/ROS2_notes`). Nav2 and Gazebo not yet.
- Writes the build track themselves (loop: [ws/README.md](../../ws/README.md)). Cares about engineering rigour, not marks; wants no fluff and no wasted time chasing data.
- Machines: **laptop** (main dev) Ubuntu 24.04 + ROS 2 Jazzy native, 8 cores / 13 GB, Gazebo not yet installed. **PC** with RTX GPU under WSL2, for heavy jobs only.
- Handles all git themselves. Will build real hardware later as a personal, self-funded goal (Pi/Orange Pi class).

## 5. Decision log

| Date | Decision | Why |
|---|---|---|
| 2026-12-12 | The critic's plugin plumbing (pluginlib registration, plugin XML, CMake, class shell, Jazzy C++ types) is configuration code: the agent builds it. The critic's **cost** stays Depth under the 2026-12-03 rule | Student: a fixed pattern no assessment looks at, load chain already understood; the cost is the thesis contribution (P) and will be questioned. Revisit if a load failure costs > 30 min |
| 2026-12-12 | Critic on/off by launch argument (`nav.launch.py critic:=true` writes a temp params copy with the critic appended); B0's params file is never edited. Class `mppi::critics::DynamicObstacleCritic` from the start | B0 can't drift by accident; one variable changes between B0 and P; no rename at M3 |
| 2026-11-16 | "SOTA" = industry-grade rigour (tuned baselines, fair comparisons, standard packages), not novelty | Student's definition |
| 2026-11-16 | Premise reframed from "fix freezing" to "does prediction help, by how much, under realistic perception error" | Nav2 maintainers state stock MPPI already handles dynamic obstacles well [L1]; must be measured (Q1) |
| 2026-11-16 | Order: harness + B0 → critic on GT → fusion | Risk-first; isolates controller value from perception |
| 2026-11-16 | Detection in sim: real detector on rendered camera images (**P-cam**, satisfies spec) for tracking accuracy + a subset of runs; **synthetic detector** with noise calibrated from P-cam for large batches and sweeps | Spec requires simulated images; batches need speed on the laptop |
| 2026-11-16 | Hardware is personal, off the critical path; spec stays HW 0% | Spec + student bandwidth |
| 2026-11-16 | Literature just-in-time; claim tags `[L]/[M]/[E]` (`[M]` form changed 2026-11-27, below); debt list instead of blocking | Student preference; thesis guide accepts docs/tutorials/libraries as literature |
| 2026-11-16 | Midterm meeting wk 16 (by 18 Dec): sim demo + first B0 numbers | Forcing function for M1–M2 |
| 2026-11-17 | Map generated by script from world geometry; no AMCL in early runs (static `map→odom` + sim odom); AMCL later as a realism check | Exact, reproducible map; localisation errors would pollute B0 with failures unrelated to dynamic obstacles; B0 and P share the setup so comparison stays fair |
| 2026-11-17 | Fresh, modular robot description in `ws/fyp_description` (tutorial URDF not reused) | Clean base sized for the project |
| 2026-11-27 | Working mode: student builds (first of each kind by hand), agent reviews; concepts by explain-back; reporting delegated to the agent; depth map in stack.md | The FYP's purpose is hands-on perception → motion skill (§4); agent-built work + quizzes didn't stick |
| 2026-11-27 | Layout: `chapters/` holds `notes/` (living docs, `milestones/` ex-scratch, `lessons/`), `research/`, `audits/`, `library/`, `deliverables/` (defense, thesis, meetings). One write-up per question in `chapters/research/` (question + answer criteria before the run → setup → results → verdict), with its logs and media; runnable code stays in `ws/experiments/`. `results.md` retired, measured tag is `[M:<write-up>]` | A one-line results row lost the question, setup and caveats; write-ups keep them and feed the thesis methodology. Idea borrowed from Rin, kept general |
| 2026-12-02 | Build split: agent generates configuration code (URDF, launch, bridge, worlds, harness plumbing) from the student's spec; student predicts, runs, debugs first, reviews. Depth code (critic, KF, fusion, metrics) stays hand-written. Replaces "first of each kind by hand" for configuration | The spec is where the engineering judgement is; typing xacro teaches syntax only. Debugging stays with the student because real errors expose concept gaps (step 1) |
| 2026-12-07 | Worlds are generated from knobs by one Python script (`fyp_bringup/make_world.py`); every knob is a launch argument; the step-4 map comes from the same wall rectangles. Layout: main aisle, open square junction (size = knob; = aisle width gives a blind corner), side aisle; defaults aisle 1.3, square 3.0, approach 6, exit 4 m | Aisle width and scenarios are swept in M2; world and map can't disagree (one source) [E] |
| 2026-12-10 | B0 and P use **sim odom** (DiffDrive) + a static `map → odom` = spawn pose; no AMCL, no GT odom. Replaces design.md A4 "use GT in early runs" | Like the real robot; drift ≈ 4 cm per run, small next to the 0.25 m inflation, and reset at every spawn; AMCL would add its own jumps to the comparison (M1 step 4 spec 5) |
| 2026-12-10 | B0 Nav2 = stock `navigation_launch.py` (all 10 servers, collision monitor included) + the stock params file with only the robot's own numbers changed (footprint 0.068, inflation 0.25, 0.41 m/s, 2.0 m/s²), each line tagged `# FYP spec N` [L15] | B0 = what a normal Nav2 user runs; model mismatch avoided (MPPI's limits = the plant's); every change visible in a diff. Inflation etc. are retuned in M2 (logged) |
| 2026-12-10 | The Nav2 map is generated from the same wall rectangles as the world: 0.05 m cells, walls on every touched cell, unknown outside; map_server under its own lifecycle manager | One source, so world and map can't disagree; no AMCL means `localization_launch.py` (map_server + AMCL) isn't used |
| 2026-12-07 | Person ground truth comes from the generator's `person_pose(t)` (dense waypoints, every 0.1 s), not from Gazebo | Gazebo doesn't publish scripted actors (step-3 P3); generator GT matches the lidar to about 0.1 m [M:q13_junction_visibility] |
| 2026-12-07 | Scenario A as a *prediction* test needs the robot already in open space when the person crosses; a junction approached from an aisle stays as an occlusion (limits) case | Warning at the junction is 0.17–0.50 s, about 1–3 scans [M:q13_junction_visibility] |
| 2026-12-03 | Camera height 0.50 → 0.25 m (M1 spec decision 4) | Less tipping lever, a buildable mast on the kit; costs head-in-view range 1.6 → 1.9 m, far detection unchanged [E: pinhole geometry] |
| 2026-12-03 | Depth code (critic, KF, fusion, metrics): the agent may draft it, if the student writes the spec first, predicts its behaviour, and makes at least one real change to it before it counts as done. Amends the 2026-12-02 build split | Typing it adds little; what matters is being able to change and defend it under pressure in M3–M4, which the spec + change test keeps |