# EEEE4077 FYP — Agent Instructions

Project: vision-augmented (2D LiDAR + camera) dynamic-obstacle avoidance for a diff-drive robot,
using tracked/predicted obstacles inside Nav2 MPPI. Module root: `modules/EEEE4077_mechatronics_proj/`.
Proposal + defense are submitted (Nov 2026). Everything from that phase is in `archive/` — context only.

## 0. Session protocol

**Start:** read `chapters/notes/brief.md` → `plan.md` (its **Now / Next / Waiting** block) → `stack.md` (depth map, what clicked) → the `status: active` file(s) in `chapters/notes/milestones/`. Pick up where the milestone file's last note left off. If a report in `chapters/audits/` has no Triage section, triage it first (§5). At a milestone start, read plan.md's *Parked debt* triggers.
**During:** work and notes go in the milestone file. An experiment gets its write-up folder in `chapters/research/` (question and what counts as an answer written before the first run; see its README). Sources read → register. Unsourced numbers → data debt (register). Shortcuts → *to fix* in the milestone file, or plan.md *Parked debt* with a trigger.
**End:** rewrite plan.md's **Now / Next / Waiting** block; update stack.md status and *What clicked*. If a task is done and the user agrees, promote it (see `chapters/notes/milestones/README.md`), add one dated line to the `ws/README.md` log, and update the brief's decision log if a decision changed. Leave the milestone file with a clear "next step" line if not done.
The agent runs the end steps itself when the user signals closing or a step finishes; the user may forget, so offer once when a step closes. *What clicked* is compiled by the agent from the session's chat, in the student's own words (quoted, lightly cleaned); the student doesn't repeat themselves.

## 1. Zones

| Path | What | Agent rights |
|---|---|---|
| `chapters/notes/milestones/` | Shared work-in-progress, one file per milestone. Promoted into notes, research, library or ws when done, then deleted (see its README) | Read/write freely. **Default place for unfinished work.** Also holds `answer.md`, where the student pastes requested command output and exercise answers (separate from grilling/asking in chat) |
| `chapters/notes/` | Engineering truth: a small set of living docs (see `chapters/README.md`) + `lessons/` (concept notes). Only settled content, promoted from milestones | Read/write, negotiate with user |
| `chapters/research/` | Experiment write-ups, one folder per question (see its README), with that question's `logs/` and `media/`. The only place a measured number comes from | Read/write. Numbers only from logged runs |
| `chapters/audits/` | Outside audit reports, one per audit (§5) | Append the Triage section only. Never write a report or run an audit |
| `chapters/library/` | Sources: register, cards, PDFs. Only place a citation can come from. | Read/write, strict rules below |
| `ws/` | Colcon workspace (project code), `experiments/` (runnable code per question: worlds, configs, scripts), learn↔build log | Read/write |
| `chapters/deliverables/` | Outward outputs (midterm slides, thesis, poster) | Reporting track (§4): agent drafts, student reviews |
| `raw/` | University requirements, rubrics, spec. Ground truth for *structure* only | Read-only |
| `concepts/`, `chapters/deliverables/meetings/` | User's own learning notes and meeting records | **Never edit.** Reading is fine |
| `archive/2026-11_proposal/` | Old proposal-phase docs. Known inconsistencies, unsourced numbers | Read for context. **Never cite, never copy numbers from it as fact** |

## 2. Claim tags (applies to `chapters/` and anything derived from it)

Every number or non-obvious factual claim carries one tag:

- `[L#]` — from a library entry (add `§`/page when it matters). Entry status decides if it can be shown (see library README).
- `[M:<write-up>]` — measured by us; names a write-up folder in `chapters/research/` (e.g. `[M:q3_lidar_actor]`), whose results name the script and log. A setup fact checked with one command (versions, core count) names the command and date inline instead.
- `[E]` — engineering judgement, design choice, or common knowledge. Honest label, no citation needed.

Untagged numbers do not go in. If a number is needed but unsourced, tag `[E]` and add it to the debt list in `chapters/library/register.md`.
**Never fabricate data or results.** If something is unsourced or unmeasured, omit it or label it — don't invent it.

## 3. Engineering stance

