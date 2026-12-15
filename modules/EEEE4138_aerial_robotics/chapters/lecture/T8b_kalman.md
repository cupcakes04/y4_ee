# T8-II worked examples: the Kalman filter

The pictures and sliders are in [T8b_kalman_lab.html](T8b_kalman_lab.html). This page is for practising the steps.
Source: Topic 8 *Sensing and Estimation II* slides (33 pages, no printed slide numbers, so **p = PDF page**). **There's no tutorial for T8-II yet.** Tutorial 9 covers T8 *Part I* and is worked in [T8_filter.md](T8_filter.md) §11. Every number has been recomputed. *(added)* = not from the slides. *(invented numbers)* = the slides' method applied to numbers I made up.
Conventions: **h is up, h = −z** (p3). P, Q, R all in m² for the height filter.

**The one idea:** carry a guess **and** how unsure it is. Predict from motion (the guess moves, the uncertainty grows), then correct toward the sensor by a fraction K that comes from comparing the two uncertainties.

It's the T8-I complementary filter with a calculated weight: $\hat\theta = \theta_g + (1-\alpha)(\theta_{acc} - \theta_g)$ ↔ $\hat h^+ = \hat h^- + K(y - \hat h^-)$.

---

## Facts card

| What | Equation | Page |
|---|---|---|
| Height convention | $h = -z$; a climb has $v > 0$ | p3 |
| Uncertainty | $P = E[(h - \hat h)^2]$, $\sigma = \sqrt P$ | p5 |
| Three variances | $P$ = estimate, $Q$ = prediction step (process), $R$ = sensor (measurement) | p6 |
| Notation | $^-$ = before the reading is used (predicted), $^+$ = after (corrected) | p7 |
| Model | $h_k = h_{k-1} + v\Delta t + w_k$, $y_k = h_k + n_k$; $w \sim (0, Q)$, $n \sim (0, R)$, independent | p8 |
| Predict | $\hat h_k^- = \hat h_{k-1}^+ + v\Delta t$, $\quad P_k^- = P_{k-1}^+ + Q$ | p9 |
| Gain | $K = \dfrac{P^-}{P^- + R}$, $0 \le K < 1$ | p10 |
| Innovation | $\varepsilon = y - \hat h^-$ (+ = the sensor says higher) | p11 |
| Correct | $\hat h^+ = \hat h^- + K\varepsilon$, $\quad P^+ = (1 - K)P^-$ | p12 |
| Missing reading | predict only; carry $\hat h^-$, $P^-$ forward. Don't reuse the old reading | p22 |
| Two states | $\mathbf x = [h;\ v]$, $F = \begin{bmatrix}1 & \Delta t\\ 0 & 1\end{bmatrix}$, $H = [1\ \ 0]$ | p24 |
| Matrix cycle | $\hat{\mathbf x}^- = F\hat{\mathbf x}^+$, $P^- = FP^+F^T + Q$, $\varepsilon = y - H\hat{\mathbf x}^-$, $K = P^-H^T(HP^-H^T + R)^{-1}$, $\hat{\mathbf x}^+ = \hat{\mathbf x}^- + K\varepsilon$, $P^+ = (I - KH)P^-$ | p25 |
| EKF | $\mathbf x_k = f(\mathbf x_{k-1}, \mathbf u_{k-1}) + \mathbf w_k$, $\mathbf y_k = g(\mathbf x_k) + \mathbf n_k$; $F = \partial f/\partial \mathbf x$ at the last corrected state, $H = \partial g/\partial \mathbf x$ at the predicted state | p26, p28 |

**Letter traps:** R was a rotation matrix (T2/T3), K was the state-feedback gain (T5-II), F was force (T3), H was the homogeneous transform (T2), and g here is a sensor function. Gravity is $g_0$ on these slides.

---

## 1 · One full cycle (p13–17)

Given: $\hat h^+ = 2.00$ m, $P^+ = 0.040$ m², $Q = 0.010$ m², $v = 0.40$ m/s, $\Delta t = 0.25$ s, $y = 2.25$ m, $R = 0.050$ m².

**Predict**
$$\hat h^- = 2.00 + 0.40(0.25) = 2.10\ \text{m}\qquad P^- = 0.040 + 0.010 = 0.050\ \text{m}^2$$
**Gain and disagreement**
$$K = \frac{0.050}{0.050 + 0.050} = 0.50\qquad \varepsilon = 2.25 - 2.10 = +0.15\ \text{m}$$
**Correct**
$$\hat h^+ = 2.10 + 0.50(0.15) = 2.175\ \text{m}\qquad P^+ = (1 - 0.50)(0.050) = 0.025\ \text{m}^2,\quad \sigma^+ = \sqrt{0.025} \approx 0.158\ \text{m}$$

The estimate moved up 0.075 m, landing between the prediction (2.100) and the reading (2.250) (p17). P dropped from 0.050 to 0.025.

## 2 · The next cycle (p18)

Start from $2.175$ m, $0.025$ m². Same $v$, $\Delta t$, $Q$, $R$; new $y = 2.30$ m.
$$\hat h^- = 2.175 + 0.100 = 2.275\qquad P^- = 0.025 + 0.010 = 0.035$$
$$K = \frac{0.035}{0.085} \approx 0.412\qquad \varepsilon = 2.30 - 2.275 = 0.025$$
$$\hat h^+ = 2.275 + 0.412(0.025) \approx 2.2853\ \text{m}\qquad P^+ = (1 - 0.412)(0.035) \approx 0.0206\ \text{m}^2$$
K changed (0.50 → 0.412) because $P^-$ changed. It wasn't anything to do with the reading.

