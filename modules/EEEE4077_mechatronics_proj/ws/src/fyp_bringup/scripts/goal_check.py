#!/usr/bin/env python3
"""Step 4 done-when 4: send one goal, report success, sim time taken, and the pose error.

Pose error = where Nav2 thinks the robot is (TF map -> base_footprint, i.e. spawn + sim odom)
minus where Gazebo says it is (`gz model -m fyp_robot -p`; Gazebo's world = our map frame).
Spec 5: with sim odom this should be a few cm.

Run (sim + Nav2 already up):  ros2 run fyp_bringup goal_check.py            # goal (12.5, 0)
                              ros2 run fyp_bringup goal_check.py --x 10.8 --log run1.txt
"""
import argparse
import math
import re
import subprocess
import time

import rclpy
from geometry_msgs.msg import PoseStamped
from nav_msgs.msg import Odometry
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult
from rclpy.parameter import Parameter
from tf2_ros import Buffer, TransformListener


def gz_pose():
    """Robot's true pose from Gazebo (same parser as q12 odom_check.py)."""
    out = subprocess.run(['gz', 'model', '-m', 'fyp_robot', '-p'],
                         capture_output=True, text=True, timeout=10).stdout
    rows = re.findall(r'\[([-\d.e ]+)\]', out.split('Pose')[-1])
    xyz = [float(s) for s in rows[0].split()]
    rpy = [float(s) for s in rows[1].split()]
    return xyz[0], xyz[1], rpy[2]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--x', type=float, default=12.5, help='goal x in map (default: 0.5 m before the far wall)')
    ap.add_argument('--y', type=float, default=0.0)
    ap.add_argument('--yaw', type=float, default=0.0)
    ap.add_argument('--timeout', type=float, default=120.0, help='sim seconds before cancelling')
    ap.add_argument('--log', help='also append the result lines to this file')
    a = ap.parse_args()

    rclpy.init()
    nav = BasicNavigator()
    nav.set_parameters([Parameter('use_sim_time', Parameter.Type.BOOL, True)])
    tf = Buffer()
    TransformListener(tf, nav)
    speed = {'v': None}
    nav.create_subscription(Odometry, 'odom', lambda m: speed.update(
        v=abs(m.twist.twist.linear.x) + abs(m.twist.twist.angular.z)), 10)

    # No AMCL: wait for map_server (our own manager) and bt_navigator instead.
    nav.waitUntilNav2Active(localizer='map_server')

    goal = PoseStamped()
    goal.header.frame_id = 'map'
    goal.header.stamp = nav.get_clock().now().to_msg()
    goal.pose.position.x, goal.pose.position.y = a.x, a.y
    goal.pose.orientation.z, goal.pose.orientation.w = math.sin(a.yaw / 2), math.cos(a.yaw / 2)

    t0 = nav.get_clock().now()
    wall0 = time.time()
    nav.goToPose(goal)
    while not nav.isTaskComplete():
        if (nav.get_clock().now() - t0).nanoseconds * 1e-9 > a.timeout:
            nav.cancelTask()
    dt = (nav.get_clock().now() - t0).nanoseconds * 1e-9
    result = nav.getResult()

    # Pose Nav2 believes (map -> base_footprint) vs truth. Read only once the robot has STOPPED:
    # TF and `gz model` are read ~0.3 s apart, so a moving robot fakes a pose error
    # (runs 6-7, 2026-12-10: cancelled mid-drive -> 13 cm; same trap as Q12's moving reads).
    still_since, wall_limit = None, time.time() + 10.0
    while time.time() < wall_limit:
        rclpy.spin_once(nav, timeout_sec=0.05)
        if speed['v'] is not None and speed['v'] < 0.005:
            still_since = still_since or time.time()
            if time.time() - still_since > 0.5:
                break
        else:
            still_since = None
    stopped = still_since is not None and time.time() - still_since > 0.5
    tr = tf.lookup_transform('map', 'base_footprint', rclpy.time.Time()).transform
    bx, by = tr.translation.x, tr.translation.y
    byaw = 2 * math.atan2(tr.rotation.z, tr.rotation.w)
    gx, gy, gyaw = gz_pose()
    err = math.hypot(bx - gx, by - gy)
    dyaw = math.atan2(math.sin(byaw - gyaw), math.cos(byaw - gyaw))

    status = {TaskResult.SUCCEEDED: 'SUCCEEDED', TaskResult.CANCELED: 'CANCELED (timeout)',
              TaskResult.FAILED: 'FAILED'}.get(result, str(result))
    lines = [
        f'goal ({a.x:.2f}, {a.y:.2f}, yaw {a.yaw:.2f}) -> {status}',
        f'time: {dt:.1f} s sim ({time.time() - wall0:.1f} s wall)',
        f'nav2 believes  x {bx:+.3f}  y {by:+.3f}  yaw {byaw:+.3f}',
        f'gazebo truth   x {gx:+.3f}  y {gy:+.3f}  yaw {gyaw:+.3f}',
        f'pose error     {err * 100:.1f} cm, yaw {math.degrees(dyaw):+.2f} deg'
        + ('' if stopped else '   (robot NOT stopped after 10 s: error not valid)'),
        f'distance to goal (truth) {math.hypot(gx - a.x, gy - a.y):.3f} m',
    ]
    print('\n'.join(lines))
    if a.log:
        with open(a.log, 'a') as f:
            f.write('\n'.join(lines) + '\n\n')
    nav.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