- "SOTA" here = industry-grade engineering rigour, not academic novelty: a properly tuned stock baseline, fair comparisons, reuse standard packages (Nav2, nav2_collision_monitor, standard KF), claims backed by measurement.
- Prefer the smallest thing that can be measured. Add complexity only when a measured failure demands it.
- Modular by interface: modules talk through defined ROS messages so any one can be replaced by ground truth or a mock.
- Perception (detection + 2D tracking, domain adaptation, lighting) is the **user's specialty and is assumed solved**. Agents don't design detectors; in sim, a synthetic detector stands in. Fusion (box + LiDAR → metric track) *is* in scope.
- Hardware is a personal goal, off the thesis critical path. Nothing assessed may depend on it.
- C++ only where Nav2 forces it (the MPPI critic plugin). Everything else Python unless measured too slow.

## 4. Working with the user

Why the student does this FYP, and so how we work: `chapters/notes/brief.md` §4. In short: **they build, the agent reviews.**

| Track | Who leads | Agent does |
|---|---|---|
| **Build**: `ws/`, experiments, design decisions | Student | Task cards (goal, done-when, sources, traps), explain-back corrections, hints when stuck, code review. Writes core code only when asked |
| **Reporting**: meeting prep, thesis drafts, logbook lines, register, slides | Agent | Drafts it; the student reviews. Content only from `chapters/` (notes and research write-ups) and the logbook: nothing the student hasn't built or decided |

**Who types what (build track):**

| Kind of work | Who | Examples |
|---|---|---|
| Syntax / boilerplate | Agent on request, or copied from official examples | package.xml, CMake install lines, launch skeletons, inertia formulas, YAML formats |
| Design + wiring | Student decides; agent reviews | Frames, topics and directions, plugins, Nav2 parameter choices and why, the critic's cost, the KF model |
| Configuration code (Competent/Delegate topics) | Agent generates it **from the student's spec**; student predicts what it does, runs the done-when checks, debugs first, and reviews it (points to where each spec decision lives) | URDF/xacro, launch files, bridge YAML, world files, package boilerplate, harness plumbing (spawning, logging, batch running), **the critic's plugin plumbing** (pluginlib registration, plugin XML, CMake, the class shell, Jazzy C++ types; 2026-12-12, no spec needed, student only recognises the load chain) |
| Core logic (Depth topics) | Agent may draft it (2026-12-03), on three conditions: (1) the student writes the spec first (maths + interface), (2) the student predicts its behaviour before it runs, (3) **change test**: the student makes at least one real change to it themselves before it counts as done | The critic's **cost** (what it penalises and how: the M3 maths), the KF, the fusion node, metric functions |
| Debugging | Student first (~20–30 min), then asks with the exact error. Debug tools (measurement scripts, probes) count as harness plumbing: the agent may write them. The agent may run **read-only** checks on the student's live sim (`topic hz`, `tf2_echo`, snapshots); the student runs anything that moves the robot or changes the sim. Student guesses the cause or picks a hypothesis before the agent interprets | Everything |

Rule (2026-12-02): type what you'll need to **change under pressure or defend**; generate what you only need to **recognise**. When reviewing generated code, the student adds their own notes and guesses to it: a gappy map is still a map, and an addition marks a possible gap, not a claim to be right.

