# Practical 4 Guide: Trajectory Tracking and Robustness

This guide covers `EEEE4138 Practical 4 Guided Laboratory.pdf` (cited as **[P4 §n]**). It builds `Practical4_Tracking.slx` from your Lab 3 model, with `student_id = 19` (X configuration).
**Lab 4 is CW Task 2.** The six baseline runs plus the `fine` motor run in [§9](#9-run-and-save-the-7-runs) are the Task 2 evidence.

> **Same style as Lab 3:** each step shows the finished code or block settings, what it does, and why. The model in this folder is already built this way. A copy from before Lab 4 is in `_backup/Practical4_Tracking_before_lab4.slx`, so you can rebuild it by hand with this guide.
>
> **Viewing the diagrams:** they are written in mermaid. In VS Code, install **"Markdown Preview Mermaid Support"**, then press `Ctrl+Shift+V`.

---

## 0. What is reused vs new

You don't rebuild the plant or the allocation. Lab 4 changes **three things** [P4 §2, §4, §5]:

1. **A moving reference.** An 11-element `r` (position, velocity, acceleration, yaw, yaw rate) replaces Lab 3's step `pRef`/`eRef`.
2. **Feedforward in both PD blocks.** A PD that only sees position error always lags a moving target.
3. **A motor lag stage** between Saturation and RotorLoads, with a Switch to bypass it.

```mermaid
flowchart LR
    classDef reused fill:#e5e7eb,stroke:#6b7280,color:#111
    classDef changed fill:#dbeafe,stroke:#2563eb,color:#111
    classDef new fill:#fee2e2,stroke:#dc2626,color:#111

    CLK["Clock"]:::reused --> REF["Reference<br/>calls practical4_reference"]:::changed
    CID["caseId"]:::new --> REF
    REF -->|"pRef, vRef, aRef, yawRef"| POS["PositionPD<br/>+ feedforward"]:::changed
    REF -->|"yawRateRef"| ATT["AttitudePD<br/>+ yaw-rate feedforward"]:::changed
    POS -->|"attDes"| ATT
    POS -->|"Tcmd"| MUX["Mux"]:::reused
    ATT -->|"M"| MUX
    MUX --> AL["Allocation"]:::reused --> SAT["Saturation<br/>0..Omega_max"]:::reused
    SAT -->|"OmegaCmd (clipped)"| MOT["Motor stage<br/>lag + Switch bypass"]:::new
    MOT -->|"Omega"| PLANT["RotorLoads → StateDerivative<br/>→ Integrator (X0)"]:::reused
    PLANT -->|"X"| POS
    PLANT -->|"X"| ATT
```

| Status | Blocks |
| :--- | :--- |
| ⬜ **Untouched** | `Mux`, `Allocation`, `Saturation`, `RotorLoads`, `State Derivative`, `Integrator` (X0), every plant Constant. The plant mass Constant is `m`; the controller's is `m_nom`. |
| 🟦 **Code changed** | `Reference`, `PositionPD`, `AttitudePD` |
| 🟥 **New** | `caseId` Constant, `MotorSum`, `inv_tau_m` Gain, `MotorIntegrator`, `lagEnabled` Constant, `LagSwitch`, the `Omega_cmd_log` To Workspace block |
| 🗑 **Deleted** | the `p0`, `p1`, `e0`, `e1` Constants and the `mode` Constant. Lab 4 is always position control. |
| 🔧 **Settings changed** | every To Workspace block (0.02 s, unlimited); `cmd_log` renamed `load_log`; `Omega_log` now taps the Switch output |

**Not changed** [P4 §1, §5]: plant, allocation, parameters, gains (`wnXY = 0.70`, `wnD = 1.00`, `wnAtt = 6.00`, `zeta = 1`), and `Omega_max = 800`. Only the payload test changes the plant mass `m`.

---

## 1. Quick Start

1. Files in this folder:
   - Yours, copied from Lab 3: `practical2_parameters.m`, `practical3_setup.m`.
   - Supplied, copied from `Student_Support/`: `practical4_setup.m`, `practical4_run.m`, `quintic_timing.m`, `check_practical4_reference.m`, `plot_practical4_reference.m`, `save_practical45.m`, `lab_metrics.m`, `lab_plot.m`.
   - Written by you or me: `practical4_reference.m` (Step 1) and `run_practical4_all.m` (it runs all 7 runs).
2. The model is `Practical4_Tracking.slx`, a Save As copy of `Practical3_Cascaded_PD.slx`. The Lab 3 file is not touched.
3. The order is the same as the PDF: **reference + checker → model → runs → analysis**.

### Key numbers (`student_id = 19`)

| Quantity | Value |
| :--- | :--- |
| `m0`, `l` | 1.67 kg, 0.27 m |
| `m_nom = 1.50 m0` | 2.505 kg (controller always uses this) |
| Payload plant mass `1.80 m0` | 3.006 kg (+20 %) |
| `Omega0` = hover speed at `m_nom` | 565.685 rad/s |
| Hover speed needed with payload | 619.68 rad/s (still below 800) |
| `tau_m` | 0.020 s |

---

## 2. Step 1: Reference generator `practical4_reference.m`

### What it must return [P4 §2]

| `r` | Meaning | Units |
| :--- | :--- | :--- |
| 1–3 | desired N, E, D | m |
| 4–6 | desired NED velocity | m/s |
| 7–9 | desired NED acceleration | m/s² |
| 10 | desired yaw, **unwrapped** (keeps counting past π) | rad |
| 11 | desired yaw rate | rad/s |

### The two building blocks

**Quintic timing** (`quintic_timing.m`, supplied). With $s = \text{clamp}((t-t_0)/D, 0, 1)$:

$$S = 10s^3 - 15s^4 + 6s^5,\quad \dot S = \frac{30s^2-60s^3+30s^4}{D},\quad \ddot S = \frac{60s-180s^2+120s^3}{D^2}$$

- $\dot S$ and $\ddot S$ are **already per second**: the $1/D$ is the chain rule $ds/dt = 1/D$. Don't divide by D again.
- Because of the clamp, $S = 0$ before the window and $S = 1$ after it, with zero derivatives. **A segment holds its endpoint at rest outside its window.** That gives every final hold for free.

**Two shapes** use it:

| Shape | Position | Velocity | Acceleration |
| :--- | :--- | :--- | :--- |
| Straight a → b | $a + (b-a)S$ | $(b-a)\dot S$ | $(b-a)\ddot S$ |
| Circle, radius R, angle α(t) | $R\cos\alpha,\ R\sin\alpha$ | $-R\sin\alpha\,\dot\alpha,\ R\cos\alpha\,\dot\alpha$ | $\underbrace{-R\cos\alpha\,\dot\alpha^2}_{\text{centripetal}}\underbrace{-R\sin\alpha\,\ddot\alpha}_{\text{tangential}},\ \ \underbrace{-R\sin\alpha\,\dot\alpha^2}_{\text{centripetal}} + \underbrace{R\cos\alpha\,\ddot\alpha}_{\text{tangential}}$ |

### The three cases [P4 §2–3]

| Case | Sequence | Yaw | Stop |
| :--- | :--- | :--- | :--- |
| **A circle** | Start (25, 0, h=0). Climb to h=100 in 60 s. One R=25 lap 60–180 s, α = 2πS. Hold 10 s | climb: π. Lap: π + α (π → 3π) | 190 s |
| **B helix** | Start (20, 0, 0). 5-turn R=20 helix to h=100 by 630 s. Radial step R 20 → 25 in 630–660 s. One R=25 lap 660–780 s. Hold 10 s | π + α; 11π during the step; ends 13π | 790 s |
| **C square** | Start (0,0,0). Climb to h=100 in 60 s. Four 50 m sides, 30 s each, stopping at each corner. Hold 10 s | 0 | 190 s |

### Case B's height law

The climb speed $v_h$ ramps 0 → $v_c = 1/6$ m/s over 0–30 s, holds, then ramps back to 0 over 600–630 s. $I(s) = 2.5s^4 - 3s^5 + s^6 = \int_0^s S$.

| Interval | $h$ | $v_h$ | $a_h$ |
| :--- | :--- | :--- | :--- |
| 0–30 s, $s = t/30$ | $30v_c I(s)$ | $v_c S$ | $v_c \dot S$ |
| 30–600 s | $2.5 + v_c(t-30)$ | $v_c$ | 0 |
| 600–630 s, $s = (t-600)/30$ | $97.5 + 30v_c(s - I(s))$ | $v_c(1-S)$ | $-v_c\dot S$ |

The helix angle is **tied to height**: $\alpha = 2\pi h/20$ (one turn per 20 m), so $\dot\alpha = 2\pi v_h/20$ and $\ddot\alpha = 2\pi a_h/20$. In NED, $p_D = -h$, $V_D = -v_h$, $A_D = -a_h$.

### The code

One function, one `if` per case, one `if` per time window. Every branch fills `p, v, a, yaw, yawRate`, and the last line stacks them, so every path returns a full 11×1 `r`.

```matlab
function r=practical4_reference(t,caseId)
% r=[N;E;D;VN;VE;VD;AN;AE;AD;yaw_unwrapped;yaw_rate].
p=zeros(3,1); v=zeros(3,1); a=zeros(3,1); yaw=0; yawRate=0;

if caseId==1
    % ---------- Case A: circle, R = 25, centred on the origin ----------
    R=25;
    if t<60
        % Climb at (N,E)=(25,0) from h=0 to h=100 in 60 s, facing the centre
        [p,v,a]=segment([R;0;0],[R;0;-100],t,0,60);
        yaw=pi; yawRate=0;
    else
        % One lap: alpha goes 0 -> 2*pi with quintic timing over 120 s
        [S,Sd,Sdd]=quintic_timing(t,60,120);
        al=2*pi*S; ald=2*pi*Sd; aldd=2*pi*Sdd;
        [p,v,a]=circlePoint(R,al,ald,aldd,-100,0,0);
        yaw=pi+al; yawRate=ald;            % pi+alpha points at the centre
    end

elseif caseId==2
    % ---------- Case B: helix -> radial transfer -> circle ----------
    if t<630
        % Five-turn helix, R = 20. The angle is tied to height: one turn per 20 m
        [h,vh,ah]=helixHeight(t);
        al=2*pi*h/20; ald=2*pi*vh/20; aldd=2*pi*ah/20;
        [p,v,a]=circlePoint(20,al,ald,aldd,-h,-vh,-ah);   % NED: D = -h
        yaw=pi+al; yawRate=ald;
    elseif t<660
        % Radial transfer: straight out from R = 20 to R = 25, still facing the centre
        [p,v,a]=segment([20;0;-100],[25;0;-100],t,630,30);
        yaw=11*pi; yawRate=0;
    else
        % One more lap at R = 25, continuing from alpha = 10*pi (yaw 11*pi -> 13*pi)
        [S,Sd,Sdd]=quintic_timing(t,660,120);
        al=10*pi+2*pi*S; ald=2*pi*Sd; aldd=2*pi*Sdd;
        [p,v,a]=circlePoint(25,al,ald,aldd,-100,0,0);
        yaw=pi+al; yawRate=ald;
    end

else
    % ---------- Case C: square, side 50 m at h = 100 ----------
    corners=[0 0; 50 0; 50 50; 0 50; 0 0];
    if t<60
        [p,v,a]=segment([0;0;0],[0;0;-100],t,0,60);
    else
        % Sides k=1..4, each 30 s, starting at t0 = 60, 90, 120, 150
        k=min(4,floor((t-60)/30)+1);
        t0=60+30*(k-1);
        A=[corners(k,:)';-100]; B=[corners(k+1,:)';-100];
        [p,v,a]=segment(A,B,t,t0,30);
    end
    yaw=0; yawRate=0;                       % always facing North
end

r=[p;v;a;yaw;yawRate];
end

function [p,v,a]=segment(A,B,t,t0,D)
% Straight line A -> B with quintic timing: rest-to-rest
[S,Sd,Sdd]=quintic_timing(t,t0,D);
p=A+(B-A)*S;  v=(B-A)*Sd;  a=(B-A)*Sdd;
end

function [h,vh,ah]=helixHeight(t)
% Case B height law. quintic_timing's Sdot is already S'(s)/30.
vc=1/6;
if t<30
    [S,Sd]=quintic_timing(t,0,30); s=min(1,max(0,t/30));
    h=vc*30*Iint(s); vh=vc*S; ah=vc*Sd;
elseif t<600
    h=2.5+vc*(t-30); vh=vc; ah=0;
else
    [S,Sd]=quintic_timing(t,600,30); s=min(1,max(0,(t-600)/30));
    h=97.5+vc*30*(s-Iint(s)); vh=vc*(1-S); ah=-vc*Sd;
end
end

function I=Iint(s)
I=2.5*s^4-3*s^5+s^6;          % integral of S from 0 to s
end

function [p,v,a]=circlePoint(R,al,ald,aldd,pD,vD,aD)
% Point on a circle at angle al, plus NED derivatives.
% Accel = centripetal (ald^2 terms) + tangential (aldd terms).
c=cos(al); s=sin(al);
p=[ R*c;            R*s;            pD];
v=[-R*s*ald;        R*c*ald;        vD];
a=[-R*c*ald^2-R*s*aldd; -R*s*ald^2+R*c*aldd; aD];
end
```

**Why the circle's vertical slots are inputs (`pD, vD, aD`):** Case A and the final lap of B are flat (−100, 0, 0). The helix climbs while it turns, so it passes (−h, −v_h, −a_h). One function covers both.

**Why yaw = π + α faces the centre:** at α = 0 the aircraft is at (R, 0), due North of the centre. The centre is due South, which is yaw = π. As α grows, the aircraft and the "inward" direction rotate together.

### ✅ Check

```matlab
check_practical4_reference
plot_practical4_reference(1); plot_practical4_reference(2); plot_practical4_reference(3)
```

Result: **"Reference checks passed at the sampled times."** The plots are saved as `results/reference_case{1,2,3}.png`. Inspect them by eye: the checker only samples some instants.

| What to see | Case |
| :--- | :--- |
| D climbs 0 → −100 by 60 s, then N/E trace one smooth cos/sin lap; yaw π → 3π | A |
| 5 N/E oscillations at ±20 while D drops linearly; at 630–660 s N steps 20 → 25; then one ±25 lap; yaw π → 13π (≈ 40.8 rad) | B |
| N, then E, then N, then E move in turn; velocity returns to 0 at every corner | C |

### Checkpoint answers [P4 §3]

- **h at 30 / 600 / 630 s = 2.5 / 97.5 / 100 m** (confirmed numerically).
  - 0–30: $30 v_c I(1) = 30 \cdot \tfrac16 \cdot 0.5 = 2.5$.
  - 30–600: $2.5 + \tfrac16 \cdot 570 = 97.5$.
  - 600–630: $97.5 + 5(1 - 0.5) = 100$.
- **Why not $v_c \times 630 = 105$ m:** during each 30 s ramp the speed is not $v_c$. Its average is $v_c \cdot I(1) = v_c/2$ (because $\int_0^1 S\,ds = 0.5$). Each ramp covers 2.5 m instead of 5 m. Two ramps lose 5 m, so 105 − 5 = 100.
- **Why +2π changes unwrapped yaw but not direction:** heading is an angle on a circle. ψ and ψ + 2π give the same `cos ψ, sin ψ`, so the same R matrix and the same physical direction. Unwrapped yaw is a **count** that keeps going (π → 13π after 6 turns). It is continuous, so its derivative is the true yaw rate.

---

## 3. Step 2: `Reference` block + `caseId`

| | |
| :--- | :--- |
| **Delete** | the `p0`, `p1`, `e0`, `e1` Constants and their lines |
| **Add** | Constant `caseId` (value `caseId`) → `Reference` input 2 |
| **Inputs** | `t` (Clock), `caseId` |
| **Outputs** | `r` (11×1) → `ref_log` and Scope; `pRef`, `vRef`, `aRef`, `yawRef` → `PositionPD` inputs 1–4; `yawRateRef` → `AttitudePD` input 2 |

```matlab
function [r, pRef, vRef, aRef, yawRef, yawRateRef] = Reference(t, caseId)
% Whole 11x1 reference from the coursework path generator
r = practical4_reference(t, caseId);

% Split r into the pieces the controllers need [P4 §4]
pRef       = r(1:3);    % desired N, E, D position (m)
vRef       = r(4:6);    % desired NED velocity (m/s)
aRef       = r(7:9);    % desired NED acceleration (m/s^2)
yawRef     = r(10);     % unwrapped desired yaw (rad)
yawRateRef = r(11);     % desired yaw rate (rad/s)
end
```

- The PDF says "select r(1:3), r(4:6)…". Doing the selection **inside** the Reference block means no Selector blocks are needed. The full `r` still goes to `ref_log` (11 wide, as §6 requires).
- A MATLAB Function block can call `practical4_reference.m` directly, because the file is in the Current Folder. Simulink compiles it into the block. It must only use code-generation-safe MATLAB, which plain arithmetic and `if` are.

---

## 4. Step 3: `PositionPD` with feedforward

| | |
| :--- | :--- |
| **Inputs (11)** | `pRef, vRef, aRef, yawRef` (Reference), `X` (Integrator), Constants `m_nom, g, wnXY, wnD, zeta, tiltMax` |
| **Outputs** | `Tcmd` → Mux 1; `attDes` → AttitudePD 1, `att_log`, Scope |
| **Removed** | the `mode` input and its Constant |

```matlab
function [Tcmd, attDes] = PositionPD(pRef, vRef, aRef, yawRef, X, m_nom, g, wnXY, wnD, zeta, tiltMax)
phi = X(7); theta = X(8); psi = X(9);
p   = X(1:3);                         % [pN; pE; pD]

% Body velocity -> NED velocity (same R as Lab 2 StateDerivative)
Rx = [1 0 0; 0 cos(phi) -sin(phi); 0 sin(phi) cos(phi)];
Ry = [cos(theta) 0 sin(theta); 0 1 0; -sin(theta) 0 cos(theta)];
Rz = [cos(psi) -sin(psi) 0; sin(psi) cos(psi) 0; 0 0 1];
vNED = (Rz*Ry*Rx) * X(4:6);

% --- Tracking law: feedforward + PD on position AND velocity error [P4 §4] ---
kp = [wnXY^2; wnXY^2; wnD^2];
kd = 2*zeta*[wnXY; wnXY; wnD];
aCmd = aRef + kp.*(pRef - p) + kd.*(vRef - vNED);

% --- Vertical (Down): same limit + tilt compensation as Lab 3 ---
aD   = min(0.5*g, max(-0.5*g, aCmd(3)));
den  = max(cos(phi)*cos(theta), 0.5);           % guard against large tilt
Tcmd = m_nom*(g - aD)/den;

% --- Horizontal: rotate N/E command into heading frame using CURRENT yaw ---
aForward =  cos(psi)*aCmd(1) + sin(psi)*aCmd(2);
aRight   = -sin(psi)*aCmd(1) + cos(psi)*aCmd(2);

phiRef   = min(tiltMax, max(-tiltMax,  aRight/g));
thetaRef = min(tiltMax, max(-tiltMax, -aForward/g));   % nose down to go forward

attDes = [phiRef; thetaRef; yawRef];            % yaw stays unwrapped
end
```

### What changed from Lab 3, line by line

| Lab 3 | Lab 4 | Effect |
| :--- | :--- | :--- |
| `aN = wnXY^2*(pRef(1)-p(1)) - 2*zeta*wnXY*vNED(1)` | `aCmd = aRef + kp.*(pRef-p) + kd.*(vRef-vNED)` | adds **acceleration feedforward** `aRef` and **reference velocity** `vRef` |
| three separate lines (N, E, D) | one vector line, gains stacked as `kp`, `kd` | same maths, shorter |
| `attDes(3) = eRef(3)` (wrapped) | `attDes(3) = yawRef` (unwrapped) | the error is wrapped later, in AttitudePD |
| `mode` switch | gone | always position control |

Everything else is kept, as [P4 §4] requires: the ±0.5g vertical limit, the tilt compensation $T = m_{nom}(g - a_D)/(\cos\phi\cos\theta)$, the 0.5 guard on the denominator, the ±20° tilt limit, the rotation by current ψ, and negative pitch for forward.

### Checkpoint answers [P4 §4]

- **Why `vRef − vNED` and not `−vNED`:** in a steady climb at speed $v_c$, the old D-term $-k_d v$ sees the aircraft moving and **brakes it**, as if the target were stationary. At steady state the P-term has to cancel that brake, which needs a position error: $k_p e = k_d v_c$, so $e = 2\zeta v_c/\omega_n$. For Case B's vertical axis that is $2 \cdot \tfrac16 / 1 = 0.33$ m of permanent lag. With $v_{ref} - v$ the D-term is zero when the speed matches, so there is **no steady lag**.
- **Terms missing with the unchanged Lab 3 controller:** `aRef` (acceleration feedforward), `vRef` (velocity reference in the D-term), and `yawRateRef` (yaw-rate feedforward in AttitudePD). With all three missing, the controller only reacts once an error has already appeared.

---

## 5. Step 4: `AttitudePD` with yaw-rate feedforward

| | |
| :--- | :--- |
| **Inputs (6)** | `attDes` (PositionPD), **`yawRateRef` (Reference, new)**, `X`, Constants `Jdiag, wnAtt, zeta` |
| **Output** | `M` → Mux 2 |

```matlab
function M = AttitudePD(attDes, yawRateRef, X, Jdiag, wnAtt, zeta)
phi = X(7); theta = X(8);
rates = X(10:12);    % body rates [p; q; r]

% Body rates that yawing at yawRateRef would produce (psi-dot column of the
% Euler-rate -> body-rate map). Desired roll/pitch rates stay zero.
wf = [-sin(theta); sin(phi)*cos(theta); cos(phi)*cos(theta)] * yawRateRef;

e = attDes - X(7:9);
e(3) = atan2(sin(e(3)), cos(e(3)));   % wrap only the ERROR

M = Jdiag(:) .* (wnAtt^2 * e - 2*zeta*wnAtt * (rates - wf));
end
```

- **Why `wf`:** the damping term used to be $-k_d\,\omega$, which fights **any** rotation, including the yaw rotation the path asks for. Now it fights $\omega - \omega_f$, the rotation you **didn't** ask for.
- **Where `wf` comes from:** body rates from Euler rates are $\omega = W(\phi,\theta)\,[\dot\phi; \dot\theta; \dot\psi]$. With $\dot\phi = \dot\theta = 0$ only the third column of $W$ survives: $[-\sin\theta;\ \sin\phi\cos\theta;\ \cos\phi\cos\theta]\,\dot\psi$. Near hover that is ≈ $[0; 0; \dot\psi]$.
- **Unwrapped reference, wrapped error:** `attDes(3)` runs to 13π and the state ψ also integrates continuously. Their difference is wrapped to (−π, π] with `atan2`, so the aircraft always turns the short way.

---

## 6. Step 5: Motor stage (lag + bypass)

$$\tau_m\dot\Omega + \Omega = \Omega_{cmd},\qquad \text{i.e.}\quad \dot\Omega = (\Omega_{cmd} - \Omega)/\tau_m,\quad \tau_m = 0.020\text{ s}$$

The plant first moves 700 px right to make room. Then add, between `Saturation` and `RotorLoads`:

```mermaid
flowchart LR
    classDef reused fill:#e5e7eb,stroke:#6b7280,color:#111
    classDef new fill:#fee2e2,stroke:#dc2626,color:#111
    classDef log fill:#dcfce7,stroke:#16a34a,color:#111

    SAT["Saturation"]:::reused -->|"OmegaCmd"| SUM(("MotorSum<br/>+ −")):::new
    SUM --> G["inv_tau_m<br/>Gain 1/tau_m"]:::new --> INT["MotorIntegrator<br/>IC Omega0"]:::new
    INT -->|"Omega (lagged)"| SW["LagSwitch<br/>u2 >= 0.5"]:::new
    INT -->|"feedback"| SUM
    LE["lagEnabled"]:::new -->|"middle (u2)"| SW
    SAT -->|"bottom (u3): bypass"| SW
    SW -->|"Omega"| RL["RotorLoads"]:::reused
    SAT --> L1["Omega_cmd_log<br/>(before lag)"]:::log
    SW --> L2["Omega_log<br/>(after Switch)"]:::log
```

| Block | Library | Settings |
| :--- | :--- | :--- |
| `MotorSum` | Math Operations → Sum | List of signs `+-`. Input 1 = Saturation, input 2 = MotorIntegrator output |
| `inv_tau_m` | Math Operations → Gain | Gain `1/tau_m` |
| `MotorIntegrator` | Continuous → Integrator | Initial condition `Omega0` (4×1, it holds all four rotors) |
| `lagEnabled` | Sources → Constant | value `lagEnabled` |
| `LagSwitch` | Signal Routing → Switch | Criteria **`u2 >= Threshold`**, Threshold **0.5**. Top = MotorIntegrator, middle = `lagEnabled`, bottom = Saturation |

- `lagEnabled = 1` passes the **top** input (lagged). `lagEnabled = 0` passes the **bottom** input (bypass, identical to Lab 3). `practical4_setup` sets 0; the `motor` scenario sets 1.
- `Omega0 = ones(4,1)*sqrt(m_nom*g/(4*kT))` = 565.685 rad/s is hover. The lagged speed starts where the command starts, so there is no start-up transient. The runner sets it.
- The integrator runs even when bypassed. That's harmless, since its output is simply not used.

---

## 7. Step 6: Logs (To Workspace)

**Every** To Workspace block: **Save format = Timeseries**, **Sample time = 0.02**, **Limit data points = off (inf)**.

| Log name | Taps | Width | Change from Lab 3 |
| :--- | :--- | :--- | :--- |
| `X_log` | Integrator (X) | 12 | settings only |
| `ref_log` | `Reference.r` | 11 | was 3 (pRef) |
| `att_log` | `PositionPD.attDes` | 3 | settings only |
| `load_log` | Mux output `[T;Mx;My;Mz]` | 4 | **renamed** from `cmd_log` |
| `Omega_cmd_log` | **Saturation output** (clipped, before lag) | 4 | **new** |
| `Omega_log` | **LagSwitch output** (after lag/bypass) | 4 | **moved** (was Saturation) |
| `raw_log` | `Allocation.Traw` (before clipping) | 4 | settings only |

`save_practical45` checks all seven names, widths, the 0.02 s grid, and that `Omega_cmd_log` lies within [0, Omega_max]. That last check is how it knows you tapped **after** clipping.

---

## 8. Model settings

`practical4_run` sets these itself through `set_param`: **Fixed-step, ode4, step 0.005 s** (0.0025 for `fine`), Stop time 190/790/190, Single simulation output **on**.
Callbacks (`PreLoadFcn`, `InitFcn`, …) and the model workspace are **empty**, which I checked. So nothing overrides the runner's `m`, `c_drag`, `lagEnabled`, `X0` or `Omega0` [P4 §6].

---

## 9. Run and save the 7 runs

### One run at a time (the PDF way)

Open `practical4_run.m` and edit the four option lines **under** `practical4_setup`. Save it, then type `practical4_run`.

```matlab
caseId=1;                  % 1=A, 2=B, 3=C
scenario='nominal';         % nominal, payload, drag, motor
solverStep=.005;            % .0025 only for the motor 'fine' run
runTag='';                 % 'fine' for the convergence run
```

The runner calls `practical4_setup` (→ `practical3_setup` → `practical2_parameters`). It then applies the scenario (`payload`: `m = 1.80*m0`, `drag`: `c_drag = 0.25`, `motor`: `lagEnabled = 1`), sets `X0` from `r(0)` (position and yaw, everything else 0) and `Omega0`, simulates, and writes `results/PD_case<c>_<scenario>[_tag]/`.

### All 7 at once

`run_practical4_all` loops the table below through a temporary copy of **the supplied `practical4_run.m`** with only those four lines changed. It skips any run whose `run.mat` already exists.

| # | Folder | caseId | scenario | step |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `PD_case1_nominal` | 1 | nominal | 0.005 |
| 2 | `PD_case2_nominal` | 2 | nominal | 0.005 |
| 3 | `PD_case3_nominal` | 3 | nominal | 0.005 |
| 4 | `PD_case1_payload` | 1 | payload | 0.005 |
| 5 | `PD_case1_drag` | 1 | drag | 0.005 |
| 6 | `PD_case1_motor` | 1 | motor | 0.005 |
| 7 | `PD_case1_motor_fine` | 1 | motor | 0.0025 |

Each folder holds `run.mat`, `summary.csv`, `tracking_plots.png`, `path.png` and `settings.mat`.

---

## 10. Results

From each folder's `summary.csv`. Gains are unchanged from Lab 3. The fixed step is 0.005 s (0.0025 s for `fine`), and logging is at 0.02 s.

| Run | Position RMSE (m) | Max position error (m) | Yaw RMSE (rad) | Peak actual speed (rad/s) | Command at limit (%) |
| :--- | ---: | ---: | ---: | ---: | ---: |
| A nominal | 0.00284 | 0.00522 | 3.99e-5 | 570.29 | 0 |
| B nominal | 0.00176 | 0.00522 | 2.52e-5 | 566.11 | 0 |
| C nominal | 0.02209 | 0.04428 | 1.32e-6 | 570.29 | 0 |
| A payload | **1.948** | **1.994** | 3.99e-5 | 629.25 | 0 |
| A drag | **0.2714** | **0.4848** | 3.81e-5 | 576.31 | 0 |
| A motor lag | 0.0028444 | 0.00522 | 3.99e-5 | 570.29 | 0 |
| A motor lag, `fine` | 0.0028444 | 0.00522 | 3.99e-5 | 570.29 | 0 |

**Case B by phase** (the helper reports these separately; a boundary sample belongs to the later phase):

| Phase | Position RMSE (m) | Max position error (m) | Yaw RMSE (rad) | Peak speed (rad/s) | At limit (%) |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Helix [0, 630) | 0.00104 | 0.00468 | 1.79e-5 | 566.11 | 0 |
| Radial [630, 660) | 0.00260 | 0.00393 | 1.7e-8 | 565.69 | 0 |
| Circle [660, 780) | 0.00360 | 0.00522 | 5.02e-5 | 565.80 | 0 |
| Hold [780, 790] | 0.00139 | 0.00324 | 2.4e-7 | 565.69 | 0 |

No run comes near a speed limit: the peak is 629 rad/s against 800, and no command is ever 0. The allocation always has headroom.

---

## 11. What each run shows

### Nominal: millimetre tracking, and why it isn't exactly zero

- With `aRef` + `vRef`, the PD only has to correct **deviations**. It no longer has to generate the motion itself. Case A's climb has **zero** measurable error, because the vertical channel acts directly through thrust.
- The horizontal errors are small but not zero. The feedforward becomes a **tilt command**, and the attitude loop (ωn = 6 rad/s, ζ = 1) needs about 2ζ/ωn ≈ 0.33 s to realise it. The tilt → acceleration map `a/g` is also only small-angle.
- **Case C has 8× Case A's error** (44 mm vs 5 mm). That error peaks just after a corner (t = 90.6 s). The square's acceleration changes fastest there: the quintic's jerk peaks at the start and end of each side, at $60\,L/D^3 = 60 \cdot 50/30^3 = 0.11$ m/s³. Case A's 157 m lap over 120 s peaks at $60 \cdot 157/120^3 = 0.0055$ m/s³, about 20× less. The attitude lag hurts most where the demanded tilt changes fastest.
- The final circle of Case B is the same R = 25, 120 s lap as Case A, which is why its circle-phase max (0.00522 m) is identical.

### Payload: a constant sag of 1.962 m

The **plant** is 20 % heavier (3.006 kg), but the controller still compensates with `m_nom` = 2.505 kg. Prediction, at steady state:

$$m_{nom}(g - a_D) = m g \;\Rightarrow\; a_D = g\left(1 - \frac{m}{m_{nom}}\right) = -0.2g = -1.962\text{ m/s}^2$$

This `aD` can only come from the P-term: $a_D = \omega_D^2 (p_{D,ref} - p_D)$, so $p_D - p_{D,ref} = 1.962/1^2 = \mathbf{1.962}$ **m below the path**. The simulation gives 1.9620 m in the hold. The rotors settle at 619.68 rad/s, the predicted payload hover speed.

- **Horizontal tracking is unaffected.** The mean East error (0.0010 m) is the same as nominal. Once the vertical loop raises thrust to carry the real weight, a tilt φ still gives $g\tan\phi$ of horizontal acceleration, whatever the mass.
- At t = 0 the aircraft sinks first, to a 1.99 m peak at 14.7 s. `Omega0` is the **nominal** hover speed [P4 §5], which is too little thrust for the heavier plant.

### Drag: errors only while moving

`c_drag = 0.25 N·s/m` gives a deceleration of $c\,v/m$, opposing velocity. The PD balances it with a lag error ≈ (drag deceleration)/kp:

| Where | Speed | Drag decel $c v/m_{nom}$ | Predicted $a/k_p$ | Simulated peak |
| :--- | ---: | ---: | ---: | ---: |
| Climb, t = 32.1 s (vertical, kp = 1.00) | 3.09 m/s | 0.309 m/s² | 0.31 m | **0.310 m** |
| Lap, t = 122.5 s (horizontal, kp = 0.49) | 2.45 m/s | 0.244 m/s² | 0.50 m | **0.485 m** |

- The lap error is **larger** even though the speed is lower, because the horizontal loop is softer (ωXY² = 0.49 vs ωD² = 1). The error points **backwards along the track**: the aircraft trails the reference.
- In the hold, the error falls back to 3.5 mm RMS: drag ∝ velocity, so it vanishes at rest. **That is the contrast with payload.** Payload is a constant disturbance and persists. Drag is velocity-dependent and only acts while moving.

### Motor lag: no measurable effect at τm = 20 ms

- The biggest gap between commanded and actual speed is 0.016 rad/s. The position differs from the bypass run by at most 0.45 mm. RMSE changes in the 6th digit.
- **Why:** the motor bandwidth is $1/\tau_m = 50$ rad/s, 8× faster than the attitude loop (6 rad/s) and ~70× faster than the position loop (0.7 rad/s). The T5 motor-lag stability rule $k_d > \tau k_p$ applied to attitude gives $k_d/k_p = 2\zeta/\omega_{n,att} = 0.333\text{ s} \gg 0.020$ s, so it is stable with a large margin. Lag would start to matter if `wnAtt` were pushed towards 1/τm.

### Retuning?

Not needed for the nominal runs, which are at mm level with no saturation. The only large error is the payload sag, and **no PD gain removes it**: it shrinks as $1/\omega_D^2$, so ωD = 1.5 would give 0.87 m. That would also cut the inner/outer separation from 6× to 4×. The right fix is integral action or a mass estimate, which is outside this lab's baseline [P4 §1]. If you do retune, use `runTag = 'retuned'` and keep these results as well.

---

## 12. Answers (a)–(f) [P4 §7]

**(a) Why is D negative during a climb?**
NED's third axis points **down**, so height is $h = -p_D$. Climbing to h = 100 m means $p_D \to -100$. Likewise $V_D < 0$ while rising. And while the climb speeds up, $a_D < 0$, so $T = m(g - a_D) > mg$: thrust exceeds weight.

**(b) Which terms in circular acceleration are tangential and which are centripetal?**
$\ddot N = \underbrace{-R\cos\alpha\,\dot\alpha^2}_{\text{centripetal}} \underbrace{- R\sin\alpha\,\ddot\alpha}_{\text{tangential}}$ and $\ddot E = \underbrace{-R\sin\alpha\,\dot\alpha^2}_{\text{centripetal}} + \underbrace{R\cos\alpha\,\ddot\alpha}_{\text{tangential}}$.
- The **$\dot\alpha^2$ terms** point along $-(\cos\alpha, \sin\alpha)$, toward the centre, with magnitude $R\dot\alpha^2$. They are present whenever the aircraft moves around the circle.
- The **$\ddot\alpha$ terms** point along $(-\sin\alpha, \cos\alpha)$, the direction of travel, with magnitude $R\ddot\alpha$. They are non-zero only while the lap speeds up or slows down.
- In Case A at t = 120 s (mid-lap) the speed peaks at 2.45 m/s. There $\ddot\alpha = 0$, so the acceleration is **purely centripetal**: $25 \times 0.0982^2 = 0.241$ m/s².

**(c) Why is an unwrapped yaw reference needed?**
- The reference must be **continuous** so that `r(11)` really is its derivative. That keeps the yaw-rate feedforward consistent with the yaw command, and it lets the checker's continuity and derivative tests pass.
- A wrapped `r(10)` jumps by 2π every time the path crosses ±π (6 times in Case B). Anything that differentiates or compares it (rate checks, plots, the unwrapped ψ state in `lab_plot`) then sees a spurious full turn.
- Direction is still handled correctly, because the **error** is wrapped with `atan2(sin e, cos e)` in AttitudePD. The aircraft turns the short way, even though the reference reads 13π and the state reads ≈ 13π.

**(d) Why can the payload test have a persistent position error with PD?**
A constant disturbance (the extra weight, $(m - m_{nom})g = 4.92$ N) needs a constant corrective force. A PD can only produce a constant output from a constant **error**: the D-term is zero at steady state, and there is no integrator to build up the effort. The equilibrium is $e = g(m/m_{nom} - 1)/\omega_D^2 = 1.962$ m, which the simulation reproduces (1.9620 m, aircraft below the path). It is persistent because nothing in PD + feedforward changes while that error sits there.

**(e) Why must the limit statistic be measured before motor lag?**
- The statistic asks whether the controller **demanded** something the motors can't do, so it must look at the clipped command (`Omega_cmd_log`).
- After the lag, the actual speed is a first-order response. It approaches 800 (or 0) only exponentially, so it takes about ln(Δ/10⁻⁶) ≈ 18 time constants (≈ 0.36 s) to come within the 1 × 10⁻⁶ rad/s tolerance. The statistic would **under-count**: it misses the start of every saturation episode, and it misses any episode shorter than that entirely.
- Measuring before the lag also makes the statistic identical between the bypass and lag runs, so they compare fairly. In these runs it is 0 % everywhere.

**(f) What changed when you halved the integration step?**
Practically nothing. On the same 0.02 s grid, the maximum samplewise position difference between `PD_case1_motor` (0.005 s) and `PD_case1_motor_fine` (0.0025 s) is **3.3 × 10⁻¹² m**. Position RMSE is 0.0028444 m in both, and the max error is 0.0052163 m in both. The 0.005 s step is converged and the conclusions don't change. That is expected:
- ode4's error scales as $h^4$.
- The fastest dynamics, τm = 0.02 s, span 4 steps (h/τm = 0.25), well inside RK4's stability limit (≈ 2.8).

---

## 13. Submission checklist (CW Task 2)

- [ ] `Practical4_Tracking.slx` (the Lab 3 model is kept unchanged)
- [ ] `practical4_reference.m`, `practical4_setup.m`, `practical4_run.m`, `practical3_setup.m`, `practical2_parameters.m`, `quintic_timing.m`, helpers
- [ ] `results/PD_case{1,2,3}_nominal`, `PD_case1_{payload,drag,motor}`, `PD_case1_motor_fine`, each with `run.mat`, `summary.csv`, `tracking_plots.png`, `path.png`, `settings.mat`
- [ ] `results/reference_case{1,2,3}.png`
- [ ] Metrics tables (§10) including Case B phases
- [ ] Checkpoint answers (§2, §4) and (a)–(f) (§12), in your own words
- [ ] Payload / drag / motor explanations tied to logged signals (§11)
- [ ] Motor `fine` comparison: RMSE and max samplewise difference (§12 f)

---

## 14. Troubleshooting

| Symptom | Likely cause |
| :--- | :--- |
| `practical4_reference` error "Complete … before running" | You are using the template in `Student_Support/`, not the completed copy in this folder. Check the Current Folder. |
| `Reference` block compile error | `practical4_reference.m` or `quintic_timing.m` is not in the Current Folder, or it uses code that can't be code-generated |
| "Missing log X" / "needs N signal columns" | To Workspace name typo (`load_log`, not `cmd_log`), or `ref_log` still tapped on `pRef` |
| "Time grid … differs" | A To Workspace block is left at sample time −1. All seven must be 0.02. |
| "Omega_cmd_log must contain speed commands AFTER clipping" | `Omega_cmd_log` is tapped on `Allocation.Omega` instead of the Saturation output |
| "Results already exist" | Intended: change `runTag` or set `overwriteExisting = true` |
| Aircraft spins ~360° near yaw ±π | Yaw **error** not wrapped in AttitudePD |
| Motor run is identical to bypass even with `lagEnabled=1` | Switch inputs swapped (lagged signal must be on **top**), or criterion not `u2 >= 0.5` |
| Payload run shows no sag | The PositionPD mass Constant is wired to `m` instead of `m_nom` |
