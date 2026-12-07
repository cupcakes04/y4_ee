#!/usr/bin/env python3
"""Q13 probe: ground-truth check + warning time at the junction (robot parked).

Write-up: chapters/research/q13_junction_visibility/README.md

Per scan:
  1. scan points -> world frame: TF odom <- lidar at the scan's stamp, then the spawn pose
     (odom starts where the robot spawned: P2). Robot parked, so no drift enters.
  2. person hits = points more than --clearance from every wall rectangle (the generator's geometry).
  3. ground truth g = make_world.person_pose(t) at the scan's sim time.
  -> GT check: centroid of the person hits vs g (along / across the walking direction).
  -> warning: t(g enters the lane) - t(first scan that saw the person this time).

Run (sim already up with the SAME knobs and spawn pose):
  ros2 launch fyp_bringup corridor.launch.py x:=4.0 square_side:=3.0
  python3 q13_probe.py --x 4.0 --square-side 3.0 --crossings 6
"""
import argparse
import importlib.util
import math
import os
import statistics as st
import sys
from dataclasses import asdict

import numpy as np
import rclpy
from rclpy.node import Node
from rclpy.parameter import Parameter
from rclpy.time import Time
from sensor_msgs.msg import LaserScan
import tf2_ros

HERE = os.path.dirname(os.path.abspath(__file__))
GEN_PATH = os.path.join(HERE, '..', '..', 'src', 'fyp_bringup', 'scripts', 'make_world.py')
_spec = importlib.util.spec_from_file_location('make_world', GEN_PATH)
GEN = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(GEN)

SEEN_MATCH = 1.0   # m: hits whose centroid is this close to GT count as "the person"
RESET_GAP = 0.5    # s without seeing the person = "out of sight" again
FIT_SCANS = 5      # first scans used for the world-match check
FIT_MIN = 0.90     # share of scan points that must lie on the expected walls
FIT_MAX_STRAY = 5  # off-wall points far from the person allowed in those scans (normal: 0)


def yaw_of(q):
    return math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z))


