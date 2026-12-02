# Plan

**Updated 2026-12-02 (wk 14).** Rewritten at the end of every session (AGENTS.md §0).
- **Now:** M1 step 2 spec complete (6 decisions, milestone file); `ws/src/fyp_description` generated from it under the new build split (agent generates configuration code, you predict / run / debug / review; Depth code stays yours: brief decision log 2026-12-02). Headless smoke test passes (topics, rates, frames); odom disagrees with Gazebo truth on turns, cause open.
- **Next:** you: predictions in `answer.md` → done-when checks with GUI + RViz → odom-on-turns debug → re-run the Q3 check at 0.085 m → step 3 (corridor world, aisle width as a parameter).
- **Waiting on you:** commit the FYP module edits (milestone files, `ws/src/fyp_description`, register L11–L14 + D5, glossary, brief, plan.md) and `.agents/fyp/AGENTS.md`. Optional: WSL Jazzy on the PC.

Rule: each milestone ends in something that **runs and produces a number**. Learn only what the next milestone needs (learn↔build, see [ws/README.md](../../ws/README.md)).
Order is risk-first: harness and baseline before perception; critic on ground truth before fusion; C++ early because it's the biggest skill gap.
Target dates are suggestions for pacing, not deadlines (2026-11-30). The fixed university dates are in the [module README](../../README.md).

| M | Effort [E] | Target date | Done when | Learn for it | Settles |
|---|---|---|---|---|---|
| **M1 — Sim + stock Nav2** | 12 % | Fri 4 Dec 2026 (wk 14) | Your URDF robot (diff-drive, LiDAR, camera) in Gazebo Harmonic; Nav2 + stock MPPI drives it to a goal in a corridor world; one actor walks; hello-critic plugin compiles and loads | Gazebo Harmonic + `ros_gz_bridge`, Nav2 bringup/params, pluginlib basics | Q2, Q3 |
| **M2 — Harness + B0** | 18 % | Fri 18 Dec 2026 (wk 16, **midterm meeting**) | Scenario YAML → batch of seeded headless runs → metrics CSV + plots. B0 tuned and measured on scenarios A (crossing) and B (head-on) → outside audit | rosbag/logging, Python launch from scripts, basic MPPI tuning | Q1, Q4, Q9 (first look) |
| *break + exams* | 8 % | 21 Dec – 23 Jan | **Prior-art pass** (bounded, ~1–2 days): what Nav2 users actually do for dynamic obstacles; read L3, L4, L6, L9 → fix B1 and the positioning. **Draft lit review** chapter from the register. Read MPPI critic code; C++ refresh | MPPI maths (notes/), how Nav2 MPPI critics touch the rollout tensors | debts D2, D3 |
| **M3 — Critic on GT (P-GT)** | 17 % | Fri 29 Jan 2027 | DynamicObstacleCritic v1 consuming GT tracks; P-GT vs B0 numbers on A/B | C++ critic internals, rollout tensors | Q5, Q6, Q7 |
| *draft thesis* | 5 % | **5 Feb 2027** | System + harness + B0 vs P-GT written up | — | — |
| **M4 — Fusion (P, P-cam, P-v0, sweep)** | 22 % | ~5 Mar 2027 | D-cam on rendered images + fusion + KF + scan masking; tracking accuracy measured; D-syn calibrated from it; P, P-cam, P-v0, noise/latency sweep; more scenarios (oblique, 2–4 agents) → outside audit | KF tuning, box→bearing geometry | Q7, Q8, Q9, Q11 |
| **M5 — Final runs + thesis** | 18 % | 31 Mar 2027 | Frozen code, full result set, demo videos, thesis + logbook + code submitted | — | — |
| **H — Hardware (personal)** | outside 100 % | from Feb, parallel | Same stack on real robot | Calibration, drivers | Q10 |

Effort = estimated share of total FYP time (sums to 100 %). Heaviest on M2 and M4 because the harness and the fusion/perception integration are where most debugging lives. Re-estimate after M2 from actual time spent.

If something slips: drop M4's extra scenarios first, then P-sweep breadth. Never drop B0 or P-GT — they are the spine.

Outside audit after M2 and M4: [AGENTS.md §5](../../../../.agents/fyp/AGENTS.md#5-audits).

## Parked debt

Engineering shortcuts that are fine until their trigger fires. Read at each milestone start; a fired trigger becomes work in that milestone's file. Debt the current milestone will hit anyway isn't parked: it stays in the milestone file as *to fix* and is closed before the milestone closes. Source/claim debt lives in the register's [Data debt](../library/register.md#data-debt) (D#).

| Shortcut | Trigger: do it when | Cost / how | From |
|---|---|---|---|
| `q3_check.py` counts scans from node start, slightly before `t0` (289 scans in "28 s" at 10 Hz) | The script, or its counting logic, is reused for a metric | Start the window at sim time `t0` | M1 step 1 |
| The Q3 lane check counts "any hit in the lane", not the person's shape (leg vs torso) | M4 scan masking needs per-person clusters or shape | Add a cluster/shape check on the actor's returns | M1 step 1 |
| RTF [M:q3_lidar_actor] is single instantaneous `/stats` samples, not an average | Q4 (runs per hour, M2 step 8) | Average RTF over each run, logged per run | M1 step 1 |
