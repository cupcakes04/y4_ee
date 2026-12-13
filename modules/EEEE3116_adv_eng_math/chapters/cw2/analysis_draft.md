# CW2 handwritten analysis: copy-out draft (point form)

ID 20617556 · T = 90 % · k_T = 5 · C = 4
Page 1 = Q1 + Q2 · Page 2 = Q3 + Q4

**How marks work (so you know what to keep):**
- The top band (18–20) needs correct reasoning plus **at least 2 of your own numbers**. The next band (12–17) is "mostly right, uses your results". So every point below quotes a number. That is the cheap way to stay in the top two bands.
- No numbers at all → capped at 10/20.
- Points tagged **(optional)** can be dropped if you run out of space or energy. They cost maybe 1–2 marks each.
- **★** marks a number from the extra check run on your photos, not from your tables. These are fine to use; if you want to stay safe, drop them.

Photo key: N1 left lamp · N2 right · N3 above · N4 below · N5 front · N6 room light · E1 smile · E2 mouth open · E3 eyes closed · E4 eyebrows up · H1 upper-left (new) · S2 second smile

---

## PAGE 1

### Q1. Lighting or expression?

- **Answer:** u₁–u₅ are lighting; u₆ is the first expression eigenface.
- **How I tell (Table 2):**
  - lighting eigenface → big scores only on the N photos with a certain lamp, while E1–E4 all score about the same (they are all front-lit, so it can't tell them apart)
  - expression eigenface → splits the E photos from the neutral front-lit N5/N6
- **u₁ (41.1 %):**
  - N1 = 24.13, every other photo between −6.2 and 1.5, and E1–E4 ≈ −2.7 to −3.6 (all the same)
  - → left lamp + N1's head shift (same as CW1)
  - Fig 1: bright on one side, with a double edge round the face
- **u₂ (22.0 %):**
  - N3 (above) = +14.81 vs N2 = −8.63, N4 = −6.85
  - → top/bottom lighting; Fig 1: bright forehead, dark chin
- **u₃ (16.8 %):** N2 = 10.67, N3 = 8.30 vs E's ≈ −4 → oblique vs front lamp
- **u₄ (10.1 %):** N4 (below) = 10.45; Fig 1: bright chin/under the nose → light from below
- **u₅ (3.6 %):** N6 = +5.26 vs N5 = −4.83 → lamp off vs on (same face, same pose)
- **u₆ (3.2 %):**
  - E2 = +4.18, E1 = +2.30 vs N5 = −3.90, N6 = −3.55
  - Fig 1: edges round the lips → expression
- **So:** lighting = 93.5 % of the variance, expression only a few %
  - → all k_T = 5 eigenfaces are lighting
  - (basically a lamp change moves almost every pixel, a mouth change moves only a small patch)

### Q2. Did my eigenspace recognise my smile?

- **How "nearest" works (Step 8):**
  - every photo becomes a point → its scores z = U_kᵀ(x − m)
  - pick the training photo with the smallest Euclidean distance to S2's point
- **With u₁–u₅: S2 → E2 (mouth open), not E1 (smile) → not recognised**
  - near miss though: distance to E2 = 0.97★, to E1 = 1.29★
  - lighting right → it went to the front-lit E group, not N1–N4
  - expression wrong → u₁–u₅ are lighting eigenfaces (Q1), and E1–E4 have nearly the same scores on them, so it can't tell a smile from mouth open
  - S2 residual at k_T = 0.9287, still 0.906 at k = 9 → about 90 % of the smile (its difference from the mean) is outside the eigenspace. Fig 2: the smile is softened in the reconstruction.
  - **(optional)** H1 → E3, also wrong (it should be on the N1/N3 side) → N1's big u₁ score (24.13) is head shift, which H1 doesn't have
- **With u₄–u₉ (first 3 dropped): H1 and S2 both → N1 → worse**
  - idea of dropping 3 = "lighting lives in the first 3" (CW1: lighting ≈ 3-D, 97.8 % in 3 modes)
  - but in mine, u₄ (lamp below) and u₅ (lamp on/off) are still lighting → dropping 3 doesn't remove the lighting
  - **(optional)** N1's variation was all in u₁ → on u₄–u₉, N1 sits near the origin (score length 1.00★); S2 is small there too → N1 wins by default
- **Link to CW1:** the smile residual was concentrated at the mouth → expression is a small signal, and an eigenspace dominated by lighting can't see it

---

## PAGE 2

### Q3. The small-matrix trick

- **Proof**, with L = XᵀX/(n−1), C = XXᵀ/(n−1), Lw = λw:
  - multiply by X on the left: XXᵀ(Xw)/(n−1) = λ(Xw) → **C(Xw) = λ(Xw)** → Xw is an eigenvector of C, with the same λ ✔
  - with ‖w‖ = 1: ‖Xw‖² = wᵀXᵀXw = (n−1)wᵀLw = (n−1)λwᵀw = **(n−1)λ** ✔
  - → Xw ≠ 0 only when λ ≠ 0
- **Which eigenvalues are zero / non-zero:**
  - the centred columns sum to 0 (Σ(xᵢ − m) = 0) → rank X ≤ n − 1 = 9 → λ₁₀ = 0 (mine: −8.0×10⁻¹⁶, i.e. round-off zero)
  - the other 9 are non-zero because my 10 photos really are different (independent) → rank = 9 → λ₁ = 75.38 down to λ₉ = 0.996
- **Code lines that rely on this:**
  - line 26: L is 10×10 instead of C at 16384×16384 (about 2 GB) → same non-zero λ, far cheaper
  - line 40: `U = X*W(:,1:n-1)` → u = Xw, and w₁₀ is dropped because Xw₁₀ = 0
  - line 41: divides by ‖Xw‖ = √((n−1)λ) → unit-length eigenfaces
- **Table 1 check:**
  - λᵢ = σᵢ²/(n−1) to every digit (75.3828 = 75.3828, 0.995832 = 0.995832)
  - row 10: −8.0×10⁻¹⁶ vs 3.9×10⁻²⁹, both about 0
  - (σᵢ = ‖Xwᵢ‖, so svd confirms the ‖Xw‖² = (n−1)λ fact independently)

### Q4. Code review: my experiment (C = 4)

- **Change** (Step 7, line 55 of cw2_explore.m):
  - `Y = load_faces({'H1','S2'}) - m;` → `Y = load_faces({'H1','S2'});`
  - → H1 and S2 are not centred
- **Prediction:**
  - Steps 1–6 only use the training photos → λ, k_T and scores stay the same
  - Steps 7–8 use Y → residuals and nearest photos change
- **Table 4 check:**
  - same ✔: λ₁ = 75.38, λ₁₀ = −7.997e−16, k_T = 5, N1 on u₁ = 24.13
  - changed ✔: residual H1 0.8849 → 0.849, S2 0.9287 → 0.8773
  - changed ✔: nearest (1..k_T) H1 E3 → N1, S2 E2 → N6; (4..9) N1, N1 → N6, N6
- **Why nearest breaks:**
  - training scores are measured from the mean face (centred round 0)
  - raw H1/S2 still carry the mean face → their scores are shifted by Uᵀm → both land near the mean's point
  - → the same answer (N6) for a lighting change and for a smile → meaningless
- **Why the residual "improving" is fake:**
  - the denominator is now ‖x‖ = 54.83★ instead of ‖x − m‖ = 19.27★
  - the actual leftover went 17.1 → 46.6 (mostly the mean face, which the eigenfaces can't describe)
- **What the original `- m` does:**
  - puts the test photos in the same coordinates as the training photos (origin = mean face)
  - without it → comparing points with different origins, so the residual and recognition are dominated by the mean face and the analysis is useless

---

## Reference numbers (not for copying)

- S2 distances, u₁–u₅: N1 27.82, N2 17.81, N3 20.25, N4 15.14, N5 5.98, N6 6.85, **E1 1.29, E2 0.97**, E3 1.95, E4 1.79
- S2 distances, u₄–u₉: **N1 2.89**, N2 5.76, N3 3.59, N4 12.17, N5 7.92, N6 8.14, E1 5.78, E2 4.53, E3 5.76, E4 3.55
- H1 distances, u₁–u₅: N1 21.96, N3 17.16, **E3 8.62**, E1 9.64
- Length of each training photo's score vector on u₄–u₉: N1 1.00, N2 6.11, N3 1.90, N4 10.64, N5 6.65, N6 7.39, E1 3.89, E2 5.15, E3 3.65, E4 4.83
- Absolute residual for H1: 0.8849 × 19.27 = 17.1 (supplied) vs 0.849 × 54.83 = 46.6 (C = 4)
