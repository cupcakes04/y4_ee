# fyp_bringup

Step 3: the corridor world, **generated** from a few knobs (spec: `chapters/notes/milestones/M1_sim_nav2.md`, step 3). Nav2 joins this package at step 4.

```bash
# robot at the start, default knobs (aisle 1.3, square 3.0, approach 6, exit 4, side arms 4)
ros2 launch fyp_bringup corridor.launch.py rviz:=true

# change a knob = one launch argument; park the robot at x = 4
ros2 launch fyp_bringup corridor.launch.py square_side:=1.3 x:=4.0 rviz:=true

# just look at the generated world (no sim)
ros2 run fyp_bringup make_world.py --aisle-width 1.0 | less
```

| File | What |
|---|---|
| `scripts/make_world.py` | Knobs → wall rectangles + actor waypoints → SDF. Step 4 rasterises the same rectangles into the map |
| `launch/corridor.launch.py` | Every knob is a launch argument; writes `/tmp/fyp_corridor_<pid>.sdf`, then runs `fyp_description`'s `sim.launch.py` |

New launch file or script → rebuild (`colcon build --symlink-install`); editing an existing one → just relaunch.
