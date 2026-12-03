#!/usr/bin/env python3
"""Odometry vs Gazebo truth, measured as CHANGES while the robot is STOPPED.

Debug job for M1 step 2 (milestone file, Build notes: odom over-counts turns).
Needs the sim running:  ros2 launch fyp_description sim.launch.py
Don't run teleop at the same time (two /cmd_vel publishers fight).

  python3 odom_check.py --snapshot                 # just read both now
  python3 odom_check.py 0,0.5,5                    # test A: turn on the spot 0.5 rad/s for 5 s
  python3 odom_check.py 0.2,0,4 0,0.5,5            # test B: drive 0.2 m/s 4 s, stop, turn
  python3 odom_check.py 0.2,0,4 0,0.5,5 --label C  # test C: same, after lowering max_accel

Each step is v,w,seconds (m/s, rad/s, s). Between steps the robot is stopped and both
poses are read, so you see which step adds the error.

Truth = `gz model -m fyp_robot -p` (world frame). Odom = /odom (odom frame).
The two frames start in different places, so only compare changes:
yaw change, and distance moved (rotation-free).
"""
import argparse
import math
import re
import subprocess
import time

import rclpy
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from rclpy.node import Node


def wrap(a):
    return math.atan2(math.sin(a), math.cos(a))


class Check(Node):
    def __init__(self):
        super().__init__('odom_check')
        self.pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.create_subscription(Odometry, '/odom', self.on_odom, 50)
        self.odom = None            # (x, y, yaw_unwrapped, v, w)
        self._last_yaw = None
        self._turns = 0.0

    def on_odom(self, m):
        q = m.pose.pose.orientation
        yaw = math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z))
        # unwrap so turns past pi still count correctly
        if self._last_yaw is not None:
            self._turns += wrap(yaw - self._last_yaw)
        else:
            self._turns = yaw
        self._last_yaw = yaw
        p = m.pose.pose.position
        self.odom = (p.x, p.y, self._turns, m.twist.twist.linear.x, m.twist.twist.angular.z)

    def spin_for(self, secs):
        end = time.time() + secs
        while time.time() < end:
            rclpy.spin_once(self, timeout_sec=0.02)

    def drive(self, v, w, secs):
        t = Twist()
        t.linear.x, t.angular.z = v, w
        end = time.time() + secs
        while time.time() < end:
            self.pub.publish(t)
            self.spin_for(0.05)
        self.pub.publish(Twist())   # explicit stop

    def wait_stopped(self, timeout=5.0):
        end = time.time() + timeout
        while time.time() < end:
            self.spin_for(0.2)
            if self.odom and abs(self.odom[3]) < 1e-3 and abs(self.odom[4]) < 1e-3:
                self.spin_for(0.3)  # settle
                return True
        return False


def gz_pose():
    out = subprocess.run(['gz', 'model', '-m', 'fyp_robot', '-p'],
                         capture_output=True, text=True, timeout=10).stdout
    rows = re.findall(r'\[([-\d.e ]+)\]', out.split('Pose')[-1])
    xyz = [float(s) for s in rows[0].split()]
    rpy = [float(s) for s in rows[1].split()]
    return xyz[0], xyz[1], rpy[2]


def read_both(node):
    node.spin_for(0.3)
    if node.odom is None:
        raise SystemExit('no /odom yet: is the sim running and bridged?')
    return node.odom[:3], gz_pose()


def show(tag, o, g):
    print(f'{tag:>10}  odom x {o[0]:+.4f} y {o[1]:+.4f} yaw {o[2]:+.4f}'
          f'   |  truth x {g[0]:+.4f} y {g[1]:+.4f} yaw {g[2]:+.4f}')


def compare(tag, o0, g0, o1, g1):
    dyo = o1[2] - o0[2]                      # odom yaw already unwrapped
    dyg = wrap(g1[2] - g0[2])
    # truth only read twice: if the odom turn is > pi, add the same whole turns to truth
    dyg += round((dyo - dyg) / (2 * math.pi)) * 2 * math.pi
    do = math.hypot(o1[0] - o0[0], o1[1] - o0[1])
    dg = math.hypot(g1[0] - g0[0], g1[1] - g0[1])
    ratio = f'{dyo / dyg:.3f}' if abs(dyg) > 1e-3 else '  -  '
    print(f'{tag:>10}  dyaw odom {dyo:+.4f} truth {dyg:+.4f} (ratio {ratio})'
          f'   |  dist odom {do:.4f} truth {dg:.4f}')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('steps', nargs='*', help='v,w,seconds  (one or more)')
    ap.add_argument('--snapshot', action='store_true', help='only read both poses now')
    ap.add_argument('--label', default='', help='name for this run, printed in the header')
    a = ap.parse_args()

    rclpy.init()
    n = Check()
    try:
        n.spin_for(1.0)
        if a.snapshot or not a.steps:
            o, g = read_both(n)
            show('now', o, g)
            return

        steps = [tuple(float(x) for x in s.split(',')) for s in a.steps]
        print(f'== run {a.label}  steps {steps}')
        n.drive(0.0, 0.0, 0.3)
        if not n.wait_stopped():
            print('warning: robot not stopped at start')
        o0, g0 = read_both(n)
        show('start', o0, g0)
        ob, gb = o0, g0
        for i, (v, w, secs) in enumerate(steps, 1):
            n.drive(v, w, secs)
            if not n.wait_stopped():
                print(f'warning: robot not stopped after step {i}')
            o, g = read_both(n)
            show(f'step {i}', o, g)
            compare(f'step {i}', ob, gb, o, g)
            ob, gb = o, g
        if len(steps) > 1:
            compare('total', o0, g0, ob, gb)
    finally:
        n.pub.publish(Twist())
        n.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
