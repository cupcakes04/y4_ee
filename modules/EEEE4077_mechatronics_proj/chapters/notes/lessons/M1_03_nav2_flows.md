# M1.3 — Nav2 from first principles: map, goal → wheels, start-up

Record of the step-4 concept pass (2026-12-08 to 2026-12-10). The student had read no Nav2 before, so the facts came in chat **one flow at a time, in plain words** (the all-at-once facts table stayed as reference). Nav2 behaviour is `[E]` (docs as the agent knows them) unless a stock file on this laptop is named (Jazzy 1.3.14, `/opt/ros/jazzy/share/nav2_bringup/`).

---

## A. Facts first

| Layer | Fact | What follows from it |
|---|---|---|
| The job | Driving A → B needs: where the robot is, where the obstacles are, a route, a command at every instant | **localisation**, **maps**, **planning**, **control** |
| Two time scales | The route changes rarely and needs a frame that is right everywhere; steering reacts ~20 times a second and needs a smooth frame | **Planner** (global, `map`) vs **controller** (local, `odom`). Satnav vs the driver at the windscreen |
| Map = picture | **Occupancy grid**: a picture of the floor (black occupied, white free, grey unknown), each pixel a cell of **resolution** metres; a yaml gives the resolution and the **origin** (world position of the bottom-left pixel). `/map`, sent once, **transient local** (pinned) | The generator can draw it from the world's wall rectangles |
| Costmap | Grid of cost 0 (free) … 254 (**lethal**), stacked from **layers**: static (from `/map`), obstacle (marks `/scan` hits, clears along rays), inflation (fading margin round every obstacle). **Global** (whole map, `map`, inside planner_server, 1 Hz stock) and **local** (3 × 3 m **rolling window**, `odom`, inside controller_server, 5 Hz stock) | A person is just occupied cells, with no speed: the gap this FYP fills |
| Programs | map_server, planner_server (NavFn), controller_server (MPPI), bt_navigator (behaviour tree), behavior_server (recoveries), velocity_smoother, collision_monitor; plus smoother, waypoint follower, docking, route servers (unused) | Each server is swappable |
| Ways of talking | Topic = stream; service = quick question → answer; **action** = long job with feedback, result, cancel | "Go there" is an action (`NavigateToPose`) |
| Start-up | **Lifecycle nodes**: unconfigured → configure → activate. A **lifecycle manager** takes a list through it in order and stops at the first failure. `navigation_launch.py`: 10 servers, no map_server. `localization_launch.py`: map_server + AMCL, second manager. AMCL publishes `map → odom` | Without AMCL, the map server needs its own start |

## B. The three flows (as corrected)

**Flow 1: the map.** The map reaches the global costmap only (stock: global = static + obstacle + inflation, line 240; local = voxel + inflation, line 200). The local costmap needs no static layer: the lidar sees nearby walls every scan.

```mermaid
flowchart TD
  G["generator (same wall rectangles as the world)"] -->|"picture + yaml"| MS[map_server]
  MS -->|"/map (map frame, transient local)"| GC["global costmap: static + obstacle + inflation"]
  SC["/scan"] --> GC
  SC --> LC["local costmap (odom, rolling 3 x 3 m): obstacle + inflation"]
  SC --> CM[collision_monitor]
```

**Flow 2: goal → wheels.** The manager calls the planner and the controller through actions; the velocity passes two filters in series.

```mermaid
flowchart TD
  RV["RViz Nav2 Goal"] -->|"NavigateToPose (action)"| BT["bt_navigator"]
  BT -->|"ComputePathToPose, 1 Hz"| PL["planner_server (NavFn)"]
  PL -->|"path in map"| BT
  BT -->|"FollowPath"| CS["controller_server (MPPI), 20 Hz"]
  TF["TF map → odom"] -.->|"path into odom"| CS
  CS -->|cmd_vel_nav| VS["velocity_smoother (rate limiter)"]
  VS -->|cmd_vel_smoothed| CM["collision_monitor (+ /scan)"]
  CM -->|"/cmd_vel"| DD["bridge → DiffDrive (plant)"]
```

**Flow 3: start-up.** Our launch starts map_server under its own small lifecycle manager (student pick (b), 2026-12-10); `navigation_launch.py`'s manager brings up the rest; a static publisher gives `map → odom` = spawn pose.

## C. Merged: the step-4 spec base

