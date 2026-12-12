# Stack & depth map

What each milestone uses, how deep the student goes in it, and what has clicked. Why these depths: [brief §4](brief.md).
Status: ✅ done · 🎯 next · ⬜ later. Notes: the student's own in [`concepts/`](../../concepts/ROS2_notes/notes/README.md); project concept notes in [`lessons/`](lessons/).

## 1. Depth map

**Depth**: the perception ↔ control interface and how it's judged; derive it, predict it, defend it. **Competent**: build it and debug it (symptom → cause), no more. **Delegate**: syntax and boilerplate; know what each file is for.

| Topic | For | Depth | Status | Done when you can |
|---|---|---|---|---|
| ROS 2 core: colcon, packages, topics/services/actions, params, launch | all | Competent | ✅ concepts | Concepts in ROS2_notes 01–05; code comes with M1 |
| tf2 + REP 105 frames (`map → odom → base_link → laser/camera`) | all | Competent | ✅ concepts | Tell a "which frames" failure from a "when" failure and fix both |
| URDF/xacro, robot_state_publisher, RViz2 | M1, M4 viz | Competent (xacro syntax: Delegate) | ✅ M1 step 2 | Your own robot's frame tree, built and checked in RViz |
| Gazebo Harmonic: worlds, SDF, system plugins, actors | M1 | Competent | ✅ M1 step 3 (generated world, actors) | Your robot driving in a world, sensors on ROS topics |
| `ros_gz_bridge`, `/clock`, `use_sim_time` | M1 | Competent | ✅ (2026-11-19) | Debug a missing bridge or a clock mismatch |
| Nav2 architecture: map server, planner vs controller, costmaps, BT navigator, lifecycle | M1 | Competent | ✅ M1 step 4 ([lessons/M1_03](lessons/M1_03_nav2_flows.md)) | Read a Nav2 params file and say what each block does |
| MPPI algorithm: sampling, rollouts, critics, softmax weighting, key params | M2–M3 | **Depth** | ⬜ | Predict what changing `temperature`, `batch_size`, `time_steps`, critic weights does. Old note to check: `archive/.../research/notes/4_1_*` |
| pluginlib + MPPI `CriticFunction` plumbing (C++) | M1 hello | Delegate (2026-12-12) | ✅ M1 step 5 (agent-built) | Say the load chain: `critics:` name → `mppi::critics::` prefix → registry → plugin XML → `.so` → `initialize()` |
| The critic's cost (what P penalises, from rollouts + person tracks) | M3 | **Depth** | ⬜ | Spec the cost, predict its effect, make one real change; defend it in the viva |
| Driving Nav2 from Python, headless Gazebo, batch runs | M2 | Competent | ⬜ | Harness runs unattended |
| Experiment design + stats: baselines, seeded runs, distributions, paired comparisons | M2+ | **Depth** | ⬜ | Say why N runs, what a CI says, and what makes a comparison fair |
| Camera model + box→LiDAR bearing geometry | M4 | **Depth** | ⬜ (math familiar) | Project a box to a bearing window and back |
| Linear KF (CV model), covariance growth over a horizon | M3–M4 | **Depth** | ⬜ (math familiar) | Tune Q/R from measured error. Old note: `archive/.../notes/3_4_*` |
| Detection + 2D tracking on sim images | M4 | Specialty | ✅ | — |

## 2. What clicked

One line each, in the student's words. The agent finds them by searching the session's chat (explain-backs that landed, bugs that finally made sense, "oh"/"got it" moments) and adds them at session end; the student doesn't repeat them. Newest last.

