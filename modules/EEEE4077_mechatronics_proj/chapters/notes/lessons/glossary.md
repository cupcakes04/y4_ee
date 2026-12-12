# Glossary

Terms as this project uses them, in plain words. All [E] (common knowledge / docs as the agent knows them). Add a row when a new term shows up.

## 1. Files and standards

| Term | Plain meaning |
|---|---|
| URDF | ROS's XML description of a robot: links (bodies) joined by joints, each with visual, collision and inertial parts. Describes the robot only, never the world or `map`/`odom` |
| xacro | Macro language that generates URDF (variables, maths, includes) so you don't repeat yourself. One number (e.g. wheel radius) defined once, used everywhere |
| SDF | Gazebo's own XML format. Describes worlds and models, including sensors and plugins. Gazebo converts your URDF into SDF when it spawns the robot |
| REP 105 | ROS convention for mobile-robot frame names: `map → odom → base_link` and what each one means |
| REP 103 | ROS convention for units and axes: metres, radians, x forward, y left, z up |

## 2. Robot description

| Term | Plain meaning |
|---|---|
| Link | A rigid body, and the frame attached to it |
| Joint | How a child link attaches to its parent: `fixed`, `continuous` (spins forever, e.g. a wheel), `revolute` (limited angle). Has an origin (where the child sits on the parent) and, if it moves, an axis |
| Joint axis | The **direction** a joint turns about, a vector like `0 1 0` (the y-axis). Not a part: no bar or shaft is implied |
| Track width (`wheel_separation`) | Distance between the two wheels' contact points, b. A number, used in the URDF wheel-joint origins (y = ±b/2) and in DiffDrive's config |
| Inertial | A link's mass, centre of mass and inertia matrix. Physics needs it, RViz doesn't |
| Caster | Passive, freely swivelling wheel or ball (shopping-trolley front wheel). Not driven; gives a 2-wheel robot its third contact point so it doesn't tip |
| Centre of mass (CoM) | The point the weight acts through. For a 2-wheel + caster robot it must sit between the axle and the caster, or the robot tips |
| Footprint | The robot's outline on the floor, as Nav2 sees it (a polygon or a radius). Used for collision checking in the costmaps |
| URDF root link | The one link in the URDF with no parent. The top of the **robot's** tree, not the top of the TF tree |

## 3. Frames and TF

