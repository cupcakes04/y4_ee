# EEEE4138 progress

Plan: learn each topic, then do the CW slice it unlocks. T1+T2 → T3 → T4 → **CW Task 1** → T5 → **CW Task 2** → **CW Task 3** → T6 + T7.
CW1 is due **2026-12-20 23:59** (40%). The exam is 60%, 2 h, all topics (T1 P1 sl.6).

| Topic | Files | Understanding | Worked steps |
|---|---|---|---|
| T1 intro | `T2_frames.md` Part 1 | ✓ (2026-11-25) | ☐ |
| T2 frames | `T2_frames_lab.html` (v2, equation-first) + `T2_frames.md` | ✓ (2026-11-25): chain order, gimbal nesting clicked | ☐ |
| T3 kinematics/dynamics | `T3_dynamics_lab.html` + `T3_dynamics.md` | ✓ enough (2026-11-28): panel 2 landed; panel 3 tumble skipped (student's call). Keep: ω̇ line, Tut 2 Q3 plug-in, coupling dropped near hover (T5-II sl.8) | ☐ |
| T4 forces/moments | `T4_forces_lab.html` + `T4_forces.md` | probe done (2026-11-28): gap = thrust-position → roll/pitch vs spin → yaw; why invert A. Lab built; predicts ✓ → **understood enough** | ☐ |
| T5 flight control I/II | `T5_control_lab.html` + `T5_control.md` | built (2026-11-28). Read and ask. Started before CW Task 1, which is still open | ☐ |
| T6 trajectories + T7 sensors (joined) | `T6_T7_lab.html` + `T6_T7.md` | built (2026-12-01), no probe (student's call). Tut 6 (= T6-I) + **Tut 7 (= T6-II, not Sensors)** worked in; **Tut 8 (= T7 Sensors)** added 2026-12-08 (md B7 + lab presets). Read and ask | ☐ |
| T8 filtering + complementary filter | `T8_filter_lab.html` + `T8_filter.md` | built (2026-12-08), no probe (student's call). **Tut 9 (= T8-I)** added as md §11 (2026-12-15). Read and ask | ☐ |
| T8-II Kalman + EKF | `T8b_kalman_lab.html` + `T8b_kalman.md` | built (2026-12-15), no probe. No tutorial yet; slide examples + marked invented ones. Read and ask | ☐ |

## What to watch in T2
- Order: R_vᵇ = Rx(φ)Ry(θ)Rz(ψ), rightmost first. Yaw-then-pitch ≠ pitch-then-yaw (lab panel 1).
- Two sign forms for "rotation about z" = the two directions of conversion (transpose).
- Gyro = body rates p, q, r (not attitude). Accelerometer = specific force (not distance or speed).
