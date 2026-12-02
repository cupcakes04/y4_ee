# Step 2: predict before you run (2026-12-02)

Read `ws/src/fyp_description/` first. Write a guess under each question **before** running anything; a wrong guess is useful. Add anything else you notice or don't get, anywhere.

1. **Where each spec decision lives.** For spec decisions 1–6 (milestone file), name the file and the tag or property that carries it.

2. **`view_frames`.** Which frames will the PDF show? For each edge: static or dynamic, and who publishes it (it prints the broadcaster).

3. **Gazebo's link list.** In the Gazebo GUI's entity tree, how many links will `fyp_robot` have, and what are they called? Why?

4. **RViz, fixed frame `odom`, while you drive in a circle.** What do the scan points on the walls do? What happens if you switch the fixed frame to `base_link`?

5. **Break one thing on purpose.** Comment out the JointStatePublisher plugin in `gazebo.xacro`, relaunch (no rebuild: symlink install). What breaks, where, and what still works?

6. **The open bug.** Odom and Gazebo's true pose disagree on turns (milestone file, Build notes). Your first guess at the cause, before you dig in.

## Your answers

