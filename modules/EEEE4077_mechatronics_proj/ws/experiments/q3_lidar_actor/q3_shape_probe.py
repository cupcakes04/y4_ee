#!/usr/bin/env python3
"""Q3 shape probe: WHAT are the actor-lane hits? (follow-up to "max points = 11 at every height")

For every scan of both lidars, keeps the hit points in the actor lane (same lane as q3_check.py)
and their extent along x and y. The actor's position along its path comes from sim time
(q3_world.sdf: x = 2, y from -3 to +3 in 6 s, turn 1 s, back in 6 s, turn 1 s; 14 s loop).

Prints, for scans where the actor is near y = 0 (closest to the lidar, where the most rays fit):
point count, y-extent (how wide the hit is along the walking direction) and x-extent (depth),
per lidar. A real body: ankle hits change through the stride (one foot, two feet apart, together);
torso hits stay roughly steady. Same numbers at both heights = the lidar is not seeing the mesh shape.

Usage (sim + bridge running): python3 q3_shape_probe.py --ros-args -p use_sim_time:=true
"""
import math
import statistics as st

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan

DURATION = 28.0


def actor_y(t):
    t = t % 14.0
    if t < 6:
        return -3 + t
    if t < 7:
        return 3.0
    if t < 13:
        return 3 - (t - 7)
    return -3.0


def lane_points(scan):
    pts = []
    for i, r in enumerate(scan.ranges):
        if not (scan.range_min < r < scan.range_max):
            continue
        a = scan.angle_min + i * scan.angle_increment
        x, y = r * math.cos(a), r * math.sin(a)
        if 1.5 < x < 2.5 and abs(y) < 3.5:
            pts.append((x, y))
    return pts


class Probe(Node):
    def __init__(self):
        super().__init__('q3_shape_probe')
        self.rows = {'/scan_low': [], '/scan_high': []}
        self.t0 = None
        for topic in self.rows:
            self.create_subscription(LaserScan, topic, lambda m, t=topic: self.on_scan(t, m), 10)
        self.create_timer(1.0, self.check_done)

    def on_scan(self, topic, msg):
        t = msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9
        p = lane_points(msg)
        if not p:
            self.rows[topic].append((t, actor_y(t), 0, 0.0, 0.0, None))
            return
        xs, ys = [q[0] for q in p], [q[1] for q in p]
        self.rows[topic].append((t, actor_y(t), len(p), max(ys) - min(ys), max(xs) - min(xs), st.mean(ys)))

    def check_done(self):
        now = self.get_clock().now().nanoseconds * 1e-9
        if now == 0.0:
            return
        if self.t0 is None:
            self.t0 = now
            self.get_logger().info(f'started at sim t = {now:.1f} s, running {DURATION:.0f} sim s')
        if now - self.t0 < DURATION:
            return
        for topic, rows in self.rows.items():
            near = [r for r in rows if abs(r[1]) < 0.5]
            n = [r[2] for r in near]
            wy = [r[3] for r in near if r[2]]
            wx = [r[4] for r in near if r[2]]
            off = [r[5] - r[1] for r in near if r[2]]
            print(f'\n{topic}: {len(rows)} scans, {len(near)} with the actor at |y| < 0.5')
            if not near:
                continue
            print(f'  points     min {min(n)}  median {st.median(n)}  max {max(n)}   distinct counts {sorted(set(n))}')
            print(f'  y-extent   min {min(wy):.3f}  median {st.median(wy):.3f}  max {max(wy):.3f} m  (along the walk)')
            print(f'  x-extent   min {min(wx):.3f}  median {st.median(wx):.3f}  max {max(wx):.3f} m  (depth)')
            print(f'  hit centre - expected actor y: median {st.median(off):+.3f} m (checks the path timing)')
            print('  first 12 near scans (t, actor_y, n, y-extent, x-extent):')
            for r in near[:12]:
                print(f'    {r[0]:8.2f} {r[1]:+6.2f} {r[2]:3d} {r[3]:6.3f} {r[4]:6.3f}')
        all_n = {k: max(r[2] for r in v) for k, v in self.rows.items() if v}
        print(f'\nmax points over the whole run: {all_n}')
        raise SystemExit


def main():
    rclpy.init()
    node = Probe()
    try:
        rclpy.spin(node)
    except SystemExit:
        pass
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
