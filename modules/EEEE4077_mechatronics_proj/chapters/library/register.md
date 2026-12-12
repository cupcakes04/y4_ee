# Library register

## Status levels

| Status | Meaning | Usable for |
|---|---|---|
| **V** | Primary source opened and the cited part read (by agent or user). Location recorded | Anything, including deliverables |
| **U** | User checked it themselves (read, screenshot, ran it) | Anything; note what was checked |
| **lead** | Known to exist, not read | Direction only. Never cite a number from it |

PDFs go in `pdfs/` as `L#_firstauthor_year.pdf`. Cards (`cards/L#_*.md`) only when a source is used for more than one claim: key claims with page numbers, nothing else.
Open-access → agent fetches. Paywalled → ask the user.

## Register

| Key | Source | Status | Used for |
|---|---|---|---|
| L1 | Nav2 `nav2_mppi_controller` README, `ros-navigation/navigation2` **main**, fetched 2026-11-16 | V (main only; Jazzy → Q2) | Critic list, defaults (batch 1000, 56 × 0.05 s), maintainers' note that MPPI handles dynamic obstacles fluidly |
| L2 | `ros-navigation/navigation2` repo package list, main, fetched 2026-11-16 | V | Existence of `nav2_collision_monitor`, `nav2_loopback_sim`, `nav2_following` |
| L3 | S. Macenski et al., "From the Desks of ROS Maintainers…", RAS 2023, arXiv:2307.15236 | lead | Claim that MPPI handles dynamic obstacles without modelling (premise risk Q1) |
| L4 | E. Trevisan et al., "Dynamic Risk-Aware MPPI…", IROS 2025, arXiv:2506.21205 | lead | Closest prior art: dynamic-obstacle MPPI in crowds |
| L5 | "Chance-Constrained Sampling-Based MPC for Collision Avoidance in Uncertain Dynamic Environments", arXiv:2501.08520 | lead | Uncertainty-aware cost for predicted obstacles |
| L6 | MPC planner for Nav2 with VAR obstacle prediction, arXiv:2504.19193 | lead | Prior Nav2-integrated predictive planner |
| L7 | G. Williams et al., "Information theoretic MPC for model-based RL", ICRA 2017 | lead | MPPI foundation (thesis background) |
| L8 | HuNavSim — ROS 2 human navigation simulator, arXiv:2305.01303 | lead | Reactive humans / social-nav metrics (later stress test) |
| L9 | `prox_mpc` / `prox_mpc_obstacle_tracker`, ROS index, release 1.0.0 (2026-07-28 per search summary) | lead | Existing LiDAR tracker + MPC in ROS 2 — possible baseline or message reuse (Q6) |
| L10 | P. Trautman, A. Krause, "Unfreezing the robot…", IROS 2010 | lead | Freezing-robot problem framing (background only) |
| L11 | Maker's Pet `makerspet/makerspet_mini` (vendor ROS 2 description of the BLD-120MM kit), `urdf/params.xacro` + `urdf/robot.urdf.xacro` @ 77d196b (2026-08-17), fetched 2026-12-01 | V | Sim robot geometry and masses (M1 step 2 spec decisions 2–3): wheel Ø 0.043, width 0.0055, track 0.105043, base Ø 0.124, floor clearance 0.0149, lidar plane offsets, caster Ø 0.017, link masses; lidar mounted flipped (`rpy 0 −π 0`) |
| L12 | `itaigro/makerspet-bld120` (third-party BLD-120MM sim on Jazzy), `bld120_sim/config/virtual_firmware.yaml` + `encoder_odometry.yaml` @ 0e1b62d (2026-10-15), fetched 2026-12-01 | V (config read; its results not checked) | Firmware v0.8.4 values: wheel Ø 0.043, track 0.105043 (agrees with L11), wheel speed capped at 180 rpm ("derated"), max accel 2.0 m/s², encoder 1035 PPR |
| L14 | LD14P reseller spec listings (no official LDROBOT datasheet found, 2026-12-01): [Make Electronics](https://make.net.za/product/0me1152/), [Bot'n Roll](https://www.botnroll.com/en/infrared/5877-ld14p-lidar-with-usb-adapter-360-8m-radius-triangulation-uart-d200-lidar-kit.html), [Waveshare LD14](https://www.waveshare.com/triangulation-lidar-ld14.htm), [openelab D200](https://openelab.io/products/ldrobot-d200-lidar-developer-kit?variant=47176594882758) | lead (search summary; listings disagree on 2300 vs 4000 Hz sampling) | LD14P: 2–8 Hz (default 6), angular resolution 0.18–0.72° (default 0.54°), accuracy ±5 mm (0.1–0.5 m), ±10 mm (0.5–1 m), ±1 % (1–6 m), ±1.5 % (6–8 m) on white targets; "accuracy" = mean of 30 readings, **not** a per-reading std dev. Spec decision 5 |
| L15 | Nav2 Jazzy 1.3.14 as installed (`ros-jazzy-navigation2`, deb 20261109): `nav2_bringup/params/nav2_params.yaml`, `nav2_bringup/launch/navigation_launch.py` + `localization_launch.py`, `nav2_bt_navigator/behavior_trees/navigate_to_pose_w_replanning_and_recovery.xml`, `nav2_collision_monitor` headers, `nav2_util/twist_subscriber.hpp`; read 2026-12-08/10 | V (the files we run) | Stock values (robot radius 0.22, inflation 0.70, MPPI 0.5 m/s, 2000 × 56 × 0.05 s, local 5 Hz / global 1 Hz, layer lists, goal tolerance 0.25); the 10-server list and `cmd_vel` remaps; BT replans at 1 Hz, recoveries; collision-monitor height filter is point-cloud only; `enable_stamped_cmd_vel` default false. Base of `fyp_bringup/config/nav2_params.yaml` |
| L16 | `ros-navigation/navigation2` sources fetched 2026-12-10: **jazzy** `nav2_mppi_controller/src/critic_manager.cpp`; **main** `include/nav2_mppi_controller/critic_data.hpp` + `critic_function.hpp` (compared with the installed Jazzy 1.3.14 headers) | V | Jazzy critic names resolve as `"mppi::critics::" + name` (loader for package `nav2_mppi_controller`, base `mppi::critics::CriticFunction`); main uses `Eigen::ArrayXf` costs and `nav2::LifecycleNode`, Jazzy `xt::xtensor<float,1>` and `rclcpp_lifecycle` (Q2) |
| L13 | Maker's Pet product/blog pages: [BLD-120MM build guide](https://makerspet.com/blog/bld-120mm-pack/), [DPRG talk](https://makerspet.com/blog/makers-pet-at-the-dallas-personal-robotics-group-a-low-cost-ros-2-robot-kit/), [2D LiDAR list](https://makerspet.com/blog/awesome-2d-lidars-list/) | lead (search summaries only) | Kit ships the LDROBOT LD14P; LD14P range/rate figures. Read the LD14P datasheet before using any of them (spec decision 5) |

Old proposal keys (L1–L17) are in `archive/` and are **not** carried over; re-add only what gets used, after reading it.

## Data debt

Claims we want to make but can't yet source. Pay before anything goes into a deliverable.

| # | Claim | Needed for | Plan |
|---|---|---|---|
| D1 | Stock costmap layers leave stale marks behind moving people | Problem statement | Measure in B0 runs (becomes `[M:<write-up>]`) instead of citing |
| D2 | L3's exact wording/section on MPPI and dynamic obstacles | Q1 framing | Agent reads arXiv PDF |
| D3 | L4 method + whether code is public | Positioning | Agent reads arXiv PDF |
| D5 | LD14P per-reading range noise (std dev), and confirmation of L14's specs | Sim lidar noise value (M1 step 2 spec decision 5); any thesis claim that the sim lidar matches the real one | Official LDROBOT manual if found; else measure on the kit (static wall, many scans, std dev per range) → `[M:<write-up>]` (hardware track) |
| D4 | Stereo depth error growth with range; 2D vs 3D LiDAR cost gap | Sensor-choice justification (design.md) | Sensor datasheets (user or agent) — only if the thesis shows a number |
