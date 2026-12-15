# T8 worked examples: filtering and the complementary filter

The pictures and sliders are in [T8_filter_lab.html](T8_filter_lab.html). This page is for practising the steps.
Source: Topic 8 *Sensing and Estimation I* slides (no printed slide numbers, so **p = PDF page**). **Tutorial 9 = T8 Part I** (worked in §11 below). Tutorial 8 covers T7 Sensors and is worked in [T6_T7.md](T6_T7.md) B7. Part II (Kalman) is in [T8b_kalman.md](T8b_kalman.md). Every number has been recomputed. *(added)* = not from the slides.
Conventions: body $x$ forward, $z$ down, $\theta > 0$ = **nose-up** (p21). $g = 9.81$.

**The one idea:** a reading is not the state. Calibration removes what you **know** (bias, scale). Filtering shrinks what's **random** (noise), and pays for it in **delay**. Fusion uses a second sensor whose errors are the opposite kind.

---

## Facts card

| What | Equation | Page |
|---|---|---|
| Order | sensor → calibration → filtering → controller | p4 |
| Calibration | $\hat x = (y - b)/k_s$. Removes bias and scale, **not** noise | p5–6 |
| Moving average | $\hat x_k = \dfrac{y_k + y_{k-1} + \dots + y_{k-N+1}}{N}$ | p8 |
| Its noise and delay | $\sigma_{out} = \sigma_{in}/\sqrt N$ (independent, equal-variance noise); delay $= (N-1)\Delta t/2$ | p10 |
| Recursive (first-order) | $\hat x_k = \alpha\hat x_{k-1} + (1-\alpha)y_k$, $0 \le \alpha < 1$; $\alpha$ = weight on the **old** estimate | p11 |
| Bigger $\alpha$ | smoother, slower | p12, p14 |
| Time constant | $\tau\,\dot{\hat x} + \hat x = y$; 63% at $\tau$, 95% at $3\tau$, 99% at $5\tau$ | p15 |
| $\tau \leftrightarrow \alpha$ | $\alpha = \dfrac{\tau}{\tau + \Delta t}$, $\tau = \dfrac{\alpha\Delta t}{1 - \alpha}$, $f_c = \dfrac{1}{2\pi\tau}$ (backward Euler) | p16 |
| Gyro predict | $\theta_{g,k} = \hat\theta_{k-1} + q_{c,k}\Delta t$, $q_c$ = bias-corrected rate (pure pitch, zero roll) | p20 |
| Accelerometer tilt | at rest: $f_x = g\sin\theta$, $f_z = -g\cos\theta$, $\theta_{acc} = \operatorname{atan2}(f_x, -f_z)$. Valid only if translation is small | p21 |
| Complementary filter | $\hat\theta_k = \alpha\theta_{g,k} + (1-\alpha)\theta_{acc,k} = \theta_{g,k} + (1-\alpha)(\theta_{acc,k} - \theta_{g,k})$ | p25–26 |
| Why "complementary" | $H_L = \dfrac{1}{\tau s + 1}$ on the accel angle, $H_G = \dfrac{\tau s}{\tau s + 1}$ on the gyro **angle**, $H_L + H_G = 1$ | p30 |
| Leftover gyro bias | gyro alone: error $= bt$. Fused: steady error $\approx \tau b$ | p31 |

**The trap:** $\alpha$ is the weight on the **old** estimate / gyro prediction, not on the new reading. (In T5, $\alpha$ was angular acceleration; in T6-II it was the circle angle.)

---

## 1 · Calibrate first (p5)

$k_s = 1$, $b = 1$ m, $y = 11$ m:
$$\hat x = \frac{11 - 1}{1} = 10\ \text{m}$$
Calibration fixes the offset. The random scatter is still there, so filtering comes next. Averaging *un*-calibrated readings gives a smooth line at the wrong height (p6).

## 2 · Moving average (p8–10)

Window 9, 11, 10, 10 (newest last):
$$\hat x_k = \frac{9 + 11 + 10 + 10}{4} = \frac{40}{4} = 10.00\ \text{m}$$
Next reading 12 m arrives → drop the oldest (9), add the newest:
$$\hat x_{k+1} = \frac{11 + 10 + 10 + 12}{4} = \frac{43}{4} = 10.75\ \text{m}$$
Cost of $N = 4$, $\Delta t = 0.10$ s: noise $\times 1/\sqrt4 = 0.5$ (halved), delay $= (4-1)(0.10)/2 = 0.15$ s.