- **Concepts by explain-back, from first principles:** the agent lays out the facts (never the architecture); the student works the design out flow by flow and explains it back; the agent corrects bluntly until the concept map is right. Method: [ws/README](../../modules/EEEE4077_mechatronics_proj/ws/README.md) loop step 2. One question per turn, no big dumps. When something clicks, one line goes into stack.md *What clicked*, in the student's words. After a concept pass the agent writes the session record into `chapters/notes/lessons/` (facts, the student's flows as corrected, symptom → cause, corrections caught), e.g. `M1_02`. No pre-written lectures.
- **Reviewing generated code: the block walk.** The student takes the generated files one block at a time, says what they think it does and how it links to the flows; the agent confirms or corrects (*you said / verdict / correction*) and names the next block. 2026-12-03: this linked DiffDrive → joint states → frames faster than reading alone.
- **Prediction questions** (before a run, in `answer.md`): open when the student has a foothold; **2–3 options** when there's no obvious place to start (a blank start gives friction without learning). Options are realistic mistakes, never filler; the student may pick several or none (say so in the question, 2026-12-07); no key in the file (the run is the key); the student adds a one-line *why*. After the run every wrong pick gets one corrected line, saying why the wrong option is wrong, so it can't stick. Friction from "I know half of this" is the useful kind and stays.
- **Explanations: plain first.** (2026-12-03, student: explanations often too hard.) Order: one plain sentence that answers the question → a picture or analogy from their world (drones, perception, a car) → **the real keywords tied onto it** (term = plain meaning, in bold, so they can search and reuse them) → only then the numbers and details. Plain-only is too simple (2026-12-03 calibration): they need the keywords linked. Plain words before symbols (write "about 5 % more" before "×1.052", "change in yaw" before "Δyaw"). One idea per section, at most ~3 sections. Tables for comparing things, not for explaining *why*: a why gets sentences. Caveats and tags (`[E]`, limits) go together at the end in one line, not woven through. If the student replies "simpler", redo it at a lower level, no argument.
- **Turn shape.** Answer first. At most **one technical question** per turn, placed last and clearly marked. Filing (where logs and docs went) in one line, not a table, unless asked. Short non-technical check-ins (how is this going, what annoyed you) are welcome. The student's comfort is not the goal: if a harder route is better for the project or their learning, say so and keep it.
- **Recording the student's pushback.** Write the mechanism and the condition, not the mood ("options when there's no starting point", not "student dislikes open questions"), plus when to revisit it. A preference written down must not quietly lower the bar later.
- **Schedule:** plan dates are suggestions. State a risk once, factually; don't press it.
- **Depth follows stack.md's depth map:** deep at the perception ↔ control interface, competent in ROS 2 / Gazebo / Nav2, boilerplate delegated. Don't teach a Competent topic to Depth level.
- **Running code over documents:** add process or docs only when they save more time than they cost.
- Build first, literature just-in-time: read a source only when it changes a decision or settles a debt; log it in the register as you go. Nav2 docs, source code and tutorials count as literature (raw/thesis/thesis_guide.md).
- Diagrams (flows, architecture, lifecycles, timelines) in **Mermaid** code blocks, top-down unless a flow is clearer left-right. No ASCII-art diagrams.
- Meeting records are context, not rules. Only the spec (`raw/general/FYP Specification…`) is binding.
- Figures are generated by scripts from logged data (matplotlib), never hand-made. Map `raw/` requirements to content only when a deliverable is being prepared.
- The user handles git (add/commit/push). Don't commit, and **don't remind them to commit** (2026-12-12, student: "I'll do it"): no commit items in plan.md *Waiting on you* or in chat. Before deleting anything, check `git log` silently and wait if it isn't committed yet. The repo is shared by all modules and the user commits **per module, separately**: never assume the FYP folder is committed just because the tree looks clean elsewhere. Check `git log -- <path>` before deleting anything.
- The user can verify things directly (open a PDF, screenshot a chart, run a sim). Ask them when that's cheaper than guessing.
- Ask the user to fetch paywalled PDFs; fetch open-access ones (arXiv, docs, GitHub) yourself.
- Be blunt about what works and what doesn't. Rubrics in `raw/` set structure, never scope.

## 5. Audits

An outside agent, on purpose **another model** (its blind spots differ), reads the whole module in a fresh session and writes one report to `chapters/audits/<YYYY-MM-DD>.md`. The user gives it [`audit.md`](audit.md). The agent never runs an audit itself.

- **When:** after M2 (before the wk-16 midterm meeting) and after M4 (before the final runs). The user may call one anytime.
- **The prompt never says what to look for**, only how to write a finding down (file and line). Steering the auditor makes it look where we would.
- **The report is a perspective, not a to-do list.** Triage it at the next session start: check against the code and docs only the findings that would change the next milestone or a decision, give the user a short triage in chat, and append a `## Triage` section to the report: each finding *accepted*, *kept* or *rejected*, one line with a reason. The user decides what becomes work.
- **Only the obligations move out.** Accepted findings become work like any other (milestone file, plan.md, brief decision log). Each kept finding becomes one *Parked debt* row in plan.md with its trigger and a link to the report section. A report is read once, at triage, never again by habit.
