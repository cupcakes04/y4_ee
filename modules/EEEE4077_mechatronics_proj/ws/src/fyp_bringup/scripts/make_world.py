#!/usr/bin/env python3
"""Corridor world generator (M1 step 3 spec, milestones/M1_sim_nav2.md).

Knobs (top layer) -> wall rectangles + actor waypoints (engine) -> SDF text.
Step 4 will rasterise the same rectangles into the Nav2 map, so world and map
can never disagree (one source of truth).

Frame (top view, metres): robot starts at the origin facing +x.
  x: along the main aisle (approach -> square -> exit)
  y: across it; the side aisle runs along y through the square's centre.

CLI:  ros2 run fyp_bringup make_world.py --aisle-width 1.0 -o /tmp/corridor.sdf
"""
import argparse
import math
from dataclasses import dataclass, asdict

# Walk mesh from the Q3 world: its origin is at the hip, so z = 1.0 puts the feet on the floor.
ACTOR_MESH = 'https://fuel.gazebosim.org/1.0/Mingfei/models/actor/tip/files/meshes/walk.dae'
ACTOR_Z = 1.0


@dataclass
class Knobs:
    aisle_width: float = 1.3   # both aisles, wall face to wall face
    square_side: float = 3.0   # open junction; = aisle_width gives the blind corner
    approach: float = 6.0      # robot start -> square edge
    exit: float = 4.0          # square edge -> far end wall
    side_arm: float = 4.0      # side aisle length beyond the square, each way
    wall_height: float = 2.0
    wall_thickness: float = 0.1
    back_gap: float = 0.5      # back wall this far behind the robot's start
    person_speed: float = 1.4  # m/s, crossing actor
    person_margin: float = 0.5 # actor turns this far before the side end walls
    turn_time: float = 1.0     # s spent turning on the spot at each end
    waypoint_dt: float = 0.1   # s between actor waypoints (dense: Gazebo's spline can't drift)


def walls(k: Knobs):
    """Wall rectangles (name, x_min, x_max, y_min, y_max): free space stays inside the faces."""
    if k.square_side < k.aisle_width:
        raise ValueError('square_side must be >= aisle_width')
    t, h, s = k.wall_thickness, k.aisle_width / 2, k.square_side / 2
    x_sq0, x_sq1 = k.approach, k.approach + k.square_side
    cx = k.approach + s
    x_end = x_sq1 + k.exit
    y_end = s + k.side_arm
    r = [
        # main aisle: approach, back wall, exit, far wall
        ('approach_left', -k.back_gap - t, x_sq0, h, h + t),
        ('approach_right', -k.back_gap - t, x_sq0, -h - t, -h),
        ('back', -k.back_gap - t, -k.back_gap, -h - t, h + t),
        ('exit_left', x_sq1, x_end + t, h, h + t),
        ('exit_right', x_sq1, x_end + t, -h - t, -h),
        ('far', x_end, x_end + t, -h - t, h + t),
        # side aisle: two arms, each with two walls and an end wall
        ('arm_left_w', cx - h - t, cx - h, s, y_end + t),
        ('arm_left_e', cx + h, cx + h + t, s, y_end + t),
        ('arm_left_end', cx - h - t, cx + h + t, y_end, y_end + t),
        ('arm_right_w', cx - h - t, cx - h, -y_end - t, -s),
        ('arm_right_e', cx + h, cx + h + t, -y_end - t, -s),
        ('arm_right_end', cx - h - t, cx + h + t, -y_end - t, -y_end),
    ]
    if s > h:  # square bigger than the aisles: close its four corners
        r += [
            ('sq_w_left', x_sq0 - t, x_sq0, h, s + t),
            ('sq_w_right', x_sq0 - t, x_sq0, -s - t, -h),
            ('sq_e_left', x_sq1, x_sq1 + t, h, s + t),
            ('sq_e_right', x_sq1, x_sq1 + t, -s - t, -h),
            ('sq_n_west', x_sq0 - t, cx - h, s, s + t),
            ('sq_n_east', cx + h, x_sq1 + t, s, s + t),
            ('sq_s_west', x_sq0 - t, cx - h, -s - t, -s),
            ('sq_s_east', cx + h, x_sq1 + t, -s - t, -s),
        ]
    return r


def crossing_keyframes(k: Knobs):
    """Timing law (scenario A): keyframes (time, x, y, yaw), constant speed between them.

    Back and forth along the side aisle's centre line, turning on the spot at each end.
    The last keyframe equals the first pose, so the loop doesn't jump.
    """
    cx = k.approach + k.square_side / 2
    y = k.square_side / 2 + k.side_arm - k.person_margin
    walk = 2 * y / k.person_speed
    up, down = math.pi / 2, -math.pi / 2
    t1 = walk
    t2 = t1 + k.turn_time
    t3 = t2 + walk
    t4 = t3 + k.turn_time
    return [(0.0, cx, -y, up), (t1, cx, y, up), (t2, cx, y, down),
            (t3, cx, -y, down), (t4, cx, -y, up - 2 * math.pi)]  # keep turning the same way