| Term | Plain meaning |
|---|---|
| TF / tf2 | ROS's library of frames and the transforms between them, with a short time history |
| TF tree root | The top frame of the whole TF tree: `map` (or `odom` before there's a map). The robot's tree hangs below it |
| `/tf` vs `/tf_static` | Topics for transforms that change (wheels, `odom → base`) vs ones that never change (bolted-on parts) |
| `map` | World-fixed frame; correct but jumps when localisation corrects |
| `odom` | Where the robot started; smooth but drifts. Pose in it = odometry |
| `base_link` | Frame bolted to the robot body (REP 105) |
| `base_footprint` | Convention (not in REP 105): `base_link` projected onto the floor, z = 0 |
| `child_frame_id` | In an odometry message or plugin config: the **name** of the robot frame whose pose is being reported, i.e. the child of `odom` |
| Intrinsics | A camera's own numbers: focal length and image centre in pixels (the K matrix in `CameraInfo`), plus distortion coefficients. Found by calibration with a checkerboard |
| Lens distortion | Physical bending by the lens (wide lenses curve straight lines near the edges). Undone in software after calibration (`image_proc`) |
| KF (Kalman filter) | Each step: **predict** forward with a motion model (uncertainty grows), then **update** with a measurement, weighted by the two covariances. Velocity is inferred from successive positions, not measured |
| σ (sigma) | Standard deviation: the spread of a noisy reading around its true value |
| Optical frame | Camera frame with z forward, x right, y down (image convention), vs the body convention x forward, z up |

How the robot's tree hangs off the world frames, and who publishes each edge:

```mermaid
flowchart TD
  M[map] -->|"static identity, launch file (step 4)"| O[odom]
  O -->|"DiffDrive (child_frame_id = URDF root)"| R["URDF root (robot body)"]
  R -->|RSP| W[wheels]
  R -->|RSP| S[sensors, caster]
```

## 4. Nodes and Gazebo plugins

| Term | Plain meaning |
|---|---|
| RSP (`robot_state_publisher`) | Node that reads the URDF and `/joint_states` and publishes every edge **below the URDF root** on `/tf` and `/tf_static` |
| KDL | The kinematics library RSP uses to walk the URDF tree |
| DiffDrive system | Gazebo plugin with two jobs: mixer (`/cmd_vel` (v, ω) → wheel speeds) and odometry (actual wheel motion → `odom → child_frame_id`). Reads the wheels inside Gazebo, not from `/joint_states` |
| JointStatePublisher system | Gazebo plugin: publishes joint angles (the sim's encoders) on `/joint_states`. Only RSP uses them, to draw the wheels |
| Sensors system | World plugin that renders gpu_lidar and camera data. Without it sensors publish nothing |
| `gz_frame_id` | SDF sensor tag: the frame name Gazebo stamps on the sensor data |
| Bridge `[` / `]` / `@` | `ros_gz_bridge` direction: `[` gz → ROS, `]` ROS → gz, `@` both ways |

## 5. Worlds and experiments

| Term | Plain meaning |
|---|---|
| Knob (parameter) | One number the world is built from (aisle width, square size). Change the knob, regenerate, and the walls move |
| Generator | The script that turns knobs into a world file (and at step 4 the map): one source, so world and map can't disagree |
| Path + timing law | Where a person walks, and how far along that path they are at each moment. Sampled into Gazebo waypoints |
| Ground truth (GT) | The true position, known only because we built the sim. For the judge (metrics, P-GT), never for the robot's own stack |
| Occlusion | Something hidden behind something else (a person behind a wall) until it steps into view |
| Control (test) | A check that the measurement itself works before trusting its result (Q3's cylinder; Q13's stray-hit count) |


## 6. Nav2

| Term | Plain meaning |
|---|---|
| Occupancy grid | The map as a picture: each pixel a floor cell, black occupied, white free, grey unknown |
| Resolution | Metres per map pixel (e.g. 0.05) |
| Origin (map yaml) | World position of the map picture's bottom-left pixel. A number, not a frame |
| Transient local (QoS) | "Pinned message": a subscriber that starts late still gets the last message (`/map`, `/tf_static`) |
| Costmap | Grid of how bad each cell is: 0 free … 254 lethal. Stacked from layers |
| Static / obstacle / inflation layer | Walls from `/map` / cells the lidar hits now (cleared along rays) / a fading margin round every obstacle |
| Voxel layer | A 3D version of the obstacle layer (stock local costmap) |
| Lethal | Cost 254: the robot's centre there = a collision for sure |
| Global vs local costmap | Whole map in `map`, inside planner_server, slow / 3 × 3 m rolling window in `odom`, inside controller_server, fast |
| Rolling window | A costmap that moves with the robot |
| Planner (NavFn) | Finds the cheapest route over the global costmap → a path (list of poses in `map`) |
| Controller (MPPI) | Turns the path into (v, ω) about 20 times a second, on the local costmap |
| Rollout / critic | MPPI: one sampled future (v, ω) sequence / a scoring rule applied to every rollout |
| Receding horizon, MPC | Plan a short future, apply only the first command, replan. MPC = model predictive control |
| bt_navigator, behaviour tree | The manager: runs a flowchart (XML) each tick: plan, follow, on failure clear and retry, then recoveries |
| Recovery | A fallback move when stuck: spin, wait, back up (behavior_server) |
| Action | A long ROS job: goal → feedback → result, cancellable (`NavigateToPose`) |
| Lifecycle node / manager | A node that waits until configured, then activated / the checklist that takes a list of them through it in order |
| AMCL | Localisation: compares the scan with the map and publishes `map → odom` (the drift correction) |
| velocity_smoother | Rate limiter + saturation on the outgoing velocity |
| collision_monitor | Last gate on the velocity, in series: slows/stops it if the raw scan predicts a hit |

## 7. Plugins and the critic (M1 step 5)

| Term | Plain meaning |
|---|---|
| pluginlib | ROS's way to load a C++ class by its name, written in a config file, at run time, without recompiling the program that uses it |
| Shared library (`.so`) | A compiled file of code that a running program opens and uses; your critic is built into one |
| Base class / pure virtual | The template class every critic inherits (`CriticFunction`); *pure virtual* (`= 0`) = a function the base only names and each critic must write (`initialize`, `score`) |
| Plugin XML | A small file saying "class X, of base type Y, lives in library Z"; pluginlib reads it to find the `.so` |
| Export (`<export>`, `PLUGINLIB_EXPORT_CLASS`) | The two labels that make a class findable: one in `package.xml` (points pluginlib at the XML), one macro in the `.cpp` (registers the class inside the `.so`) |
| Critic | One MPPI cost term: gets all sampled trajectories, adds a cost to each; the sum over critics decides the weighting |
| xtensor | The C++ array library Jazzy's MPPI uses (NumPy-like); `main` moved to Eigen |
