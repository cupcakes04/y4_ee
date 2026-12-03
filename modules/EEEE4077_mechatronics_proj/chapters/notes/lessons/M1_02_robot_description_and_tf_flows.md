# M1.2 — Your robot in Gazebo: the architecture from first principles

A record of the step-2 concept pass (2026-11-29/30). It's built from the session: the physical facts first, then the architecture the student worked out from them as four separate flows, then the mistakes caught along the way. Claims about Gazebo, ROS and Nav2 behaviour are `[E]` (docs as the agent knows them) until a run on this laptop confirms them.

---

## A. Facts first

| Layer | Fact | What follows from it |
|---|---|---|
| Bodies | Chassis, 2 driven wheels, a caster, a lidar and a camera: all rigid bodies. A body on flat ground has 3 degrees of freedom (x, y, θ). A wheel has 1 (its angle, which keeps growing). Bolted-on sensors have 0 relative to the chassis | Each body is a **link**; how they attach is a **joint** (fixed or continuous). A caster gives the third contact point it needs to stand |
| Motion | Only the two wheel speeds move it. Forward speed v = r(ω_R + ω_L)/2, turn rate ω = r(ω_R − ω_L)/b (r = wheel radius, b = distance between the wheels). It can't move sideways | Two inputs give a two-number command (v, ω): `/cmd_vel`, `geometry_msgs/Twist` (`linear.x`, `angular.z`). Sent as **one** message, because v and ω make one command |
| Self-sensing | Encoders measure wheel angles. Integrating them gives x, y, θ, with errors that grow without limit | **Odometry**, the `odom` frame. It drifts |
| World sensing | Lidar: (r, θ) for each ray in its own frame. Camera: a pixel array in its optical frame, plus intrinsics (`CameraInfo`). **A pixel is a ray, not a point**: the camera gives no range | Every measurement = values + frame + time. Fusing the two (M4) needs the lidar to give the camera's bearing a distance |
| Geometry + time | Sensor in the world = (robot in the world at time t) ∘ (sensor on the robot, never changes) | TF: a tree of transforms with a time history. Static edges are valid at every time; dynamic edges have to be looked up at the data's timestamp |
| Two programs | Gazebo = physics, sensors and clock (gz-transport). ROS = software (DDS). Gazebo merges links on fixed joints into a single rigid body | A bridge between the two; one clock everyone uses; `gz_frame_id` (see Flow 4) |

## B. The four flows

One chain at a time: who produces it → what → who consumes it.

**Flow 1: description.** The URDF is written once and read by two programs.

```mermaid
flowchart TD
  X[xacro] -->|URDF text| RSP[robot_state_publisher]
  RSP -->|/robot_description| SP[ros_gz_sim create]
  SP -->|inserts model| GZ[Gazebo]
  RSP -->|"/tf_static: every fixed joint"| RV[RViz2]
  GZ -->|"/clock via bridge ["| ROS["every ROS node (use_sim_time: true)"]
```

**Flow 2: command → motion → odometry.** DiffDrive is the **mixer**, like a drone's control allocation: (v, ω) → wheel speeds. Odometry comes from what the wheels **actually did**, not from the command.

```mermaid
flowchart TD
  T[teleop_twist_keyboard] -->|"/cmd_vel (Twist: v, ω)"| B1["bridge ]"]
  B1 --> DD["DiffDrive system (in Gazebo)<br/>(v, ω) → wheel speeds"]
  DD --> PH["physics moves the robot"]
  PH --> DD2["DiffDrive reads actual wheel motion<br/>→ integrates → odometry"]
  DD2 --> B2["bridge ["]
  B2 -->|"/odom (pose + velocity)"| NAV["Nav2 (step 4), RViz"]
  B2 -->|"/tf: odom → base"| RV[RViz2]
```

**Flow 3: wheels in TF.** The wheels are links too. Their angle changes every instant, so the URDF can't hold it; the physics supplies it. The JointStatePublisher system is the sim's encoder. In tutorial 07, `joint_state_publisher_gui` faked these angles with sliders; on hardware the encoders will provide them.