class Probe(Node):
    def __init__(self, a, knobs):
        super().__init__('q13_probe', parameter_overrides=[Parameter('use_sim_time', value=True)])
        self.a, self.k = a, knobs
        self.rects = [r[1:] for r in GEN.walls(knobs)]
        self.half_lane = knobs.aisle_width / 2
        self.tf_buf = tf2_ros.Buffer()
        self.tf_listener = tf2_ros.TransformListener(self.tf_buf, self)
        self.sub = self.create_subscription(LaserScan, '/scan', self.on_scan, 10)
        # state
        self.seen_since = None      # sim time the current sighting started
        self.last_seen = None
        self.was_in_lane = None
        self.crossings = []         # (n, direction, t_seen, t_lane, warning)
        self.errs = []              # (t, along, across, n_hits) per scan with the person seen
        self.cross_errs = []        # along errors in the current crossing
        self.stray = 0              # person hits far from GT (wall filter leak, or GT wrong)
        self.blind_in_lane = 0      # scans with GT in the lane but no person hit (control)
        self.scans = 0
        self.fit = []               # wall-fit share of the first FIT_SCANS scans
        self.done = False
        self.failed = False

    def to_world(self, scan):
        try:
            # Latest transform, not the one at the scan's stamp: the scan often arrives just before the
            # odom TF for the same instant ("extrapolation into the future"). Exact here because the
            # robot is parked. A moving robot would need the stamped lookup (and a short wait).
            tf = self.tf_buf.lookup_transform('odom', scan.header.frame_id, Time())
        except tf2_ros.TransformException as e:
            self.get_logger().warn(f'TF: {e}', throttle_duration_sec=2.0)
            return None
        r = np.asarray(scan.ranges)
        ang = scan.angle_min + np.arange(len(r)) * scan.angle_increment
        ok = np.isfinite(r) & (r >= scan.range_min) & (r <= scan.range_max)
        px, py = r[ok] * np.cos(ang[ok]), r[ok] * np.sin(ang[ok])        # lidar frame
        t, yaw = tf.transform.translation, yaw_of(tf.transform.rotation)  # odom <- lidar (planar)
        ox = t.x + px * math.cos(yaw) - py * math.sin(yaw)
        oy = t.y + px * math.sin(yaw) + py * math.cos(yaw)
        c, s = math.cos(self.a.yaw), math.sin(self.a.yaw)                # world <- odom = spawn pose
        return np.stack([self.a.x + ox * c - oy * s, self.a.y + ox * s + oy * c], axis=1)

    def wall_distance(self, pts):
        d = np.full(len(pts), np.inf)
        for x0, x1, y0, y1 in self.rects:
            dx = np.maximum.reduce([x0 - pts[:, 0], np.zeros(len(pts)), pts[:, 0] - x1])
            dy = np.maximum.reduce([y0 - pts[:, 1], np.zeros(len(pts)), pts[:, 1] - y1])
            d = np.minimum(d, np.hypot(dx, dy))
        return d

    def on_scan(self, scan):
        if self.done:
            return
        t = Time.from_msg(scan.header.stamp).nanoseconds * 1e-9
        pts = self.to_world(scan)
        if pts is None:
            return
        self.scans += 1
        d = self.wall_distance(pts)
        hits = pts[d > self.a.clearance]
        gx, gy, _ = GEN.person_pose(self.k, t)
        nx, ny, _ = GEN.person_pose(self.k, t + 0.05)
        vx, vy = nx - gx, ny - gy
        moving = math.hypot(vx, vy) > 1e-4

        near = hits[np.hypot(hits[:, 0] - gx, hits[:, 1] - gy) <= SEEN_MATCH] if len(hits) else hits
        # Fail fast if the running world isn't the one these arguments describe (the probe's
        # arguments don't change the sim, they only say what to expect). 2026-12-07: three runs
        # against the wrong world gave plausible-looking warning times from wall points.
        # In a matching world the only off-wall points are the person, near GT (0 strays all run).
        if len(self.fit) < FIT_SCANS:
            self.fit.append((float(np.mean(d <= self.a.clearance)) if len(d) else 0.0, len(hits) - len(near)))
            if len(self.fit) == FIT_SCANS:
                share = min(f for f, _ in self.fit)
                strays = sum(n for _, n in self.fit)
                if share < FIT_MIN or strays > FIT_MAX_STRAY:
                    print(f'ABORT: world mismatch: {share:.0%} of points on the expected walls (need '
                          f'{FIT_MIN:.0%}), {strays} stray points in {FIT_SCANS} scans (max {FIT_MAX_STRAY}). '
                          f'The sim runs other knobs or another spawn pose than these arguments: '
                          f'relaunch it with the same values.', flush=True)
                    self.done = self.failed = True
            return
        self.stray += len(hits) - len(near)
        seen = len(near) > 0
        if seen:
            if self.seen_since is None or (self.last_seen is not None and t - self.last_seen > RESET_GAP):
                self.seen_since = t
            self.last_seen = t
            cx, cy = near.mean(axis=0)
            if moving:
                n = math.hypot(vx, vy)
                ux, uy = vx / n, vy / n
                along = (cx - gx) * ux + (cy - gy) * uy
                across = -(cx - gx) * uy + (cy - gy) * ux
                self.errs.append((t, along, across, len(near)))
                self.cross_errs.append(along)
        elif self.last_seen is not None and t - self.last_seen > RESET_GAP:
            self.seen_since = None

        in_lane = abs(gy) < self.half_lane
        if in_lane and not seen:
            self.blind_in_lane += 1
        if self.was_in_lane is False and in_lane:
            direction = '+y' if vy > 0 else '-y'
            warn = (t - self.seen_since) if self.seen_since is not None else None
            mean_along = st.mean(self.cross_errs) if self.cross_errs else float('nan')
            self.crossings.append((len(self.crossings) + 1, direction, self.seen_since, t, warn))
            ws = f'{warn:.2f} s' if warn is not None else 'NOT SEEN before the lane'
            ss = f'{self.seen_since:.2f}' if self.seen_since is not None else '-'
            print(f'crossing {len(self.crossings)} ({direction}): seen t={ss}  lane t={t:.2f}  '
                  f'warning={ws}  mean along-error this crossing={mean_along:+.3f} m', flush=True)
            self.cross_errs = []
            if len(self.crossings) >= self.a.crossings:
                self.summary()
        self.was_in_lane = in_lane

    def summary(self):
        self.done = True
        if self.failed:
            return
        if len(self.fit) == FIT_SCANS:
            print(f'world match (first {FIT_SCANS} scans): min {min(f for f, _ in self.fit):.0%} of points on the walls, '
                  f'{sum(n for _, n in self.fit)} stray points')
        w = [c[4] for c in self.crossings if c[4] is not None]
        print('\n== summary ==')
        print(f'scans {self.scans} | crossings {len(self.crossings)} | not seen before lane: '
              f'{sum(c[4] is None for c in self.crossings)}')
        if w:
            print(f'warning time: median {st.median(w):.2f} s, range {min(w):.2f}-{max(w):.2f} s '
                  f'(scan period {1 / 6:.2f} s = resolution)')
        if self.errs:
            al = [e[1] for e in self.errs]
            ac = [e[2] for e in self.errs]
            print(f'GT check ({len(self.errs)} scans with the person, moving): '
                  f'along mean {st.mean(al):+.3f} m, median |along| {st.median(map(abs, al)):.3f} m, '
                  f'median |across| {st.median(map(abs, ac)):.3f} m, max |along| {max(map(abs, al)):.3f} m')
        print(f'controls: stray person hits (> {SEEN_MATCH} m from GT) {self.stray}; '
              f'scans with GT in lane but no hit {self.blind_in_lane}')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for name, default in asdict(GEN.Knobs()).items():
        ap.add_argument('--' + name.replace('_', '-'), type=float, default=default)
    ap.add_argument('--x', type=float, default=0.0, help='spawn x (same as the launch)')
    ap.add_argument('--y', type=float, default=0.0)
    ap.add_argument('--yaw', type=float, default=0.0)
    ap.add_argument('--crossings', type=int, default=6)
    ap.add_argument('--clearance', type=float, default=0.15, help='m from every wall = a person hit')
    a = ap.parse_args()
    knob_names = set(asdict(GEN.Knobs()))
    knobs = GEN.Knobs(**{k: v for k, v in vars(a).items() if k in knob_names})
    print(f'# q13_probe  spawn=({a.x}, {a.y}, {a.yaw})  clearance={a.clearance}  knobs: '
          + ' '.join(f'{k}={v}' for k, v in asdict(knobs).items()), flush=True)
    rclpy.init()
    node = Probe(a, knobs)
    try:
        while rclpy.ok() and not node.done:
            rclpy.spin_once(node, timeout_sec=0.5)
    except KeyboardInterrupt:
        node.summary()
    failed = node.failed
    node.destroy_node()
    rclpy.try_shutdown()
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