## 3 · Recursive filter, step input (p13)

$\alpha = 0.8$, estimate starts at 0, reading jumps to 10:

| Update | $0.8\,\hat x_{k-1} + 0.2\,y_k$ | $\hat x_k$ |
|---|---|---|
| 1 | $0.8(0) + 0.2(10)$ | 2.00 |
| 2 | $0.8(2) + 0.2(10)$ | 3.60 |
| 3 | $0.8(3.6) + 0.2(10)$ | 4.88 |

Each row's answer becomes the next row's $\hat x_{k-1}$.

**Try one (p18–19):** 75% previous + 25% new, previous 4 m, reading 8 m → $0.75(4) + 0.25(8) = 5$ m. So $\alpha = 0.75$.

## 4 · Time constant → weight (p16)

$\tau = 0.08$ s:
$$\Delta t = 0.02:\ \alpha = \frac{0.08}{0.10} = 0.8 \qquad \Delta t = 0.01:\ \alpha = \frac{0.08}{0.09} = 0.889 \qquad f_c = \frac{1}{2\pi(0.08)} = 1.99\ \text{Hz}$$
If you halve $\Delta t$ but keep $\alpha = 0.8$: $\tau = 0.8(0.01)/0.2 = 0.04$ s, so the filter is twice as fast as designed *(added)*. "Changing $\Delta t$ changes the physical response unless $\alpha$ is updated."

## 5 · Accelerometer tilt, and how it's fooled (p21–22)

$\theta = 30°$ at rest: $f_x = 9.81\sin30° = 4.905$, $f_z = -9.81\cos30° = -8.496$ m/s²:
$$\theta_{acc} = \operatorname{atan2}(4.905,\ 8.496) = 30.0°$$
Level ($\theta = 0$), accelerating forward at $a_x = 2$ m/s²: $f_x = 2$, $f_z = -9.81$:
$$\theta_{acc} = \operatorname{atan2}(2,\ 9.81) = 11.5°\ \text{nose-up}\quad(\text{false: it is level})$$
(Links to T7: $\mathbf f = \mathbf a - \mathbf g$, so translation and tilt both change $f_x$.)

## 6 · One complementary-filter update (p20, p25–27)

$\hat\theta_{k-1} = 10°$, $q_c = 20$ °/s, $\Delta t = 0.02$ s, $\theta_{acc} = 8°$, $\alpha = 0.98$.

$$\theta_g = 10 + 20(0.02) = 10.4°$$
$$\text{disagreement} = 8 - 10.4 = -2.4°,\qquad \text{correction} = 0.02(-2.4) = -0.048°$$
$$\hat\theta_k = 10.4 - 0.048 = 10.352°$$
Negative disagreement → negative correction. It moves only a small way toward the accelerometer.

## 7 · The next update starts from the fused value (p28)

$\hat\theta_{k-1} = 10.352°$, $q_c = 10$ °/s, $\theta_{acc} = 9°$, same $\alpha$, $\Delta t$:
$$\theta_g = 10.352 + 10(0.02) = 10.552°$$
$$\text{correction} = 0.02(9 - 10.552) = -0.03104°,\qquad \hat\theta_k = 10.552 - 0.03104 = 10.521°$$
Don't restart from 10° or from a separate, drifting gyro-only angle.

## 8 · Choosing α (p29)

Same prediction 10°, accelerometer 8°:

| | correction | fused | trade-off |
|---|---|---|---|
| $\alpha = 0.98$ | $0.02(8 - 10) = -0.04°$ | 9.96° | less accel noise; slower drift correction |
| $\alpha = 0.80$ | $0.20(8 - 10) = -0.40°$ | 9.60° | faster drift correction; more false tilt gets in |

## 9 · What fusion leaves behind (p31, p33)

