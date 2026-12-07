# Practical 5 Guide: State-Space Design and Comparison

This guide covers `EEEE4138 Practical 5 Guided Laboratory.pdf` (cited as **[P5 §n]**). It builds `Practical5_StateFeedback.slx` from your Lab 4 model, with `student_id = 19` (X configuration).
**Lab 5 is CW Task 3.** The five SF runs in [§8](#8-run-the-5-coursework-runs), compared against the matching Lab 4 PD runs, are the Task 3 evidence.

> **Same style as Lab 4:** each step shows the finished code or block settings, what it does, and why. The model and scripts in this folder are already built this way. `Practical4_Tracking.slx` is the untouched copy you can rebuild from.
>
> **Headline result:** the taught channel design gives **exactly the Lab 4 gains**. The SF and PD runs are **bit-for-bit identical**: every samplewise difference is 0. That is expected and accepted [P5 §5, CW Task 3.3: "a justified equivalent design is acceptable, and better performance is not assumed"]. Most of the marks are for **explaining** why.

---

## 0. What is reused vs new

Lab 5 adds no new blocks to the plant. It changes **where the gains come from**: Lab 4 built them from `wnXY, wnD, wnAtt, zeta`. Lab 5 derives six gains from a linear hover model and pole placement, checks them on the full 12-state model, and only then feeds them into the same controller.

```mermaid
flowchart LR
    classDef reused fill:#e5e7eb,stroke:#6b7280,color:#111
    classDef changed fill:#dbeafe,stroke:#2563eb,color:#111
    classDef new fill:#fee2e2,stroke:#dc2626,color:#111

    subgraph design["practical5_linearise.m (offline design)"]
      AB["Ahover, Bhover,<br/>Chover, Dhover"]:::new --> RK["rank(Co), rank(Ob)"]:::new
      AB --> G["channel poles →<br/>kXY dXY kD dD kA dA"]:::new --> K["full K (4×12)<br/>eig(A − BK) < 0"]:::new
    end
    G -->|"6 workspace values"| C1
    subgraph sim["Practical5_StateFeedback.slx"]
      REF["Reference"]:::reused --> C1["PositionSF<br/>kp, kd inputs"]:::changed --> C2["AttitudeSF<br/>kA, dA inputs"]:::changed
      C1 --> MUX["Mux → Allocation → Motor stage<br/>→ RotorLoads → plant"]:::reused
      C2 --> MUX
    end
```

| Status | Blocks / files |
| :--- | :--- |
| ⬜ **Untouched** | `Reference`, `caseId`, `Mux`, `Allocation`, `Motor lag & swotch` subsystem, `RotorLoads`, `State Derivative`, `Integrator`, every plant Constant, all 7 To Workspace logs |
| 🟦 **Code changed** | `PositionPD` → renamed **`PositionSF`**, `AttitudePD` → renamed **`AttitudeSF`** |
| 🔧 **Constants re-pointed** | `Constant18` (`wnXY`) → **`kp_pos`** = `[kXY; kXY; kD]`; `Constant16` (`wnD`) → **`kd_pos`** = `[dXY; dXY; dD]`; `Constant10` (`wnAtt`) → **`kA`**; `Constant6` (`zeta`) → **`dA`** |
| 🟥 **New scripts** | `practical5_linearise.m` (completed template), `practical5_checks.m`, `run_practical5_all.m`, `compare_pd_sf.m`, `local_model_checks.m` |

**Not changed** [P5 Prep 4–5]: plant, allocation, logging, `m_nom` in the controller, tilt and vertical limits, thrust compensation, `Omega_max = 800`. Motor lag stays **disabled** (`lagEnabled = 0`) in every Lab 5 run.

---

## 1. Quick Start

1. Folder: `Lab5_S20617556` plays the role of the PDF's `Practical5_Sxx`. It is a copy of the completed Lab 4 folder, **including** `results/PD_*`. The SF runs are compared against those.
2. Order (same as the PDF): **design script → model → small checks → 5 runs → comparison**.

```matlab
practical4_setup; practical5_linearise     % design only: prints ranks, tolerances, poles
practical5_checks                           % 3 small-command checks on a temp copy
run_practical5_all                          % 5 coursework runs (skips existing)
compare_pd_sf                               % PD vs SF tables
local_model_checks                          % linear vs nonlinear, fixed K vs heading
```

### Key numbers (`student_id = 19`)

| Quantity | Value |
| :--- | :--- |
| `m_nom` | 2.505 kg |
| `Jx = Jy`, `Jz` | 0.038958, 0.064930 kg m² |
| `T0 = m_nom g` | 24.574 N |
| `g` | 9.81 m/s² |

---

## 2. Step 1: Hover perturbation model [P5 §1]

### Equilibrium

$X_0 = 0$ (at the origin, level, $\psi = 0$, at rest), $T_0 = m_{nom}g$, $M_0 = 0$. No drag, no motor lag. Perturbations: $\delta X = X - X_0$, $\delta U = [\delta T\ M_x\ M_y\ M_z]^T$ in **N and N m**.

### Where each equation comes from (linearising `StateDerivative`)

| Equation | From the nonlinear model, at hover |
| :--- | :--- |
| $\delta\dot N = \delta u,\ \delta\dot E = \delta v,\ \delta\dot D = \delta w$ | $\dot p = R\,v_b$ with $R \approx I$ at $\phi=\theta=\psi=0$ |
| $\delta\dot u = -g\,\delta\theta$ | gravity in body axes $R^T[0;0;g]$: its x-part is $-g\sin\theta \approx -g\theta$. Nose down ($\theta<0$) → forward |
| $\delta\dot v = g\,\delta\phi$ | y-part $g\sin\phi\cos\theta \approx g\phi$. Roll right → right |
| $\delta\dot w = -\delta T/m_{nom}$ | z: $g\cos\phi\cos\theta - T/m \approx g - (T_0+\delta T)/m = -\delta T/m$. **More thrust → upward (negative Down) acceleration** |
| $\delta\dot\phi = \delta p$ etc. | Euler-rate matrix $E \approx I$ at zero tilt |
| $\delta\dot p = M_x/J_x$ etc. | $J\dot\omega = M - \omega\times J\omega$; the cross term is second order |

Every dropped term is a **product of two small quantities** ($\omega\times v_b$, $\omega\times J\omega$) or a $\sin/\cos$ replaced by its first-order value. That is what "local" means.

### The code

```matlab
Ahover=zeros(12,12);
Ahover(1,4)=1;  Ahover(2,5)=1;  Ahover(3,6)=1;      % dN/dt=u, dE/dt=v, dD/dt=w
Ahover(4,8)=-g;                                       % du/dt = -g*theta
Ahover(5,7)= g;                                       % dv/dt = +g*phi
Ahover(7,10)=1; Ahover(8,11)=1; Ahover(9,12)=1;     % Euler rates = body rates

Bhover=zeros(12,4);
Bhover(6,1)=-1/m_nom;                                 % dw/dt = -dT/m
Bhover(10,2)=1/Jx; Bhover(11,3)=1/Jy; Bhover(12,4)=1/Jz;

Chover=zeros(4,12);                                   % y = [N E D psi]'
Chover(1,1)=1; Chover(2,2)=1; Chover(3,3)=1; Chover(4,9)=1;
Dhover=zeros(4,4);
```

**Rule:** the derivative's state number is the **row**, the state or input it depends on is the **column**. E.g. $\dot u = -g\theta$: $u$ is state 4, $\theta$ is state 8 → `Ahover(4,8) = -g`.

### Dimensions and units

| Matrix | Size | Nonzero entries and units |
| :--- | :--- | :--- |
| `Ahover` | 12×12 | 1 (s⁻¹ per unit: m/s → m, rad/s → rad); $\mp g$ = 9.81 m s⁻² rad⁻¹ |
| `Bhover` | 12×4 | $-1/m_{nom}$ = −0.3992 kg⁻¹ (m/s² per N); $1/J_x = 1/J_y$ = 25.669, $1/J_z$ = 15.401 kg⁻¹ m⁻² (rad/s² per N m) |
| `Chover` | 4×12 | 1 (dimensionless selector: m → m, rad → rad) |
| `Dhover` | 4×4 | zeros: no input reaches an output directly |

### Why `Ahover` has only zero eigenvalues

- `Ahover` contains **only integrations**: every nonzero entry passes one state into the derivative of a state **further down a chain**. Nothing feeds back on itself or upstream: no spring, no damping (drag is 0 at this equilibrium).
- The states form four open chains:
  `My → q → θ → u → N`, `Mx → p → φ → v → E`, `T → w → D`, `Mz → r → ψ`.
  Ordered along the chains, `Ahover` is **strictly upper triangular**, so its eigenvalues are its diagonal: all zero. Equivalently $A^4 = 0$ (nilpotent; the longest chain has 4 states).
- **Physically:** hover is **neutrally unstable**. A position offset just stays. A velocity persists. A small tilt gives constant acceleration, so velocity grows like $t$ and position like $t^2$. These are 12 repeated poles at $s = 0$ with growth that is polynomial, not exponential. The open loop is not asymptotically stable, which is why feedback is needed.

---

## 3. Step 2: Controllability and observability [P5 §2]

```matlab
Co=[]; Ob=[];
for j=0:11
    Co=[Co Ahover^j*Bhover];          % 12 x 48
    Ob=[Ob; Chover*Ahover^j];         % 48 x 12
end
sc=svd(Co); so=svd(Ob);
tolC=max(size(Co))*eps(max(sc));
tolO=max(size(Ob))*eps(max(so));
rankC=sum(sc>tolC); rankO=sum(so>tolO);
```

### Results

| | Rank | Tolerance | Singular values |
| :--- | :---: | :--- | :--- |
| Controllability `Co` | **12** | `tolC` = 1.364 × 10⁻¹² | 251.81 (×4), 25.669 (×4), 15.401 (×2), 0.3992 (×2) |
| Observability `Ob` | **12** | `tolO` = 8.5 × 10⁻¹⁴ | 9.81 (×4), 1 (×8) |

Optional check: with each tolerance ÷100 and ×100, both ranks stay 12. The smallest real singular value (0.399) sits about **11 orders of magnitude** above the threshold, so the count is not fragile.

### What the numbers mean

- **Full rank (12) for `Co`:** the columns of $[B, AB, \dots, A^{11}B]$ span all of $\mathbb{R}^{12}$. Some input history can drive the aircraft from any perturbed state to any other, so **every** state can be moved.
- **Full rank (12) for `Ob`:** the only initial state that gives zero output for all time (with zero input) is $\delta X = 0$. So the measured $[N, E, D, \psi]$ histories pin down all 12 states, including velocities, angles and rates you never measure directly.
- **Why the tolerance:** SVD in floating point never returns exact zeros. Anything below `tolC` is indistinguishable from round-off (`eps(max(sc))` is the spacing of doubles near the largest singular value, scaled by the matrix size). The tolerance is **relative** to the biggest singular value, so it adapts to the units.
- **Where the singular values come from:** each state is reached by exactly one column of `Co`, with gain = the product of the entries along its chain. For example, N is reached through $A^3B$ with gain $g/J_y$ = 251.8, θ through $AB$ with $1/J_y$ = 25.7, and D through $AB$ with $1/m$ = 0.399. The columns are orthogonal, so these products are the singular values. Same idea for `Ob`: $\theta$ shows up in N's second derivative times $g$ → 9.81.

### Checkpoint answers [P5 §2]

- **My → q → θ → u → N:** a pitch moment gives pitch acceleration $\dot q = M_y/J_y$. Integrating gives the pitch rate $q$, and integrating again gives the angle $\theta$. A tilt points part of the thrust horizontally: $\dot u = -g\theta$. Integrating twice gives $N$. Four integrators, so N is the 4th integral of $M_y$, through `Co`'s column $A^3B$.
- **Why an input controls position though its `Bhover` row is zero:** `B` only says what an input changes **directly** (the first derivative). Controllability is about what it changes **over time**, through `A`. Rows 1–9 of `B` are zero, but $AB$, $A^2B$, $A^3B$ carry the effect down each chain. A zero row in `B` means "not instantly", not "never".
- **No observer:** the simulation feeds back the ideal 12-state `X`, so full rank of `Ob` is a statement about the model, not something the controller uses.

---

## 4. Step 3: Channel gains [P5 §3]

### The taught two-state channel

$\xi = [\text{position deviation};\ \text{velocity}]$, $\dot\xi = A_2\xi + B_2 a$ with $A_2 = \begin{bmatrix}0&1\\0&0\end{bmatrix}$, $B_2 = \begin{bmatrix}0\\1\end{bmatrix}$. With $a = -[k_1\ k_2]\xi$:

$$\det(sI - A_2 + B_2K_2) = s^2 + k_2 s + k_1 = (s+a)(s+b) \;\Rightarrow\; k_1 = ab,\quad k_2 = a + b$$

```matlab
pXY=[0.70 0.70]; pD=[1.00 1.00]; pA=[6.00 6.00];     % pole magnitudes (poles are -p)
kXY=prod(pXY); dXY=sum(pXY);                          % 0.49 s^-2, 1.40 s^-1
kD =prod(pD);  dD =sum(pD);                           % 1.00 s^-2, 2.00 s^-1
kA =prod(pA);  dA =sum(pA);                           % 36   s^-2, 12   s^-1
```

| Channel | Poles | k₁ (s⁻²) | k₂ (s⁻¹) | Lab 4 equivalent |
| :--- | :--- | ---: | ---: | :--- |
| North, East | −0.70, −0.70 | `kXY` = 0.49 | `dXY` = 1.40 | $\omega_{XY}^2$, $2\zeta\omega_{XY}$ |
| Down | −1.00, −1.00 | `kD` = 1.00 | `dD` = 2.00 | $\omega_D^2$, $2\zeta\omega_D$ |
| Roll, pitch, yaw | −6.00, −6.00 | `kA` = 36 | `dA` = 12 | $\omega_{att}^2$, $2\zeta\omega_{att}$ |

**This is the PD equivalence in one line:** a repeated pole at $-\omega_n$ is $s^2 + 2\omega_n s + \omega_n^2$, which is the PD's characteristic polynomial with $\zeta = 1$. Same polynomial → same gains.

### These gains are for an acceleration input, not thrust or moment

- **Attitude:** the channel input is angular acceleration. The moment is $M = J\,\alpha$, so multiply by $J_x, J_y, J_z$.
- **Down:** the channel input is $a_D$. From $\dot w = -\delta T/m$, $\delta T = -m_{nom} a_D$. That is the **mass** and the **sign flip**.
- **Horizontal:** the channel input $a_N, a_E$ is not an actuator at all. It becomes a **tilt command** ($\theta_{ref} = -a_N/g$, $\phi_{ref} = a_E/g$), which the attitude loop then tracks.

---

## 5. Step 4: Full K and stability [P5 §4]

### Derivation of every entry (zero reference, yaw 0, $\delta U = -K\delta X$)

| Row | Controller at hover | Expanded | K entries |
| :--- | :--- | :--- | :--- |
| 1: δT | $\delta T = -m_{nom}a_D$, $a_D = -k_D D - d_D w$ | $\delta T = m_{nom}(k_D D + d_D w)$ | `K(1,[3 6]) = -m_nom*[kD dD]` |
| 2: Mx | $M_x = J_x(k_A(\phi_{ref}-\phi) - d_A p)$, $\phi_{ref} = a_E/g = (-k_{XY}E - d_{XY}v)/g$ | $M_x = -J_x\!\left(\tfrac{k_Ak_{XY}}{g}E + \tfrac{k_Ad_{XY}}{g}v + k_A\phi + d_A p\right)$ | `K(2,[2 5 7 10]) = Jx*[kA*kXY/g kA*dXY/g kA dA]` |
| 3: My | $M_y = J_y(k_A(\theta_{ref}-\theta) - d_A q)$, $\theta_{ref} = -a_N/g = (k_{XY}N + d_{XY}u)/g$ | $M_y = -J_y\!\left(-\tfrac{k_Ak_{XY}}{g}N - \tfrac{k_Ad_{XY}}{g}u + k_A\theta + d_A q\right)$ | `K(3,[1 4 8 11]) = Jy*[-kA*kXY/g -kA*dXY/g kA dA]` |
| 4: Mz | $M_z = J_z(k_A(0-\psi) - d_A r)$ | | `K(4,[9 12]) = Jz*[kA dA]` |

**Why the signs differ between rows 2 and 3:** going East needs roll **right** (+φ), so a +E error pushes φ_ref the same way as the φ feedback → same sign. Going North needs pitch **nose down** (−θ), so the N terms have the **opposite** sign to the θ feedback. Row 1 is negative because $+T$ pushes **up**, which is $-D$.

### Numbers

```
          N        E        D        u        v        w       phi     theta     psi       p        q        r
dT  [    0        0     -2.5050      0        0     -5.0100     0        0        0        0        0        0   ]
Mx  [    0     0.0701      0        0     0.2001      0      1.4025     0        0     0.4675      0        0   ]
My  [ -0.0701     0        0     -0.2001     0        0        0      1.4025     0        0     0.4675      0   ]
Mz  [    0        0        0        0        0        0        0        0     2.3375      0        0     0.7792 ]
```

Units: N/m, N/(m/s) in row 1; N m/m, N m/(m/s), N m/rad, N m/(rad/s) in rows 2–4.

### Closed-loop poles

| Subsystem | Poles of $A_{hover} - B_{hover}K$ |
| :--- | :--- |
| Down (2 states) | −1.00, −1.00 (exactly as designed) |
| Yaw (2 states) | −6.00, −6.00 (exactly as designed) |
| North–pitch (4 states) | **−8.398, −1.551 ± 1.340j, −0.500** |
| East–roll (4 states) | same four (Jx = Jy, and the chain is symmetric) |

All 12 have negative real parts → **locally asymptotically stable**.

### Why the horizontal poles aren't −0.7, −0.7, −6, −6

The channel design assumed the attitude reaches its command **instantly** ($\theta = \theta_{ref}$). In the full model the attitude loop sits inside the position loop. Eliminating θ from $\ddot N = -g\theta$ and $\ddot\theta + d_A\dot\theta + k_A\theta = k_A\theta_{ref}$ gives

$$s^4 + d_A s^3 + k_A s^2 + k_A d_{XY} s + k_A k_{XY} = s^4 + 12s^3 + 36s^2 + 50.4s + 17.64$$

(confirmed with `poly` on the 4×4 block). The ideal product $(s^2 + 1.4s + 0.49)(s^2 + 12s + 36)$ has extra cross terms ($d_{XY}d_A$, $k_{XY}d_A$, …) that the cascade doesn't produce. So the poles move: the dominant one is at **−0.50**, slower than the designed −0.70. The separation (6 vs 0.7, about 8.6×) keeps it stable and close, but not identical. **This is the [P5 §4] point:** channel poles are a design target, and `eig(A − BK)` is the actual check.

---

## 6. Step 5: The SF controller in Simulink [P5 §5]

### Rewiring (done in this folder, repeatable by hand)

1. Open `Practical4_Tracking.slx` → **Save As** `Practical5_StateFeedback.slx`.
2. **Delete** the two lines into PositionPD ports 10 (`zeta`) and 11 (`tiltMax`), **before** editing the code. Otherwise the shrinking port list reconnects `zeta` to the `tiltMax` input.
3. Paste the new code (below) into both MATLAB Function blocks. Rename them `PositionSF` and `AttitudeSF`.
4. Re-point the Constants and connect `tiltMax` to PositionSF port 10:

| Old Constant | New name | New value | Into |
| :--- | :--- | :--- | :--- |
| `Constant18` (`wnXY`) | `kp_pos` | `[kXY; kXY; kD]` | PositionSF port 8 `kp` |
| `Constant16` (`wnD`) | `kd_pos` | `[dXY; dXY; dD]` | PositionSF port 9 `kd` |
| `Constant17` (`tiltMax`) | unchanged | `tiltMax` | PositionSF port 10 (**re-drawn**) |
| `Constant10` (`wnAtt`) | `kA` | `kA` | AttitudeSF port 5 |
| `Constant6` (`zeta`) | `dA` | `dA` | AttitudeSF port 6 (its PositionSF branch is gone) |

5. Check that no Constant in the model still reads `wnXY`, `wnD`, `wnAtt` or `zeta`. Otherwise the model ignores your design [P5 §5: "calculating K alone does not change the controller"].

### `PositionSF`

```matlab
function [Tcmd, attDes] = PositionSF(pRef, vRef, aRef, yawRef, X, m_nom, g, kp, kd, tiltMax)
% Practical 5 state-feedback position channel. kp=[kXY;kXY;kD], kd=[dXY;dXY;dD]
phi = X(7); theta = X(8); psi = X(9);
p   = X(1:3);                         % [pN; pE; pD]

% Body velocity -> NED velocity (same R as the plant)
Rx = [1 0 0; 0 cos(phi) -sin(phi); 0 sin(phi) cos(phi)];
Ry = [cos(theta) 0 sin(theta); 0 1 0; -sin(theta) 0 cos(theta)];
Rz = [cos(psi) -sin(psi) 0; sin(psi) cos(psi) 0; 0 0 1];
vNED = (Rz*Ry*Rx) * X(4:6);

% --- Channel state feedback + feedforward [P5 5] ---
aCmd = aRef + kp.*(pRef - p) + kd.*(vRef - vNED);

% --- Vertical: same limit, tilt compensation and guard as Practical 4 ---
aD   = min(0.5*g, max(-0.5*g, aCmd(3)));
den  = max(cos(phi)*cos(theta), 0.5);
Tcmd = m_nom*(g - aD)/den;

% --- Horizontal: rotate N/E command by CURRENT yaw (heading-aware) ---
aForward =  cos(psi)*aCmd(1) + sin(psi)*aCmd(2);
aRight   = -sin(psi)*aCmd(1) + cos(psi)*aCmd(2);
phiRef   = min(tiltMax, max(-tiltMax,  aRight/g));
thetaRef = min(tiltMax, max(-tiltMax, -aForward/g));

attDes = [phiRef; thetaRef; yawRef];
end
```

### `AttitudeSF`

```matlab
function M = AttitudeSF(attDes, yawRateRef, X, Jdiag, kA, dA)
% Practical 5 attitude channel: angular-accel command x inertia = moment
phi = X(7); theta = X(8);
rates = X(10:12);    % body rates [p; q; r]

% Yaw-rate feedforward in body axes (psi-dot column of the Euler-rate map)
wf = [-sin(theta); sin(phi)*cos(theta); cos(phi)*cos(theta)] * yawRateRef;

err = attDes - X(7:9);
err(3) = atan2(sin(err(3)), cos(err(3)));   % wrap only the yaw ERROR

M = Jdiag(:) .* (kA*err - dA*(rates - wf));
end
```

### What the implementation adds to K ("restore equilibrium/feedforward, account for heading")

`K` is only the **regulator** around one operating point (hover, yaw 0, zero reference). The full controller is `K` plus three things:

| Term | In the code | Why K alone lacks it |
| :--- | :--- | :--- |
| **Equilibrium input** | `m_nom*g` inside `Tcmd`, i.e. $T = T_0 + \delta T$ | K produces only the **perturbation** δT. Without $T_0$ the aircraft falls |
| **Feedforward** | `aRef`, `vRef`, `yawRateRef` (`wf`) | K regulates to a **fixed** point. A moving path needs the reference motion added, otherwise it lags (Lab 4 §4) |
| **Heading** | rotate `aCmd` by the **current** ψ before making φ_ref, θ_ref | K's N→pitch, E→roll pattern is only right at ψ = 0 (see below) |
| **Nonlinear restoration** | `1/(cosφ cosθ)` thrust compensation, ±0.5g, ±20° limits, wrapped yaw error | outside the linear model entirely |

**Heading matters, numerically** (`local_model_checks`): linearise at heading ψ₀ (which rotates `[u;v]` into N/E), but keep the yaw-0 `K`:

| ψ₀ | 0° | 45° | 90° | 135° | 180° |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Largest real pole | −0.500 | −0.206 | **+0.075** | **+0.234** | **+0.286** |

From 90° onwards a fixed `K` is **unstable**. At ψ = 180° "pitch nose-down" moves the aircraft **South**, so a North error drives it the wrong way. Cases A and B fly at ψ = π … 13π, so a fixed `K` would diverge immediately. Rotating `aCmd` by ψ is a `K(ψ)` that is re-derived at every heading. It is the yaw-0 design, applied in the heading frame.

### Checkpoint answer: does this reproduce the Practical 4 PD law? [P5 §5]

**Yes, exactly.** Line by line:

| | Lab 4 PD | Lab 5 SF | Equal because |
| :--- | :--- | :--- | :--- |
| Position P gain | `wnXY^2`, `wnD^2` | `kXY = 0.7·0.7`, `kD = 1·1` | repeated pole $-\omega_n$ ⇒ $k_1 = \omega_n^2$ |
| Position D gain | `2*zeta*wnXY` | `dXY = 0.7 + 0.7` | $k_2 = 2\omega_n = 2\zeta\omega_n$ with ζ = 1 |
| Attitude | `wnAtt^2*e − 2*zeta*wnAtt*(rates−wf)` | `kA*err − dA*(rates−wf)` | 36 and 12 both ways |
| Everything else | — | identical code | |

- Both are **state feedback**: a PD on (position, velocity) **is** $-[k_1\ k_2]\xi$ on the channel state. The PD was a state-feedback design all along. Lab 4 chose it by $(\omega_n, \zeta)$, Lab 5 by pole locations. With ζ = 1 these are the same thing.
- Even the floating point matches: `0.7*0.7 == 0.7^2` and `0.7+0.7 == 2*1*0.7` in IEEE double. That is why the runs are bitwise identical, not merely close.

---

## 7. Step 6a: Small-command checks [P5 §6]

`practical5_checks.m` does these on a **temporary copy** (`p5_check_tmp.slx`, deleted afterwards). In the copy, `Clock` and `caseId` are removed and an 11-element Constant `rTest` feeds `Reference`, which now just splits `rc` into its pieces. `ref_log` still taps `r`. The saved model is never modified. Settings: ode4, 0.005 s, 10 s, `Omega0` = hover.

> By hand (as the PDF says): disconnect `Reference`, add an 11-element Constant, wire it to the same controller inputs and `ref_log`, click Run, then reconnect `Reference` and save. The script does the same without the risk of saving a broken model.

| Check | `rTest` | X0 | Result | Expected |
| :--- | :--- | :--- | :--- | :--- |
| 1 small climb | D = −0.2 | 0 | **D(10 s) = −0.1999 m** | → −0.2 ✔ |
| 2 North, yaw 0 | N = 0.2 | 0 | **θ_des(0) = −0.00999 rad**, φ_des = 0; N(10 s) = 0.1979 m | negative desired pitch ✔ |
| 3 North, yaw π/2 | N = 0.2, ψ_ref = π/2 | ψ = π/2 | **φ_des(0) = −0.00999 rad**, θ_des ≈ 0 | negative desired roll ✔ |

- **Numbers by hand:** $a_N = k_{XY}\cdot 0.2 = 0.098$ m/s², so $|\text{tilt}| = 0.098/9.81 = 0.00999$ rad. At ψ = π/2 the nose points East, so North is to the **left**: $a_{right} = -\sin\psi\,a_N = -0.098$ → roll **left** (negative).
- **The linear model predicts these exactly:** $X(10) = x_r + e^{(A-BK)10}(X_0 - x_r)$ gives D = −0.1999 m and N = 0.19793 m. The nonlinear sim matches to all printed digits. N lags even the designed double pole at −0.7 (which would give 0.1985 m at 10 s), because the real dominant pole is at −0.50 (§5).

---

## 8. Run the 5 coursework runs

`practical5_run.m` (supplied, untouched) calls `practical4_setup` and then `practical5_linearise`. It applies the scenario, sets `X0` from `r(0)` and `Omega0`, asserts `lagEnabled == 0`, runs ode4 at 0.005 s, and saves to `results/SF_case<c>_<scenario>/`. Each folder also gets `state_feedback_design.mat`.

`run_practical5_all` does all five the same way as `run_practical4_all`: it edits only the `caseId`, `scenario` and `runTag` lines of a temporary copy.

| # | SF folder | Matched PD folder | caseId | scenario |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `SF_case1_nominal` | `PD_case1_nominal` | 1 | nominal |
| 2 | `SF_case2_nominal` | `PD_case2_nominal` | 2 | nominal |
| 3 | `SF_case3_nominal` | `PD_case3_nominal` | 3 | nominal |
| 4 | `SF_case1_payload` | `PD_case1_payload` | 1 | payload (`m = 1.80 m0`) |
| 5 | `SF_case1_drag` | `PD_case1_drag` | 1 | drag (`c_drag = 0.25`) |

**Matched settings** (identical for each pair, confirmed by identical time grids and states): same plant script, same `m_nom` compensation, ±20°/±0.5g limits, `Omega_max` 800, same reference and `X0`, `Omega0` = nominal hover, ode4 at 0.005 s, logging at 0.02 s, full 190/790/190 s, motor lag off. Callbacks and the model workspace are empty (inherited from Lab 4), so nothing overrides the runner.

---

## 9. Results: PD vs SF

From `compare_pd_sf` → `results/comparison_pd_sf*.csv`. Metrics over the full run, including the final hold, on the 0.02 s grid.

| Run | Controller | Position RMSE (m) | Max position error (m) | Yaw RMSE (rad) | Peak actual speed (rad/s) | Command at limit (%) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| A nominal | PD = SF | 0.002844 | 0.005216 | 3.99e-5 | 570.29 | 0 |
| B nominal | PD = SF | 0.001763 | 0.005216 | 2.52e-5 | 566.11 | 0 |
| C nominal | PD = SF | 0.02209 | 0.04428 | 1.32e-6 | 570.29 | 0 |
| A payload | PD = SF | 1.948 | 1.994 | 3.99e-5 | 629.25 | 0 |
| A drag | PD = SF | 0.2714 | 0.4848 | 3.81e-5 | 576.31 | 0 |

**Case B by phase** (PD = SF in every cell):

| Phase | Position RMSE (m) | Max position error (m) | Yaw RMSE (rad) | Peak speed (rad/s) | At limit (%) |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Helix [0, 630) | 0.001042 | 0.004681 | 1.79e-5 | 566.11 | 0 |
| Radial [630, 660) | 0.002598 | 0.003934 | 1.7e-8 | 565.69 | 0 |
| Circle [660, 780) | 0.003598 | 0.005216 | 5.02e-5 | 565.80 | 0 |
| Hold [780, 790] | 0.001390 | 0.003245 | 2.4e-7 | 565.69 | 0 |

**Samplewise check** (`comparison_pd_sf_samplewise.csv`): for all five pairs, the maximum difference in position, **any** of the 12 states, thrust/moments, and rotor speeds is **exactly 0**. The two models produce the same numbers at every sample.

> Side effect: since `Practical4_Tracking.slx` was regrouped (motor stage in a subsystem) **after** the PD runs were saved, this also proves the regrouping changed nothing.

---

## 10. What the comparison shows

### Nominal A–C: equivalent, so identical

Same gains, same feedforward, same limits → same trajectory. No trade-off to discuss and **no retuning was done**, so the baseline is the only result. The Lab 4 explanations carry over unchanged: mm-level errors come from the attitude loop's ~0.33 s lag in realising the tilt feedforward. Case C is the largest (44 mm), right after corners, where the demanded tilt changes fastest.

### Payload: same 1.962 m sag, and why SF can't fix it either

- The design model is built at `m_nom`, and the controller keeps `m_nom` [P5 §1, §5]. The plant is 20 % heavier, so it needs 4.92 N more thrust than $T_0$ provides.
- With $\delta U = -K\delta X$ the only way to get a constant extra $\delta T$ is a constant state error: $\delta T = m_{nom}k_D\,\delta D$ ⇒ $\delta D = (m - m_{nom})g/(m_{nom}k_D) = 1.962$ m. That is the same equation as Lab 4 (d).
- Pole placement on a model **without** the disturbance cannot reject it. It needs **integral action** (augment the state with $\int e_D$, which adds a 13th state) or a mass estimate. [P5 §5] says these are not required.

### Drag: same velocity-dependent lag

`c_drag = 0` at the linearisation point, so the model has no drag term. The lag ≈ (drag deceleration)/k₁ is identical to Lab 4: 0.31 m on the climb and 0.48 m on the lap. It vanishes in the hold.

### How "local" were these runs? (`local_model_checks`)

| SF run | Max roll (°) | Max pitch (°) | Max tilt (°) | Max $\lvert T - T_0\rvert$ (N) | Max body rate (rad/s) |
| :--- | ---: | ---: | ---: | ---: | ---: |
| A nominal | 0.37 | 1.41 | 1.41 | 0.40 | 0.098 |
| B nominal | 0.38 | 1.41 | 1.41 | 0.027 | 0.098 |
| C nominal | 1.88 | 1.88 | 1.88 | 0.40 | 0.013 |
| A payload | 0.37 | 1.41 | 1.41 | 5.83 | 0.098 |
| A drag | 1.52 | 1.37 | 2.01 | 0.93 | 0.098 |

- Tilt never exceeds **2°** ($\sin\theta \approx \theta$ to 0.02 %), body rates stay below 0.1 rad/s, and nothing comes near the 20° tilt limit, the 0.5 cos guard, or rotor saturation (0 % at limit). So these paths stay well inside the region where the hover model is accurate.
- **Where the local model would fail:** aggressive paths (large tilt, so $g\theta$ ≠ $g\sin\theta$ and the Euler-rate map ≠ I); saturation (the tilt or rotor limits make the loop nonlinear, and `eig(A−BK)` says nothing about that); large $\omega$ (the dropped $\omega\times v$ and $\omega\times J\omega$ terms); a fixed K at a different heading (unstable, §6); and anything not in the model at all (payload, drag, motor lag).

---

## 11. Submission checklist (CW Task 3)

- [ ] `Practical5_StateFeedback.slx` (the Lab 4 model is kept unchanged)
- [ ] `practical5_linearise.m` (completed, error line removed), `practical5_run.m`, plus the Lab 4 scripts it calls
- [ ] `results/hover_design.mat`
- [ ] `results/SF_case{1,2,3}_nominal`, `SF_case1_{payload,drag}`, each with `run.mat`, `summary.csv`, `tracking_plots.png`, `path.png`, `settings.mat`, `state_feedback_design.mat`
- [ ] Equilibrium, state order, inputs/outputs, A B C D with dimensions and units (§2)
- [ ] Ranks, singular values, `tolC`/`tolO`, what full rank means (§3)
- [ ] Channel models and six gains (§4); full K, derivation of its signs, closed-loop poles (§5)
- [ ] Complete controller: equilibrium + feedforward + heading + nonlinear limits; equivalence to PD (§6)
- [ ] Small-command check evidence (§7)
- [ ] Matched PD vs SF table with units, Case B phases (§9)
- [ ] Payload/drag explanation and local-model limits (§10)

---

## 12. Troubleshooting

| Symptom | Likely cause |
| :--- | :--- |
| "Complete practical5_linearise.m …" | Template still in the folder, or error line not removed |
| `Unrecognized function or variable 'Jdiag'` | Ran `practical5_linearise` without `practical4_setup` first |
| `Invalid setting … Constant5 (m)` | A script overwrote `m` (the plant mass). Don't reuse `m` as a variable name |
| Allocation error or nonsense rotor speeds | Something overwrote the allocation matrix `A`. The state matrix must be `Ahover` [P5 Prep 4] |
| SF run differs from PD although gains are equal | A Constant still reads `wnXY`/`zeta`, or `tiltMax` was reconnected to the wrong port after the signature changed |
| Aircraft diverges in Case A/B but not in Case C | Heading rotation removed (fixed K at ψ = π is unstable, §6) |
| `Task 3 baseline tests must have motor lag disabled` | `lagEnabled` is set to 1 somewhere, or the scenario is `motor` |
| "Results already exist" | Intended: change `runTag` (e.g. `'retuned'`) and keep the baseline |