```mermaid
flowchart TD
  PH["Gazebo physics: actual wheel angles"] --> JSP["JointStatePublisher system (in Gazebo)"]
  JSP --> B["bridge ["]
  B -->|"/joint_states (sensor_msgs/JointState)"| RSP[robot_state_publisher]
  URDF["URDF: joint axis + position on base"] --> RSP
  RSP -->|"/tf: base → left_wheel, base → right_wheel"| RV[RViz2]
```

Gazebo has two separate readers of wheel motion: DiffDrive (→ odom) and JointStatePublisher (→ `/joint_states`, which only feeds the view and makes the tree complete). On hardware, one driver node does both jobs from the encoders.

**Flow 4: sensors.** Gazebo produces the data, so everything here goes `[` (gz → ROS).

| ROS topic | ROS type | Gazebo type |
|---|---|---|
| `/scan` | `sensor_msgs/msg/LaserScan` | `gz.msgs.LaserScan` |
| `/camera/image` | `sensor_msgs/msg/Image` | `gz.msgs.Image` |
| `/camera/camera_info` | `sensor_msgs/msg/CameraInfo` | `gz.msgs.CameraInfo` |

`gz_frame_id`: Gazebo merges `lidar_link` into `base_link`, so by default it stamps the scan with its own internal name. That name isn't in TF, so RViz reports "frame does not exist". `<gz_frame_id>lidar_link</gz_frame_id>` in the sensor tag makes Gazebo use **the URDF name**. For the camera, set it to the **optical** frame. (Already done in step 1: [q3_world.sdf:50](../../../ws/experiments/q3_lidar_actor/q3_world.sdf#L50).)

## C. Merged: the step-2 spec base

```mermaid
flowchart TD
  subgraph ROS["ROS 2 (DDS)"]
    X[xacro] -->|URDF| RSP[robot_state_publisher]
    RSP -->|/robot_description| SP[ros_gz_sim create]
    T[teleop_twist_keyboard]
    RV[RViz2]
  end
  BR["parameter_bridge"]
  subgraph GZ["Gazebo (gz-transport)"]
    W["world: physics, clock, Sensors system"]
    DD[DiffDrive]
    JSP[JointStatePublisher]
    L[gpu_lidar]
    C[camera]
  end
  SP -->|spawn model| W
  T -->|"/cmd_vel  ]"| BR --> DD
  DD -->|"/odom, /tf: odom→base  ["| BR
  JSP -->|"/joint_states  ["| BR
  L -->|"/scan  ["| BR
  C -->|"/camera/image, /camera/camera_info  ["| BR
  W -->|"/clock  ["| BR
  BR -->|/joint_states| RSP
  RSP -->|"/tf_static (fixed parts), /tf (wheels)"| RV
  BR -->|"/tf, /scan, /camera/*, /odom"| RV
```

```mermaid
flowchart TD
  M[map] -.->|"static identity, launch file (step 4)"| O[odom]
  O -->|"dynamic · DiffDrive via bridge"| B[base_link]
  B -->|"dynamic · RSP from /joint_states"| LW[left_wheel]
  B -->|"dynamic · RSP from /joint_states"| RW[right_wheel]
  B -->|"static · RSP"| CA[caster]
  B -->|"static · RSP"| LI[lidar_link]
  B -->|"static · RSP"| CL[camera_link]
  CL -->|"static · RSP"| CO[camera_optical]
```

`/clock` goes to every node; it's left off the first graph to keep it readable. One publisher per edge, and one parent per frame.

## D. TF, RViz, Nav2: the ideas the flows rely on