```mermaid
flowchart TD
  K["knobs (launch args)"] --> GEN["generator"]
  GEN --> W["world SDF"] --> GZ["Gazebo: DiffDrive, lidar, actor"]
  GEN --> M["map picture + yaml"] --> MS["map_server"]
  LMM["lifecycle manager (map)"] -.->|configure, activate| MS
  LMN["lifecycle manager (navigation)"] -.->|configure, activate| NAV["planner, controller, bt_navigator, behaviors, smoother, collision_monitor"]
  ST["static map → odom = spawn pose"] --> TFT["TF tree"]
  GZ -->|"/odom, odom → base_footprint, /scan, /clock (bridge)"| TFT
  MS -->|/map| NAV
  GZ -->|/scan| NAV
  TFT --> NAV
  RV["RViz Nav2 Goal"] -->|NavigateToPose| NAV
  NAV -->|"/cmd_vel"| GZ
```

TF tree: `map → odom` (static, spawn pose) `→ base_footprint` (DiffDrive) `→ base_link → lidar_link, camera…, wheels` (robot_state_publisher, step 2).

## D. Ideas the flows rely on

- **`map` is the world for the robot.** In the sim we chose Gazebo's world frame = `map`, so the generated map uses Gazebo's coordinates. Chaining transforms adds them (spawn 4 + odom 2 = 6 in `map`); with a yaw, rotate first (tf2 does it).
- **`map → odom` is the drift correction.** AMCL publishes the offset (true 10.3, odom 10 → `map → odom` = 0.3), not the robot's pose. Drone analogy: IMU dead reckoning (odom: smooth, drifts) + GPS fixes (map: correct, jumps).
- **MPPI**: samples many (v, ω) sequences (**rollouts**; stock 2000 × 56 steps × 0.05 s = 2.8 s), simulates each with the unicycle model (x' = v cos θ, y' = v sin θ, θ' = ω), scores them with **critics**, blends the good ones, sends the first command, repeats at 20 Hz (**receding horizon**, a form of **MPC**). The FYP critic is one more score, the first that knows where a person is going. Maths: M2–M3.
- **Behaviour tree** runs every tick and decides what to do next (stock tree: replan at 1 Hz, follow; on failure clear costmaps, retry; then spin 1.57 rad, wait 5 s, back up 0.30 m). It is a failsafe/mission flowchart, not an after-the-fact fault tree.

## E. Breaks because… (to watch at build time)

| Symptom | Likely cause |
|---|---|
| Map never shows in RViz | Map display set to *Volatile*; `/map` is transient local |
| Nav2 bring-up hangs or stops at one node | A lifecycle node failed to configure; the manager stops at the first failure |
| Robot pose jumps between two places | Two publishers of `map → odom` (e.g. AMCL started alongside our static one) |
| Scan sits off the map's walls by a mirror image | Map picture written top row = low y (image rows run top-down) |
| Robot never moves although a path shows | The velocity chain's topic names don't end at `/cmd_vel` (remappings), or stamped vs plain `Twist` mismatch |
| "Extrapolation into the future" | A node without `use_sim_time: true` |

## F. Corrections caught in the session

- "origin = the world": the origin is a number in the yaml (bottom-left pixel's position in `map`), not a frame.
- The obstacle layer reads the lidar only; the camera never enters the costmap in our design (fusion → tracks → critic).
- Costmap cost = how bad: free 0, lethal 254 (the student had "no-go = low score").
- Chaining `map → odom` with odom's pose **adds** (4 + 2 = 6), not 4 − 2.
- Odom is *smooth*, not *noiseless*: it carries the drift.
- MPPI doesn't design one curve like a quintic: it samples and blends. v, ω are speed and turn rate, not polar coordinates.
- The collision monitor is **in series** (every command passes it), not a side interrupt.
- The smoother is a **rate limiter** (limits acceleration) plus a velocity saturation.
- `bt_navigator` sits between RViz and the planner/controller (first skipped).
- Not wrong, worth keeping: MPPI as state-space control with odom/AMCL as the observer (student's link); DiffDrive as the plant/mixer.
- Why (a) and (c) fail for the map server: (a) a name on a manager's list doesn't start the node, so the manager waits on a node that doesn't exist, and it means editing a stock file outside the repo; (c) also starts AMCL, a second `map → odom` publisher fighting the static one.

## G. Still open (step-4 spec)

Which servers run (collision monitor in B0?); map cell size and what lies outside the corridor; footprint radius, inflation, speed and acceleration limits; sim odom or GT odom for B0 (design.md A4).
