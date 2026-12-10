# fyp_bringup

Step 3: the corridor world, **generated** from a few knobs. Step 4: the Nav2 map from the same knobs, and Nav2 with stock MPPI (B0). Specs: `chapters/notes/milestones/M1_sim_nav2.md`, steps 3 and 4.

```bash
# step 4: sim + Nav2 + RViz (person off), then a goal from RViz or the script
ros2 launch fyp_bringup nav.launch.py people:=0
ros2 run fyp_bringup goal_check.py --log run1.txt     # goal (12.5, 0): result, time, pose error

# step 3: robot at the start, default knobs (aisle 1.3, square 3.0, approach 6, exit 4, side arms 4)
ros2 launch fyp_bringup corridor.launch.py rviz:=true

# change a knob = one launch argument; park the robot at x = 4
ros2 launch fyp_bringup corridor.launch.py square_side:=1.3 x:=4.0 rviz:=true

# just look at the generated world (no sim)
ros2 run fyp_bringup make_world.py --aisle-width 1.0 | less
```

| File | What |
|---|---|
| `scripts/make_world.py` | Knobs → wall rectangles + actor waypoints → SDF. Step 4 rasterises the same rectangles into the map |
| `scripts/make_world.py` → `write_map()` | Same rectangles → `map.pgm` + `map.yaml` (0.05 m, unknown outside, walls on every touched cell) |
| `config/nav2_params.yaml` | Stock Nav2 params; our changes tagged `# FYP spec N` (diff against `/opt/ros/jazzy/share/nav2_bringup/params/nav2_params.yaml`) |
| `launch/nav.launch.py` | corridor + map_server (own lifecycle manager) + static `map → odom` = spawn pose + stock `navigation_launch.py` + RViz |
| `scripts/goal_check.py` | One goal → result, sim time, Nav2's pose vs Gazebo's truth |
| `launch/corridor.launch.py` | Every knob is a launch argument; writes `/tmp/fyp_corridor_<pid>.sdf`, then runs `fyp_description`'s `sim.launch.py` |

New launch file or script → rebuild (`colcon build --symlink-install`); editing an existing one → just relaunch.
