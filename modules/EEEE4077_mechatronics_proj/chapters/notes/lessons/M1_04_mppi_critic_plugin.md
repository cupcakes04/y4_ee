# M1.4: the MPPI critic plugin, how it loads, what it gets each cycle

Record of the step-5 session (2026-12-10 to 2026-12-12). Hello critic `fyp_dynamic_critic` (`mppi::critics::DynamicObstacleCritic`, zero cost). Mid-session the plugin **plumbing** moved to Delegate (student: no examiner asks about registration; agent built it), so the concept pass covered the load path and then the MPPI cycle, not the C++ syntax. The critic's **cost** stays Depth for M3.

Sources: installed Jazzy 1.3.14 headers + `critics.xml` [L15]; navigation2 `jazzy` `critic_manager.cpp`, `optimizer.cpp`, `constraint_critic.cpp`, `main` `critic_data.hpp`/`critic_function.hpp` [L16]. Terms: [glossary §7](glossary.md#7-plugins-and-the-critic-m1-step-5).

---

## A. Facts

| Layer | Fact | What follows from it |
|---|---|---|
| Loading | controller_server is compiled without our critic; it reads names from `FollowPath.critics` and asks **pluginlib** for each | Like a model registry in a detection framework: config name → class, no recompiling |
| Name | Jazzy builds the full name as `"mppi::critics::" + name` [L16] | Our class must live in `namespace mppi::critics` |
| Registry | In ROS 2 a CMake line `pluginlib_export_plugin_description_file(nav2_mppi_controller critics.xml)` writes `share/ament_index/resource_index/nav2_mppi_controller__pluginlib__plugin/<pkg>`; MPPI's loader reads that folder | The registry key is the **base class's package**; the `package.xml` export tag is the ROS 1 way (kept, like stock) |
| Address | The plugin XML says: class T, base B, in library L (`.so`) | No params in it; params come from the Nav2 YAML, `FollowPath.<Name>.*` |
| Start-up | `on_configure` (base class) reads `enabled`, then calls our `initialize()` once | Read our params there; in M3 also subscribe to the person tracks |
| Every cycle (20 Hz) | MPPI: shift last plan one step (**warm start**) → 2000 noisy copies (**rollouts**, each 56 × 0.05 s = 2.8 s ahead) → every critic adds into `data.costs` → weights `exp(−cost / temperature)` → weighted average → send the first command. `iteration_count: 1` [L15, L16] | The 56 steps are **future time inside one rollout**, not rounds of improvement |
| `CriticData` | `trajectories` (x, y, yaw: 2000 × 56), `state` (speeds), `path`, `goal`, `costs` (2000, the shared scoreboard) | Our critic reads rollouts and writes into `costs` |
| Stock pattern | `costs += (weight × raw)^power`, weight inside the power (`constraint_critic.cpp`) [L16] | `cost_weight` = how loud this judge is, `cost_power` = how sharply it grows; the raw penalty is the design |
| Limits | MPPI **clips** speeds to `vx_max`/`wz_max` itself; ConstraintCritic only adds a soft penalty | Hard limits don't depend on a critic |
| Jazzy vs main (Q2) | Same functions (`initialize()`, `score(CriticData&)`); Jazzy uses xtensor + `rclcpp_lifecycle`, `main` Eigen + `nav2::LifecycleNode` [L16] | Check the branch of any example before copying |

## B. The two flows (as corrected)

**Load path** (student: "the critic gets routed through their registry key, and the key has a way to take custom plugins, which is where our XML goes" ✅).

```mermaid
flowchart TD
  Y["nav2_params (temp copy, critic:=true)<br/>FollowPath.critics: [..., DynamicObstacleCritic]"] --> CS[controller_server / MPPI]
  CS -->|"'mppi::critics::' + name"| PL["pluginlib loader<br/>(package nav2_mppi_controller, base CriticFunction)"]
  R["registry folder<br/>nav2_mppi_controller__pluginlib__plugin/fyp_dynamic_critic"] --> PL
  PL --> X["critics.xml: class → libfyp_dynamic_critic.so"]
  X --> SO[".so: PLUGINLIB_EXPORT_CLASS registered the class"]
  SO -->|"construct, on_configure('FollowPath.DynamicObstacleCritic')"| I["initialize(): read params, log 'ready'"]
```

**Call path** (every cycle).

```mermaid
flowchart TD
  W["last plan, shifted one step"] --> S["2000 noisy rollouts × 56 steps"]
  S --> C1["8 stock critics: Cost (costmap), Goal, GoalAngle, PathAlign, PathFollow, PathAngle, PreferForward, Constraint"]
  S --> C2["DynamicObstacleCritic: M1 adds 0, M3 adds the person cost"]
  C1 -->|"+="| K["data.costs (2000)"]
  C2 -->|"+="| K
  K --> WT["weights exp(−cost/T)"] --> A["weighted average → first command → velocity smoother"]
  A -.->|"next cycle"| W
```

## C. The point for M3 (what clicked)

Student, 2026-12-12: stock MPPI treats the person as **frozen** for the whole 0–2.8 s of every rollout (the costmap is one picture of *now*, checked at all 56 steps); P makes the person **move along with the steps**. "Rebuilding the grid is computation; just design a critic that penalises as the robot gets closer to the person." Worked example: two rollouts, one at the person's current spot, one into where they're heading. Today CostCritic punishes the first (pointless, they'll be gone) and nothing punishes the second. Arithmetic: 1.4 m/s × 2.8 s ≈ 3.9 m vs 0.25 m inflation, so the "now" picture is true for the first ~0.2 s, about 4 of 56 steps [E: person speed from step 3].

Student, on the stock CostCritic in P: keep it on (walls), maybe lower its weight; "this is design and experimentation work". design.md already removes the tracked person's rays from the costmap so CostCritic sees walls only (decision table); P-GT (M3) shows how much that matters.

## D. Symptom → cause

| Symptom | Cause | Fix |
|---|---|---|
| `class mppi::critics::DynamicObstacleCritic … does not exist. Declared types are` (stock only) → controller_server fails → lifecycle manager aborts **all** of Nav2 | Launch terminal sourced before the new package existed (its prefix not on `AMENT_PREFIX_PATH`; `fyp_bringup` was, so `critic:=true` was accepted) | After a **new** package, re-source every terminal. `ros2 pkg prefix <pkg>` checks it |

## E. Corrections caught

| You said | Correction |
|---|---|
| The `exec_depend` lines are the bridge | A parts list (install + build order); the link is the registry entry |
| The XML assigns params to the library | The XML is an address only; params come from the Nav2 YAML |
| A critic judges grid cells | It judges **rollouts**; only CostCritic reads the grid along them |
| 56 steps: random at first, converging by 2.8 s | Future time inside one rollout; improvement comes from the warm start across cycles |
| `data.costs` is one input among several | It's the scoreboard every critic adds into; weights come from it afterwards |
| The global path is a quintic plan with kinematics | NavFn = grid shortest path, a line of points, no speed or turning; MPPI does the driving |
| Speed/turn limits come from ConstraintCritic | MPPI clips them itself; the critic is a soft extra |
| Without MPPI, Nav2 wouldn't see the person (static only) | It sees the feet (obstacle layer) and re-plans at 1 Hz: "now only", not "static only" |
| In P, rollout 1 then costs nothing | Our critic adds nothing there, but CostCritic still punishes it unless the person is masked from the costmap |
| (Agent, about itself) package.xml export is how the loader finds plugins | In ROS 2 the CMake line writes the registry entry |
| (Agent, about itself) `weight × raw^power` | Stock form is `(weight × raw)^power` |
