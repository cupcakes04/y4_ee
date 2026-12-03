# Q3: does Gazebo Harmonic's `gpu_lidar` see actors?

*Written up 2026-11-27 from the 2026-11-19 logs. The answer criteria below were set in the experiment README before the runs.*

**Question.** Gazebo actors (animated people) have no collision geometry. Does `gpu_lidar` still return hits on them? If not, scenarios need moving collision models instead of actors, a bigger change. Side measurement for Q4: the laptop's real-time factor (RTF) with two lidars, with GUI and headless.

**What counts as an answer** (from the [experiment README](../../../ws/experiments/q3_lidar_actor/README.md#how-to-read-the-result)):

| Low lidar (0.3 m) | High lidar (1.0 m) | Control cylinder | Meaning |
|---|---|---|---|
| hits | hits | hits | **Yes**: use actors directly |
| none | hits | hits | Seen, but legs too thin at 0.3 m: raise the lidar or add a collision proxy |
| none | none | hits | **No**: need moving collision models |
| any | any | none | Test broken: fix before concluding |

**Setup** (M1 step 1, 2026-11-19; laptop, AMD Radeon 610M iGPU). Code in [`ws/experiments/q3_lidar_actor/`](../../../ws/experiments/q3_lidar_actor/); run output in [`logs/`](logs/) and [`media/`](media/) here.
- World `q3_world.sdf`: two fixed `gpu_lidar`s at 0.3 m and 1.0 m height at the origin (360 samples @ 10 Hz); an actor walking along x = 2 m, y from −3 to +3 and back; a control cylinder (r = 0.25 m) at x = −2 m.
- `bridge.yaml` bridges `/clock`, `/scan_low` and `/scan_high` to ROS. `q3_check.py` (sim time) runs 28 sim-seconds (2 walking loops) and counts the scans with any hit in the actor's lane and on the control.
- RTF: single instantaneous samples of `gz topic -e -t /stats -n 1`, not run averages.
- Runs: run 1 with GUI (the check script failed: conda's Python 3.11 shadowed ROS's 3.12; only RTF and the header were recorded), run 2 with GUI, run 3 headless (`gz sim -s -r --headless-rendering`).

## Results

| Run | Log | Scans | Actor lane hit, 0.3 m / 1.0 m | Control hit, 0.3 m / 1.0 m | Max points on actor | RTF samples |
|---|---|---|---|---|---|---|
| 1, GUI | [run1](logs/2026-11-19_run1_gui.txt) | — | — | — | — | 1.006, 0.996 |
| 2, GUI | [run2](logs/2026-11-19_run2_gui.txt) | 289 | 289/289 / 289/289 | 289/289 / 289/289 | 11 | 1.006, 0.999 |
| 3, headless | [run3](logs/2026-11-19_run3_headless.txt) | 284 | 284/284 / 284/284 | 284/284 / 284/284 | 11 | 1.001 |

`/scan_low` carried `frame_id: lidar_low` in every run. What it looked like: [Gazebo, run 1](media/2026-11-19_run1_gui_scan_low.png), [RViz, run 2](media/2026-11-19_run2_rviz_scan_low.png).

## Verdict

- *See [Update 2026-12-03](#update-2026-12-03-re-check-at-the-kits-scan-height-00853-m): re-check at the kit's scan height: **yes**, 100 % at 0.0853 m GUI and headless; the person shows up as two feet.*
- **Yes.** `gpu_lidar` hits the actor in every scan at both heights, with GUI and headless, and the control proves the sensor and bridge worked. Scenarios use Gazebo actors directly.
- **What it changes:** actors still have no collision, so the collision metric comes from ground-truth distance, not contact ([design.md](../../notes/design.md)).
- **Limits:**
  - The check counts any hit in the actor's lane, not the person's shape (leg vs torso). Enough for yes/no, not for M4's per-person clusters.
  - `q3_check.py` counts from node start, slightly before t0 (289 scans in "28 s" at 10 Hz). Harmless for yes/no.
  - No lidar noise was configured.
  - The RTF is ≈ 1.0 only for this light world: 2 lidars, 1 actor, no camera, no Nav2, single samples. It is not yet an answer to Q4.

  The shape check, the counting window and the RTF averaging are parked in [plan.md](../../notes/plan.md#parked-debt) with triggers.

## Update 2026-12-03: re-check at the kit's scan height (0.0853 m)

**Why.** M1 spec decision 3 put the lidar where the kit has it: scan plane 0.0853 m, ankle height. The answer above was measured at 0.3 m and 1.0 m. Thin, moving ankles are the hardest case, so the "yes" has to be re-checked there before the scenarios rely on it.

**Change (one number).** `lidar_low` z: 0.3 → **0.0853** in `q3_world.sdf`. Everything else as on 2026-11-19: 360 samples (1°), 10 Hz, range 0.12–12 m, no noise, same actor and walking path, same `q3_check.py`. The kit is 0.54° (667 samples), so 1° gives fewer rays per ankle: if the actor is seen at 1°, it will be seen at 0.54°. The control cylinder spans z 0–1.2 m, so it still sits in the low scan plane.

**What counts as an answer** (written before the run):

| Low lidar (0.0853 m), actor-lane hit | Control | Meaning |
|---|---|---|
| ≥ 95 % of scans | hits every scan | **Yes at ankle height**: actors usable with the kit's lidar |
| > 0 % but < 95 % | hits every scan | **Seen with gaps**: ankles drop out some scans (e.g. mid-stride). Usable, but the tracker must handle missed detections (feeds Q8) |
| 0 % (high lidar still hits) | hits every scan | **Not seen at ankle height**: actor legs too thin or not rendered low enough; collision proxy or different actor mesh |
| any | misses | **Test broken**: fix before concluding |

**Runs.** GUI then headless, as in the experiment README. Logs: `logs/2026-12-0x_recheck_<gui|headless>.txt`.

**Results.**

| Run | Log | Low (0.0853 m) actor-lane | High (1.0 m) actor-lane | Control | RTF |
|---|---|---|---|---|---|
| GUI | [2026-12-03_recheck_gui](logs/2026-12-03_recheck_gui.txt) | 287/287 (100 %), max 11 points | 287/287 (100 %), max 11 | 287/287 | 0.999 |
| Headless | [2026-12-03_recheck_headless](logs/2026-12-03_recheck_headless.txt) | 287/287 (100 %), max 11 | 287/287 (100 %), max 11 | 287/287 | not pasted |

[Screenshot](media/2026-12-03_recheck_gui_scan_low.png): `/scan_low` rays in the Gazebo GUI, actor mid-stride, rays ending on the feet.

Noticed: "max points on actor" is **11 in every run so far**, at 0.0853, 0.3 and 1.0 m (2026-11-19 logs too). Ankles and a torso being the same width at 1° is possible but suspicious. It doesn't threaten the yes/no (the actor is the only thing in the lane), but it says the count can't describe shape: the existing *Parked debt* shape check (trigger: M4 clusters) covers it [E].

**Shape probe (same day, agent).** [`q3_shape_probe.py`](../../../ws/experiments/q3_lidar_actor/q3_shape_probe.py) kept the lane points of every scan while the actor passes closest (|y| < 0.5 m, 36 scans per lidar) [log](logs/2026-12-03_shape_probe_headless.txt):

| | Points per scan | Width along the walk (y) | Reading |
|---|---|---|---|
| Low, 0.0853 m | 4–11 (median 6), changes every scan | 0.15–0.79 m (median 0.44) | **Feet**: one foot or two feet up to 0.79 m apart through the stride; rays between the feet miss |
| High, 1.0 m | 6–11 (median 10), steady | 0.11–0.34 m (median 0.27) | **Torso**: one steady blob |

So the lidar sees the real mesh shape, and the same maximum (11) is a coincidence: at 1° and 2 m one ray ≈ 3.5 cm, so a side-on torso (≈ 0.3 m) and two feet (≈ 0.2 m each, gap between) both top out near 11 rays. The hit centre sits on the scripted path (median −0.004 m), so the timing and lane are right.

**Consequence for M4** [E]: at the kit's height a person is **1–2 small clusters up to ~0.8 m apart that change every scan**, not one blob. Clustering must merge the two feet into one person (what leg trackers do), or the tracker sees two objects flickering.

**Verdict (update).** **Yes at ankle height**: 100 % of scans, GUI and headless, control 100 %. Actors stay usable with the kit's lidar height. New limit: the person appears as feet, which M4 clustering must handle.
