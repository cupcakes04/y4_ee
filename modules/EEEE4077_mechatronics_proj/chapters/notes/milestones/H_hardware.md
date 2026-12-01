status: planned (personal track, from Feb 2027; off the thesis critical path)

# H — hardware (personal, self-funded)

**Done when:** the same stack runs on a real Pi-class robot with a 2D LiDAR and a USB camera (plan.md row H). Budget reference: ~RM 700, the usual project hardware cap mentioned at meeting 1 (brief §4 notes). Not a kit price.

## Shortlist: the two options the student picked (2026-12-01)

From a chat answer the student pasted in. **Option A is preferred (2026-12-01)** and the sim robot now uses its geometry: checked against the vendor's xacro [L11] and firmware config [L12] (track 0.105043 confirmed; the pasted numbers were right). Its lidar plane is at 0.0853 m. Option B and the prices are still unchecked.

| | Option A: "Arduino/ROS2 Self-Driving Robot 120mm Build Pack" (Maker's Pet) | Option B: Yahboom MicroROS Robot Car Kit (ESP32 version) |
|---|---|---|
| Drive | 2 wheels + caster (same kinematics as the sim robot) | 4WD skid-steer |
| Lidar | LDROBOT LD14P (2D) | 360° ToF lidar (model not given) |
| Controller | ESP32, N20 encoder motors | ESP32, 4 encoder motors |
| Price claimed | under RM 400 | about RM 888, ships to Malaysia |
| Geometry claimed | round base 120 mm diameter, about 86 mm floor to lidar top; wheel r 0.0215 m, width about 5 mm; track width about 0.105 m **inferred, not in the datasheet**; caster at the back | — |

Alternative claimed: Slamtec RPLIDAR A1/C1 on Shopee/Lazada at about RM 305–502, paired with a local 2WD chassis.

**Mismatches with the sim robot (M1 step 2 spec) to settle at H start [E]:**
- Option A's scan plane sits at about 0.09 m (ankle height); the sim's is 0.30 m [M:q3_lidar_actor]. Ankle height hasn't been tested against actors. Raise the lidar on a mast, or re-run the Q3 check at 0.09 m.
- A 120 mm base has nowhere to put the camera; it needs a mast (decision 4 in M1).
- Option B is skid-steer: see the trade-off below.

The sim robot keeps its own round-number sizes; the methodology doesn't depend on the exact geometry (student, 2026-12-01).

## Other listings found by the agent (2026-12-01)

The sim robot was sized with round numbers (M1 step 2, spec decision 2) so this choice doesn't block M1. Whichever option wins, put its datasheet numbers (r, b, sizes, lidar specs) into the xacro properties.

**Option 1 — build a 2-wheel + caster robot** (matches the sim model: same kinematics, clean odometry). Reference build: [lidarbot](https://github.com/TheNoobInventor/lidarbot) (ROS 2 Humble, Pi 4, Waveshare motor HAT, 2 wheels + caster, lidar). Parts list, not a kit; you pick the lidar and camera.

**Option 2 — buy a ready ROS 2 kit with lidar.** Listings found 2026-12-01, prices as listed in USD, not checked, no wheel radius or track width given:

| Kit | Drive | Lidar | Listed |
|---|---|---|---|
| [Yahboom MicroROS-Pi5](https://www.yahboom.store/products/microros-pi5) | 4WD skid-steer | MS200 (unclear if in base price) | from USD 299 without a Pi |
| [Yahboom Pi5 AI Visual ROS2 car](https://www.robotshop.com/products/yahboom-yahboom-raspberry-pi-5-ai-visual-ros2-robot-car-kit-2dof-lidar-stem-education-project-teen-engineers-students-with-raspberry-pi5-4gb) | 4WD skid-steer | yes, + 2-axis camera mount | USD 578 with Pi 5 |
| [Hiwonder ROSOrin](https://www.hiwonder.com/products/rosorin) | 4-wheel differential or mecanum | STL-19P D500 | diff version 277 × 204 × 166 mm, 2.26 kg |
| [XiaoR GEEK tank](https://www.robotshop.com/products/xiaor-geek-smart-tank-robot-car-ros-slam-with-lidar-aluminum-alloy-chassis-display-support-slam-mapping-navigation-and-autonomous-driving-with-raspberry-pi-4b-4gb) | tracks | XR-Lidar S1 | USD 699 with Pi 4B |
| [Hiwonder MentorPi A1](https://www.hiwonder.com/collections/raspberry-pi-robot) | Ackermann | yes | USD 429.99 |

**Trade-off [E]:** kits are faster to get running, but most are 4WD skid-steer, which slips sideways on every turn: worse odometry than 2-wheel + caster, and Gazebo models skidding poorly. If a 4WD kit is bought, the **sim robot stays 2-wheel** (the thesis robot isn't changed for the hardware). Ackermann (car steering) can't turn in place, and the project and its sim robot are diff-drive (MPPI does have an Ackermann motion model, but then hardware and sim no longer match): avoid.

**Open:** check Malaysian prices (Shopee/Lazada, local resellers) and what each kit actually includes (lidar, camera, Pi) before buying.