True pitch 0, leftover gyro bias $b = 0.5$ °/s, $\alpha = 0.98$, $\Delta t = 0.02$ s.
- Gyro alone after 10 s: $0.5 \times 10 = 5°$ (and still growing).
- Fused: $\tau = 0.98(0.02)/0.02 = 0.98$ s → steady error $\approx \tau b = 0.98 \times 0.5 = 0.49°$ (bounded, but not zero).
- Why $\tau b$ *(added check)*: at steady state $e = \alpha(e + b\Delta t)$ → $e = \dfrac{\alpha b\Delta t}{1-\alpha} = \tau b$.

A **long** false tilt (p33, sustained forward acceleration) also gets through: after a few $\tau$ the fused angle reads the false tilt. "Smoothing and fusion both depend on valid sensor information."

## 10 · Crossover *(added numbers, from p16 + p30)*

$\alpha = 0.98$, $\Delta t = 0.02$ → $\tau = 0.98$ s → $f_c = 1/(2\pi \cdot 0.98) = 0.162$ Hz. Slower pitch changes come mainly from the accelerometer, faster ones from the gyro. At $f_c$, $|H_L| = |H_G| = 0.707$. The **complex** sum is 1; the magnitudes don't add to 1.

---

## Checks before you trust an estimate (p17)

1. Stationary test: compare raw and filtered scatter. Is a bias still there? A flat trace alone doesn't prove the estimate is correct.
2. Motion test: apply a real step or tilt. Does the estimate catch up fast enough? Too much delay hurts the controller.
3. Sampling: digital smoothing can't undo aliasing. Initialise from a valid measurement, and keep units and timing consistent.

---

## 11 · Tutorial 9 (= T8 Part I; numbers verbatim, official answers)

Conventions (Tut 9 p3): body $x$ forward, $z$ down, $\theta > 0$ nose-up, $g = 9.81$. **Letter trap:** Tut 9 writes the calibration as $h_m = a h + b$, so the scale here is $a$ (the slides used $k_s$, T7 used $k$).

**Q1 (sensor choice, 1 m indoor hover).** (a) The downward range sensor, because it measures floor clearance directly (when level, range ≈ vertical distance). (b) Range sensor: tilt and bad surface returns distort it or make it drop out. Barometer: pressure changes and airflow disturb it at low hover. (c) No. An accelerometer needs gravity compensation and double integration, so small errors pile up, and it doesn't measure distance directly.

**Q2 (recursive filter, step).** $\hat x_0 = 0$, $y = 10$:
(a) $\alpha = 0.8$: $0.8(0) + 0.2(10) = 2.00$ → $0.8(2) + 0.2(10) = 3.60$ → $0.8(3.6) + 0.2(10) = 4.88$ m (= §3).
(b) $\alpha = 0.2$: $0.2(0) + 0.8(10) = 8$ m, so **α = 0.2 responds faster**. More smoothing = more lag.

**Q3 (calibrate, then differentiate).** $h_m = 1.20h + 0.060$, readings 1.50 and 1.56 m, 20 Hz.
$$h = \frac{h_m - 0.060}{1.20}:\quad \frac{1.50 - 0.060}{1.20} = 1.20\ \text{m},\quad \frac{1.56 - 0.060}{1.20} = 1.25\ \text{m}$$
$$\Delta t = 1/20 = 0.050\ \text{s},\qquad \text{rate} = \frac{1.25 - 1.20}{0.050} = +1.00\ \text{m/s}\ \text{(distance from the floor grows: rising)}$$
The offset cancels in a difference, but the scale error doesn't: the raw difference 0.06 m gives 1.2 m/s, which is wrong.

**Q4 (accelerometer pitch).** $f_x = +4.905$, $f_z = -8.496$:
$$\theta_{acc} = \operatorname{atan2}(4.905,\ 8.496) \approx +30°\ \text{nose-up}$$
(c) It's held still, so the ideal gyro reads $q = 0$ °/s. A tilt can exist with zero rotation rate (gyro = **rate**, not angle). (d) Level: $f_x = 0$, $f_z = -9.81$. MATLAB: `atan2d(fx,-fz)` gives degrees, `atan2` gives radians.

**Q5 (complementary filter, two samples).** = §6 + §7 exactly: $\theta_g = 10.4°$, correction $-0.048°$, fused $10.352°$. Then $10.552°$, correction $-0.03104°$, fused $10.52096° \approx 10.521°$. The second sample starts from the **fused** 10.352°.