def person_pose(k: Knobs, t: float):
    """Ground truth: where the person is at sim time t (s since the world started).

    The harness calls this; the world file is sampled from the same function,
    so Gazebo's actor and the ground truth come from one source.
    """
    kf = crossing_keyframes(k)
    t = t % kf[-1][0]
    for (t0, x0, y0, a0), (t1, x1, y1, a1) in zip(kf, kf[1:]):
        if t <= t1:
            f = (t - t0) / (t1 - t0)
            return x0 + f * (x1 - x0), y0 + f * (y1 - y0), a0 + f * (a1 - a0)
    return kf[-1][1:]


def crossing_waypoints(k: Knobs):
    """Dense waypoints sampled from person_pose every waypoint_dt seconds.

    Dense so that Gazebo's spline between waypoints can't bend the path away from
    person_pose (the ground truth).
    """
    period = crossing_keyframes(k)[-1][0]
    n = math.ceil(period / k.waypoint_dt)
    return [(i * period / n, *person_pose(k, i * period / n)) for i in range(n)] + \
           [(period, *person_pose(k, 0.0))]


def _box(name, x0, x1, y0, y1, height):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    size = f'{x1 - x0:.4f} {y1 - y0:.4f} {height:.4f}'
    pose = f'{cx:.4f} {cy:.4f} {height / 2:.4f} 0 0 0'
    geom = f'<geometry><box><size>{size}</size></box></geometry>'
    return (f'        <collision name="{name}_c"><pose>{pose}</pose>{geom}</collision>\n'
            f'        <visual name="{name}_v"><pose>{pose}</pose>{geom}'
            f'<material><diffuse>0.75 0.7 0.6 1</diffuse></material></visual>\n')


def world_sdf(k: Knobs) -> str:
    knob_text = ' '.join(f'{n}={v}' for n, v in asdict(k).items())
    wall_xml = ''.join(_box(n, x0, x1, y0, y1, k.wall_height) for n, x0, x1, y0, y1 in walls(k))
    wp_xml = ''.join(
        f'          <waypoint><time>{t:.3f}</time><pose>{x:.3f} {y:.3f} {ACTOR_Z} 0 0 {yaw:.4f}</pose></waypoint>\n'
        for t, x, y, yaw in crossing_waypoints(k))
    return f'''<?xml version="1.0" ?>
<!-- GENERATED by fyp_bringup/scripts/make_world.py: do not edit, change the knobs instead.
     Knobs: {knob_text} -->
<sdf version="1.10">
  <world name="corridor">

    <!-- Systems (from test_room.sdf): no Sensors system = no /scan, no image -->
    <plugin filename="gz-sim-physics-system" name="gz::sim::systems::Physics"/>
    <plugin filename="gz-sim-user-commands-system" name="gz::sim::systems::UserCommands"/>
    <plugin filename="gz-sim-scene-broadcaster-system" name="gz::sim::systems::SceneBroadcaster"/>
    <plugin filename="gz-sim-sensors-system" name="gz::sim::systems::Sensors">
      <render_engine>ogre2</render_engine>
    </plugin>

    <light type="directional" name="sun">
      <cast_shadows>true</cast_shadows>
      <pose>0 0 10 0 0 0</pose>
      <diffuse>0.8 0.8 0.8 1</diffuse>
      <direction>-0.5 0.1 -0.9</direction>
    </light>

    <model name="ground_plane">
      <static>true</static>
      <link name="link">
        <collision name="collision">
          <geometry><plane><normal>0 0 1</normal><size>40 40</size></plane></geometry>
        </collision>
        <visual name="visual">
          <geometry><plane><normal>0 0 1</normal><size>40 40</size></plane></geometry>
          <material><diffuse>0.7 0.7 0.7 1</diffuse></material>
        </visual>
      </link>
    </model>

    <model name="walls">
      <static>true</static>
      <link name="link">
{wall_xml}      </link>
    </model>

    <!-- Scenario A for step 3: one person crossing the junction, looping. No collision (Q3). -->
    <actor name="person_0">
      <skin><filename>{ACTOR_MESH}</filename><scale>1.0</scale></skin>
      <animation name="walk">
        <filename>{ACTOR_MESH}</filename>
        <interpolate_x>true</interpolate_x>
      </animation>
      <script>
        <loop>true</loop>
        <delay_start>0.0</delay_start>
        <auto_start>true</auto_start>
        <trajectory id="0" type="walk" tension="0.6">
{wp_xml}        </trajectory>
      </script>
    </actor>

  </world>
</sdf>
'''


def knobs_from_dict(d: dict) -> Knobs:
    """Build Knobs from strings/numbers (launch arguments); unknown keys are an error."""
    return Knobs(**{key: float(v) for key, v in d.items()})


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for name, default in asdict(Knobs()).items():
        ap.add_argument('--' + name.replace('_', '-'), type=float, default=default)
    ap.add_argument('-o', '--out', default='-', help='output file (default: stdout)')
    a = vars(ap.parse_args())
    out = a.pop('out')
    text = world_sdf(Knobs(**a))
    if out == '-':
        print(text)
    else:
        with open(out, 'w') as f:
            f.write(text)


if __name__ == '__main__':
    main()