- **Naming:** a transform named A → B (parent → child) is *where B is, measured in A*. Applying it takes coordinates written in B and gives them in A. Example [E]: robot at x = 2 m in `odom`, facing +x; a wall point 1 m ahead is (1, 0) in `base`, which is (3, 0) in `odom`.
- **Data never moves.** A scan stays in `lidar_link` forever. Each consumer transforms it when it uses it, at the scan's own timestamp, into whatever frame it needs.
- **Buffer:** tf2 keeps a short time history for each edge and **interpolates** between stamps. It **never extrapolates**: it raises an error instead. The fix is to wait, with a timeout, or drop the message (RViz/Nav2 message filters; Nav2's `transform_tolerance`).
- **`map` vs `odom`:** a single chain, `map → odom → base`. `odom` is smooth but drifts, so the controller and local costmap use it. `map` is correct but jumps when localization corrects, so goals and the global planner use it. In M1 there's no AMCL: `map → odom` is a fixed identity in the launch file.
- **RViz** draws only what other nodes publish. For each message it looks up `frame_id` → fixed frame at the message's stamp, then draws; with no transform there's nothing on screen. The robot model is drawn link by link from the URDF, using TF.
- **Nav2** replaces teleop: given a goal, it publishes `/cmd_vel`. It needs TF (where am I), `/odom` (how fast am I going: MPPI's rollouts must start from the current speed) and `/scan` (feeding the costmaps). Covered properly in step 4.

## E. Breaks because… (symptom → cause)

| Symptom | Cause |
|---|---|
| Robot never moves | `/cmd_vel` not bridged `]`, or no DiffDrive system on the model |
| Wheels show "No transform" while the rest looks fine | No JointStatePublisher system, or `/joint_states` not bridged |
| Robot jitters between two poses | Two publishers on one edge (e.g. DiffDrive *and* an EKF both publishing `odom → base`), or `joint_state_publisher_gui` running alongside the sim |
| A node started late never sees the sensor frames | `/tf_static` needs transient-local QoS; robot_state_publisher sets it, but a hand-written static publisher with default QoS doesn't |
| TF "extrapolation" errors that never stop | One node on wall time, the others on sim time (`use_sim_time` must be on **every** node) |
| Time stuck at 0 | `use_sim_time: true` but `/clock` not bridged |
| Robot falls through the floor or explodes | A link with no mass, inertia or collision |
| Scan or image "frame does not exist" | No `gz_frame_id` (the merged-links name) |
| Sensors publish nothing | The world has no Sensors system |
| Wrong durations in the harness (M2) | Python's `time.time()` is always wall time; use `node.get_clock().now()` |

## F. Corrections caught in the session

- Teleop doesn't send a pose; odom isn't computed from the command; Gazebo is never sent a pose. The data runs Gazebo → ROS.
- `odom` comes only from the wheels. Scan matching produces `map → odom`, a separate frame.
- There is no "lidar-cam frame". TF holds robot frames only. Obstacles are messages with a `frame_id` and a stamp.
- Hand-typed `static_transform_publisher` = debug only. A fixed transform that isn't part of the robot goes in the launch file.
- `gz_frame_id` makes Gazebo use the URDF name, not the reverse.
- Merging fixed links keeps the mass and shape; only the link *name* is lost.
- (2026-12-03) `/joint_states` carries joint angles/velocities per named joint (here the two wheels), not body velocities (u v w, p q r: aerial notation).
- (2026-12-03) RViz doesn't ask RSP for TF; RSP publishes `/tf` + `/tf_static`, RViz just subscribes.
- (2026-12-03) Fixed links are lumped all the way up into the **root** (`base_footprint`), not into `base_link` (the agent had said `base_link`).
- (2026-12-03) The optical joint's `rpy(−π/2, 0, −π/2)` is a fixed relabelling of axes (z forward, x right, y down), not a movable camera: every joint in the camera chain is fixed.
- (2026-12-03) Odom vs truth: compare *changes* with the robot stopped; absolute values read while moving made a fake second bug.
- The parent → child direction got flipped twice. Agreed it's a notation slip, not a gap in understanding; the rule in §D settles it.

## G. Still open (step-2 spec)

Root frame (`base_footprint` + `base_link`, or `base_link` only); sizes (the corridor is 2.4 m wide); lidar height (0.3 m hits actors [M:q3_lidar_actor]); camera height, pitch, resolution, FoV and rate (iGPU, Q11); lidar noise, with a value from the datasheet of the lidar you'd buy for the hardware build; **link needs**: what each link carries (visual for RViz, collision + inertial for Gazebo, footprint for Nav2).
