# q13_junction_visibility — runnable side

Write-up (question, answer criteria, results): [`chapters/research/q13_junction_visibility`](../../../chapters/research/q13_junction_visibility/README.md).

`q13_probe.py`: robot parked; per scan it puts the lidar points in the world frame, keeps the ones away from the walls (the person), and compares them with the generator's ground truth `person_pose(t)`. Prints one line per crossing (warning time) and a summary (GT check + controls).

```bash
# terminal 1: the sim, robot parked (knobs and spawn must match terminal 2)
ros2 launch fyp_bringup corridor.launch.py gui:=false x:=4.0 square_side:=3.0
# terminal 2
python3 q13_probe.py --x 4.0 --square-side 3.0 --crossings 6 | tee /tmp/q13.txt
```

**Relaunch the sim for every configuration**: the probe's arguments only say what to expect; it aborts if the running world doesn't match them.

Four configurations: x ∈ {0, 4} × `square_side` ∈ {3.0, 1.3}. Paste each output into `chapters/notes/milestones/assets/log.txt`.