| Date | Topic | What clicked |
|---|---|---|
| 2026-11-19 | Testing a sensor | A control object (the cylinder) proves the lidar works before you trust a miss on the actor |
| 2026-11-19 | Bridge | `]` = ROS → Gazebo: the direction for actuators like `/cmd_vel` |
| 2026-11-27 | tf2 | Sensors bolted to the robot are static transforms to the base, even while the robot drives; tf2 is links like graph nodes (a tree) and it runs the maths along the chain |
| 2026-11-27 | Odometry | Odom = pose (x, y, θ) integrated from the robot's own velocity over time; knows nothing about the world, so it drifts. `odom` origin = where it started |
| 2026-11-27 | tf2 + time | The timestamp flows with the data so tf2 can look up the robot's pose at measurement time, not now; TF holds frames (robot, sensors), not detected objects |
| 2026-11-27 | map vs odom | Localization compares /scan with the known map, finds odom's error and publishes it as `map → odom`: the drift correction |
| 2026-11-30 | map vs odom (use) | Pick the frame by the property needed: odom is smooth (controller, local costmap), map is correct but jumps (goals, planner) |
| 2026-11-30 | Command vs odom | DiffDrive is the mixer, like a drone's allocation: (v, ω) → wheel speeds; physics moves it, then odom comes from what the wheels actually did |
| 2026-11-30 | Data and frames | Data stays in its sensor frame forever; any frame on the tree can be had by transforming at use time |
| 2026-11-30 | Wheels in TF | Wheels are links too; JointStatePublisher is the sim's encoder → `/joint_states` → RSP gives `base → wheel` for the view |
| 2026-12-03 | URDF → RViz | "The URDF already describes the joints and links; RViz just needs all of them in one TF tree" (+ wheels only show when `/joint_states` arrives: "oh damn I can see the wheels clearly now") |
| 2026-12-03 | RTF | "RTF is the sim-time ratio": sim time ÷ wall time, ~100 % = the sim keeps up |
| 2026-12-03 | Reading sim output | "After step 2, this time I actually understand the outputs": Q3's counts read as scans and rays, and the ankle lidar's rays go between the legs, so a person is two feet
| 2026-12-01 | Root frame | DiffDrive keeps 2D to 2D (`odom → base_footprint`, z = 0); the 3D offset up to `base_link` is a fixed edge the URDF owns |
| 2026-12-01 | Fixed joints in Gazebo | Bolted-together links become one rigid body in physics (masses and inertias lumped, like a drone airframe); only ROS/TF keeps them as separate links |
| 2026-12-07 | Parameterised world | "I design the knobs and you turn them into the engine underneath, which is clean": levels on top, the path + timing law underneath |
| 2026-12-07 | Seeing round a corner | Parked closer, "the FoV becomes larger when you go closer to the square": the aisle mouth is a keyhole, and Q13 measured it |
| 2026-12-07 | Reading generated geometry | "The square shrank but the aisles stay decoupled, so the total length has to be updated" |
| 2026-12-07 | Sim vs measurement | "I should have rerun the sim for each case": the probe's arguments only say what world to expect; the launch makes the world |
| 2026-12-07 | Actor path | "In the generator it's continuous, Gazebo uses discrete sampled points; dense waypoints keep it smooth" |
| 2026-12-09 | Costmap | "Closer to a chess board: we have where the king is, and the board has obstacles and no-go places"; the map is "a big sheet with an origin point so we know where each pixel is" |
| 2026-12-09 | Local costmap | "The local costmap is only in odom and isn't needed for localising, so it's fast and cheap": the windscreen view, not the city map |
| 2026-12-10 | map → odom | "map → odom is where we set odom in the map; base_footprint moves 8-something metres from odom, and in map it's the addition, 12, via +4"; AMCL "simply means the TF map → odom is evolving too" |
| 2026-12-10 | Velocity chain | "The smoother is like a saturation block for the motors, this one for acceleration"; MPPI as state-space control, with odom/AMCL as the observer |
| 2026-12-10 | B0 vs a person | "Nav2 simply updates the path to curve around it" (the person's inflation bubble), round where they are, not where they're going |
| 2026-12-12 | Plugin loading | "The critic gets routed through their registry key, and the key has a way to take custom plugins, which is where our XML goes" |
| 2026-12-12 | What P adds | Stock MPPI treats the person as static for all 0–2.8 s of every rollout; P makes the person's position change with each of the 56 steps. "Rebuilding the grid is computation; just design a critic that penalises as it gets closer to the person" |
| 2026-12-10 | Robot size | The small robot makes it harder, not void: "it highlights the need for a huge manoeuvre, and early" |

## 3. Tools

| Component | Choice | Note |
|---|---|---|
| OS / ROS | Ubuntu 24.04 + ROS 2 Jazzy | Laptop: Ubuntu 24.04.4, ROS 2 Jazzy in `/opt/ros`, 8 cores, 13 GB RAM (checked 2026-11-16: `lsb_release -ds; ls /opt/ros; nproc; free -g`) |
| Simulator | Gazebo Harmonic + `ros_gz` | The Gazebo release paired with Jazzy [E]. Installed: Gazebo Sim 8.15.0 (2026-11-18) |
| Navigation | Nav2 (Jazzy): MPPI, costmap_2d, collision_monitor, AMCL, slam_toolbox (once, to make a map) | [L1][L2] |
| Critic | C++ (pluginlib) | Only C++ in the project |
| Fusion, harness, analysis | Python, NumPy, Matplotlib | Spec names NumPy + Matplotlib |
| Detector (D-cam) | Student's choice (e.g. YOLO-family + ByteTrack-style tracker) | Runs on PC if laptop too slow (Q11) |
| Reproducibility | Pinned package versions + one run script; Docker only if it earns its keep | Decide at M2 |

## 4. Deliberately skip

- Learned trajectory predictors (transformers, diffusion): CV + KF until a measured failure says otherwise.
- Foundation models / VLMs in the loop.
- Fleet management (Open-RMF, VDA 5050), multi-robot.
- 3D point clouds, voxel layers, 3D LiDAR.
- Custom behaviour trees, composable nodes / intra-process comms, building ROS from source, DDS tuning — unless profiling demands it.
- CAD-quality meshes and friction/suspension tuning in sim: boxes and cylinders.
