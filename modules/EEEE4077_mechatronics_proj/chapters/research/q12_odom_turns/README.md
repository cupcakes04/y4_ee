# Q12: why does sim odometry over-count turns?

Status: **answered 2026-12-03**: wheel rim contact; fixed with sphere wheel collision. Started 2026-12-03. Code: [`ws/experiments/q12_odom_turns/`](../../../ws/experiments/q12_odom_turns/).

## Question

In the step-2 sim (`fyp_description`), DiffDrive's `/odom` disagrees with Gazebo's true pose on turns (agent smoke test 2026-12-02: turn-only yaw 2.679 vs 2.546; one drive-then-turn run 0.62 vs 1.10). Is this a real odometry error, and if so, what causes it?

Why it matters: step 4 has no AMCL (static `map → odom`), so any odom drift becomes the robot's position error in the harness (milestone file, Build notes).

## What counts as an answer

Written 2026-12-03 **after** runs A and B (they were a debug, not planned as an experiment). Everything from "Next runs" on was decided before those runs.

- **Real error vs measurement artefact:** compare *changes* (Δyaw, distance moved) read with the robot **stopped**, against `gz model -p`. A ratio odom/truth within ±1 % = no real error.
- **Geometry vs slip:** a ratio that stays the same across turn rates (0.2, 0.5, 1.0 rad/s) points to geometry (the effective track width); a ratio that changes with rate or acceleration points to slip.
- **Cause confirmed** if a change aimed at that cause alone brings the turn ratio within ±1 %. **Test broken** if the straight-line distance ratio also moves by more than 1 %.

## Setup

- `odom_check.py`: drives in steps `v,w,seconds` by publishing `/cmd_vel` at 20 Hz (wall time), waits until `/odom` twist ≈ 0, then reads `/odom` (yaw unwrapped) and `gz model -m fyp_robot -p`. Prints both poses and the deltas per step.
- Sim: `ros2 launch fyp_description sim.launch.py` (GUI), DART physics with ODE collision (Gazebo world panel). Wheel collision = cylinder, r 0.0215, width 0.0055; `wheel_base` 0.105043; `max_accel` 2.0.
- Machine: laptop (Jazzy). Student drove by teleop (turn on the spot, stop; straight then turn without stopping) **before** the runs: that is the accumulated offset in the start poses and the screenshot. During the runs the script did the driving: odom matches the commands (A: Δyaw 2.51 ≈ 0.5 × 5; B1: 0.78 m ≈ 0.2 × 4 minus the speed-up, Δyaw exactly 0).

## Results

| Run | Log | Odom | Truth | Ratio |
|---|---|---|---|---|
| A: turn 0.5 rad/s, 5 s | [2026-12-03_runs_A_B](logs/2026-12-03_runs_A_B.txt) | Δyaw 2.5100 | 2.3851 | **1.052** |
| B1: straight 0.2 m/s, 4 s | same | 0.7803 m, Δyaw 0.0000 | 0.7777 m, −0.0003 | 1.003 |
| B2: turn 0.5 rad/s, 5 s | same | Δyaw 2.4340 | 2.3130 | **1.052** |

**Sphere wheel collision** (student edit 14:13, `fyp_robot.urdf.xacro`; cylinder kept commented out):

| Run | Log | Odom Δyaw | Truth Δyaw | Ratio |
|---|---|---|---|---|
| turn 0.2 rad/s, 8 s | [2026-12-03_sweep_sphere](logs/2026-12-03_sweep_sphere.txt) | 1.5780 | 1.5780 | **1.000** |
| turn 1.0 rad/s, 2 s | same (compare line missing; from the printed poses) | 1.7330 | 1.7330 | **1.000** |
| A: turn 0.5 rad/s, 5 s | [2026-12-03_runs_A_B_sphere](logs/2026-12-03_runs_A_B_sphere.txt) | 2.4480 | 2.4481 | **1.000** |
| B2: turn 0.5 rad/s, 5 s | same | 2.4535 | 2.4534 | **1.000** |
| B1: straight 0.2 m/s, 4 s (control) | same | 0.7685 m | 0.7664 m | 1.003 (cylinder: 1.003) |

Single runs (n = 1 each). Screenshot: [RViz in `odom` after teleop](media/2026-12-03_rviz_odom_yaw_drift.png); walls drawn at an angle = accumulated odom yaw error (≈ 0.58 rad at the start of A). After the fix: [RViz in `odom` after teleop driving, sphere wheels](media/2026-12-03_rviz_after_sphere_fix.png): the scan stays one clean square on the walls (student, done-when 3).

Reading [E until the next runs]:
- The old 0.62 vs 1.10 "drive-then-turn" gap was a measurement artefact (absolute values, read while moving): with stopped-robot deltas, B's turn has the same ratio as A.
- One real error: turns over-counted by 5.2 %. DiffDrive's Δyaw = (d_R − d_L) / `wheel_base`, so the robot turns as if the track were 0.105043 × 1.052 ≈ 0.1105 m, i.e. **+5.5 mm = one `wheel_width`**.
- Candidate cause (hypothesis B in `answer.md`): the cylinder–plane contact puts contact points at the wheel rims, so the effective track is wider than the wheel centres.

## Next runs

1. ~~Rate sweep on the cylinder~~ skipped: the sphere edit came first (2026-12-03). Optional later for the write-up (revert to cylinder, run 0.2 and 1.0).
2. Fix test on the sphere, like for like: A (`0,0.5,5`) and B (`0.2,0,4 0,0.5,5`), 3× each. Confirmed if every turn ratio is 1.00 ± 0.01 **and** B1's straight distance ratio is still within 1 %.

## Verdict

**Answered (2026-12-03).** The turn error was the wheel collision shape, not slip or a parameter mistake.

- With cylinder wheels, turns read ×1.052 (n = 3 turns at 0.5 rad/s): an effective track of `wheel_base` + one `wheel_width`, consistent with contact at the wheel rims [E: the contact points themselves weren't inspected].
- With sphere wheels (one contact point under the wheel centre), turns read 1.000 ± 0.001 at 0.2, 0.5 and 1.0 rad/s (n = 4), and the straight-line control is unchanged (1.003 both). The effect (5 %) is ~50× the spread.
- The earlier "drive-then-turn" gap was a measurement artefact (absolute values read while moving).

Limits and deviations:
- **Planned 3× A and 3× B on the sphere; ran 1× each** (plus the two sweep runs). Accepted because four turn runs at three rates agree within 0.001 against a 0.052 effect; a rerun can be added as an *Update*.
- Straight-line +0.3 % remains on both shapes, cause not looked at (small; could be the speed-up phase or contact softness) [E].
- Rate sweep on the cylinder never run, so "rate-independent on the cylinder" is untested.
- This is a **sim** fix. The real kit's wheels are cylinders with tyres: its effective track must be calibrated on the floor (e.g. turn-in-place test), not taken from the CAD number.

What it changes: wheel collision = sphere (spec decision 6 note); sim odom on turns now matches truth to 0.1 % over a single turn, which weakens (but doesn't remove) the step-4 "use ground-truth odom" question.