**Where it ends up** *(added)*: with fixed $Q$ and $R$, $K$ settles to a constant. For $Q = 0.010$, $R = 0.050$: $P^-_\infty = \tfrac{Q + \sqrt{Q^2 + 4QR}}{2} = 0.0279$, so $K_\infty = 0.358$. A Kalman filter with a constant gain is the T8-I recursive filter with $\alpha = 1 - K = 0.642$.

## 3 · Noisier sensor → less weight (p20–21)

Hold $P^- = 0.050$:

| $R$ (m²) | $K = P^-/(P^- + R)$ | meaning |
|---|---|---|
| 0.050 | 0.50 | equal trust |
| 0.200 | 0.20 | mostly trust the prediction |

Getting R from calibration (p21): a sensor error of $\sigma = 0.20$ m → $R = 0.20^2 = 0.040$ m². Going the other way (p5): $P = 0.040$ → $\sigma = 0.20$ m.

## 4 · Missing readings (p22) *(invented numbers)*

From §2 ($2.2853$ m, $0.0206$ m²), the next two readings are missing:
$$\hat h = 2.2853 + 2(0.100) = 2.4853\ \text{m}\qquad P = 0.0206 + 2(0.010) = 0.0406\ \text{m}^2\ (\sigma\ 0.14 \to 0.20\ \text{m})$$
You keep predicting and skip the correction. P grows by Q each step (when $Q > 0$).

## 5 · Two states, one step *(invented numbers, method p24–25)*

The §1 numbers, now with $v$ as a state: $\hat{\mathbf x}^+ = [2.00;\ 0.40]$, $P^+ = \operatorname{diag}(0.040,\ 0.010)$, $Q = \operatorname{diag}(0.010,\ 0.005)$, $R = 0.050$, $y = 2.25$, $\Delta t = 0.25$.

$$\hat{\mathbf x}^- = F\hat{\mathbf x}^+ = \begin{bmatrix}2.00 + 0.25(0.40)\\ 0.40\end{bmatrix} = \begin{bmatrix}2.10\\ 0.40\end{bmatrix}\qquad P^- = FP^+F^T + Q = \begin{bmatrix}0.0506 & 0.0025\\ 0.0025 & 0.0150\end{bmatrix}$$
$$HP^-H^T + R = 0.0506 + 0.050 = 0.1006\qquad K = \frac{1}{0.1006}\begin{bmatrix}0.0506\\ 0.0025\end{bmatrix} = \begin{bmatrix}0.503\\ 0.0248\end{bmatrix}$$
$$\varepsilon = 2.25 - 2.10 = 0.15\qquad \hat{\mathbf x}^+ = \begin{bmatrix}2.10 + 0.503(0.15)\\ 0.40 + 0.0248(0.15)\end{bmatrix} = \begin{bmatrix}2.1755\\ 0.4037\end{bmatrix}$$
The height result is almost the scalar one. The new part is that **v also moved**, even though the sensor only reads h. That happens through the off-diagonal 0.0025, which appears because h was predicted using v. (numpy: $P^+ = [0.02516\ 0.00124;\ 0.00124\ 0.01494]$.)

## 6 · EKF measurement slope (p26–29)

Pure stationary pitch: $f_x = g(\theta) = 9.81\sin\theta$. At $\hat\theta^- = 0.20$ rad:
$$g(0.20) = 9.81\sin 0.20 = 1.95\ \text{m/s}^2\qquad H = \frac{dg}{d\theta} = 9.81\cos 0.20 = 9.61\ (\text{m/s}^2)/\text{rad}$$
Measured $f_x = 2.05$ → residual $= 2.05 - 1.95 \approx 0.10$ m/s² (in sensor units). The gain turns it into a correction in rad (state units).

**Finishing it** *(invented numbers: $P^- = 0.01$ rad², $R = 0.04$ (m/s²)²)*:
$$K = \frac{P^-H}{H^2P^- + R} = \frac{0.01(9.61)}{9.61^2(0.01) + 0.04} = 0.0997\ \text{rad per m/s}^2\qquad \hat\theta^+ = 0.20 + 0.0997(0.101) = 0.2101\ \text{rad}$$
Check: $\arcsin(2.05/9.81) = 0.2105$ rad. That's close because the residual is small. Further away, the tangent drifts off the curve: 0.3 rad on, the curve gives 4.70 and the tangent 4.83 (p27).

---

## Explain questions: answer shapes (p21–23, p26–33)

- **Effect of R ↑:** K ↓ → trusts the prediction more, follows the sensor less. The same reading gets less weight.
- **Effect of Q ↑:** P⁻ ↑ → K ↑ → follows readings more, responds faster to real motion, noisier. Q too small → slow to follow real (unmodelled) motion. R too small → chases noise (p21). Smooth output alone doesn't prove the tuning is right. Check the residuals against independent data.
- **Missing reading:** predict only, carry $\hat h^-$, $P^-$. Don't reuse an old reading as new information. With $Q > 0$, the uncertainty grows (p22).
- **Sensor bias:** the model assumes zero-mean noise, and a persistent offset breaks that. Corrections pull the estimate toward the biased sensor while P stays small: the filter is **confidently wrong**. Fixes: calibrate, use an independent reference, or estimate a bias state (if it's observable). Raising R only reduces the bias's influence. It doesn't remove it (p23).
- **Why an EKF:** rotations and some sensor models are nonlinear. Predict with the nonlinear f and g. Propagate uncertainty and compute the gain with the local slopes (Jacobians), recalculated every step. It's the same predict/correct cycle (p26–28).
- **System integration:** predict when motion info arrives, correct when a valid reading arrives (at its timestamp). Align frames, units, reference heights and angle conventions. Don't double-count information. Test stationary → known motion → innovations → missing and bad readings, in simulation or on logged data before closing the loop (p31–32).
