# B5 Discrete and Haar transforms: worked examples

**What this page is for:** worked calculations with every step written out. Read an example, cover the solution, then redo it on paper.
**Concepts and gaps** live in the lab: `B5_transforms_lab.html`, in the same folder. Progress is tracked in [`progress.md`](progress.md).

<details>
<summary>Note: sources</summary>

- Parts 1–4: the slides' 8-point real DFT (B5 sl.13–37). The data x is the 4-dp vector on sl.14; T's 0.707 is used as 0.7071.
- Part 5: aliasing (sl.33). Parts 6–7: Hartley (sl.39–44) and DCT-II (sl.46–47), matrices verbatim.
- Parts 8–10: Haar (sl.53–57) and Walsh–Hadamard (sl.62). The slides work these with letters a, b, c, d only, so **the numbers in Parts 8–10 are invented** (tagged).
- Part 11: PCA storage counts (sl.9–11), verbatim.
- No practical or example sheet for B5 is in the repo (sl.33 and sl.57 refer to an "Ex Sheet"). If you have it, drop it into `drills/` and its questions replace the invented ones.
- Every number was recomputed with numpy (2026-12-01). Products are rounded to 4 dp, and each sum adds up the displayed products.

</details>

<details>
<summary>Note: the words</summary>

| Word on the slides | What it means | Where you've seen it |
|---|---|---|
| basis function / template Bᵢ | one row of T: a fixed pattern of N numbers | B2's rows of B, B4's PCs |
| correlation Σ Bᵢ(k)x(k) | the **dot product** of row i with x. Big when x looks like Bᵢ | B2 sl.21 (same word, same meaning; not B1's ρ) |
| coefficient Xᵢ | how much of Bᵢ is in x | B2's X₁, X₂; B4's score |
| transform matrix T | rows = basis functions; X = Tx | B2's B |
| harmonic h | h whole cycles across the N samples | — |
| real DFT | the DFT written with real cos and sin rows instead of complex exp | — |
| aliasing | a harmonic above N/2 gives the same samples as a lower one | — |
| leakage | a frequency that doesn't fit a whole number of cycles spreads over many coefficients | — |
| wavelet | a basis function that is non-zero over only part of the interval (localised) | — |

</details>

## Recipe card

| Step | Formula | Slide |
|---|---|---|
| Transform | **X = T x**, so Xᵢ = row i · x | sl.24–25 |
| Real DFT rows (N = 8) | dc = all 1s; then cos(2πhk/8) and sin(2πhk/8) for h = 1, 2, 3; then cos(πk) = ±1. k = 0…7 | sl.26–32 |
| Drop | sin at h = 0 and h = N/2 are all zeros. h > N/2 repeats a lower one (aliasing) | sl.33 |
| Amplitude, phase | a = 2X_cos/N, b = 2X_sin/N, A = √(a² + b²), φ = tan⁻¹(−b/a). DC amplitude = X_dc/N | sl.17–21 |
| Complex DFT | X[h] = X_cos − j X_sin | sl.36 |
| Hartley row k | cas = cos(2πnk/N) + sin(2πnk/N) | sl.39 |
| DCT-II row k | cos(π(n + 0.5)k/N), n = 0…N−1 | sl.46 |
| Haar | pairwise sums s and differences d; repeat on the sums only | sl.53–55 |
| Walsh–Hadamard | pairwise sums and differences; repeat on the sums **and** the differences | sl.62 |
| Inverse *(added)* | rows are orthogonal but not unit length: T Tᵀ = D (diagonal), so **x = Tᵀ D⁻¹ X** | sl.37 says "orthogonal"; the inverse isn't on the slides |

<details>
<summary>Note: why the inverse is Tᵀ D⁻¹ and not Tᵀ</summary>

In B2 the rows of B had length 1, so BBᵀ = I and B⁻¹ = Bᵀ. Here row lengths² are 8 (dc), 4 (each cos/sin), 8 (cos 4th). Orthogonal rows make T Tᵀ diagonal; dividing each coefficient by its row's length² turns it back into a B2-style "amount". So x = Σᵢ (Xᵢ / ‖Bᵢ‖²) Bᵢ. Same for DCT (D = diag(N, N/2, …)), Haar 4-pt (diag(4, 4, 2, 2)) and Walsh–Hadamard (4I).

</details>

---

## Part 1. Build the 8-point real DFT matrix (sl.26–32)

Sample index k = 0…7 inside the angle (the slides number samples 1…8 but the first entry is always cos 0 / sin 0). Each row samples one cosine or sine; π/4 = 2π/8 is one step of the fundamental.

| Row | Template | k = 0 … 7 |
|---|---|---|
| B1 (dc) | 1 | 1  1  1  1  1  1  1  1 |
| B2 (cos 1st) | cos(1·π/4·k) | 1  0.7071  0  −0.7071  −1  −0.7071  0  0.7071 |
| B3 (sin 1st) | sin(1·π/4·k) | 0  0.7071  1  0.7071  0  −0.7071  −1  −0.7071 |
| B4 (cos 2nd) | cos(2·π/4·k) | 1  0  −1  0  1  0  −1  0 |
| B5 (sin 2nd) | sin(2·π/4·k) | 0  1  0  −1  0  1  0  −1 |
| B6 (cos 3rd) | cos(3·π/4·k) | 1  −0.7071  0  0.7071  −1  0.7071  0  −0.7071 |
| B7 (sin 3rd) | sin(3·π/4·k) | 0  0.7071  −1  0.7071  0  −0.7071  1  −0.7071 |
| B8 (cos 4th) | cos(4·π/4·k) | 1  −1  1  −1  1  −1  1  −1 |

How to get B6 and B7 (the slide's "exercise for student"): the angle steps by 3π/4. Reduce each angle mod 2π: 0, 3π/4, 6π/4, 9π/4 → π/4, 12π/4 → π, 15π/4 → 7π/4, 18π/4 → **π/2**, 21π/4 → 5π/4.
So B7 at k = 6 is sin(π/2) = **+1**.

<details>
<summary>Note: slide typo in B7 (sl.31, 32, 35)</summary>

The slides print B7 = [0 0.707 −1 0.707 0 −0.707 **−1** −0.707]. The entry at k = 6 should be **+1** (sin(18π/4) = sin(π/2)). The slide's own answer X7 = −6.93 (sl.35) only comes out with +1: with −1 you get −11.12. With −1 the row is also not orthogonal to B1, B3, B4 and B8 (dot products ±2). Flagged for you; your call.

</details>

---

## Part 2. X = T x on the slides' data (sl.34–35)

x = (4.8284, −0.9319, −0.0964, −3.5176, −2.8284, 2.9319, 2.0964, 5.5176) from sl.14. Each Xᵢ = row i · x, term by term.

**X1 (dc)** = 4.8284 + (−0.9319) + (−0.0964) + (−3.5176) + (−2.8284) + 2.9319 + 2.0964 + 5.5176  
= **8**

**X2 (cos 1st)** = 1·4.8284 + 0.7071·(−0.9319) + (−0.7071)·(−3.5176) + (−1)·(−2.8284) + (−0.7071)·2.9319 + 0.7071·5.5176  
= 4.8284 + (−0.6589) + 2.4873 + 2.8284 + (−2.0731) + 3.9015  
= **11.3136**

**X3 (sin 1st)** = 0.7071·(−0.9319) + 1·(−0.0964) + 0.7071·(−3.5176) + (−0.7071)·2.9319 + (−1)·2.0964 + (−0.7071)·5.5176  
= (−0.6589) + (−0.0964) + (−2.4873) + (−2.0731) + (−2.0964) + (−3.9015)  
= **−11.3136**

**X4 (cos 2nd)** = 4.8284 + 0.0964 + (−2.8284) + (−2.0964)  
= **0**

**X5 (sin 2nd)** = (−0.9319) + 3.5176 + 2.9319 + (−5.5176)  
= **0**

**X6 (cos 3rd)** = 1·4.8284 + (−0.7071)·(−0.9319) + 0.7071·(−3.5176) + (−1)·(−2.8284) + 0.7071·2.9319 + (−0.7071)·5.5176  
= 4.8284 + 0.6589 + (−2.4873) + 2.8284 + 2.0731 + (−3.9015)  
= **4**

**X7 (sin 3rd)** = 0.7071·(−0.9319) + (−1)·(−0.0964) + 0.7071·(−3.5176) + (−0.7071)·2.9319 + 1·2.0964 + (−0.7071)·5.5176  
= (−0.6589) + 0.0964 + (−2.4873) + (−2.0731) + 2.0964 + (−3.9015)  
= **−6.9280**

**X8 (cos 4th)** = 4.8284 + 0.9319 + (−0.0964) + 3.5176 + (−2.8284) + (−2.9319) + 2.0964 + (−5.5176)  
= **0**

Slide (sl.35): 8.00, 11.31, −11.31, 0, 0, 4.00, −6.93, 0 ✓ (exact: 8, 8√2 = 11.3137, −8√2, 0, 0, 4, −4√3 = −6.9282, 0).

<details>
<summary>Note: hand shortcut (added)</summary>

Group the terms that share a 0.7071 before multiplying. Example: X2 = (x₀ − x₄) + 0.7071·[(x₁ + x₇) − (x₃ + x₅)] = (4.8284 + 2.8284) + 0.7071·(4.5857 − (−0.5857)) = 7.6568 + 0.7071·5.1714 = 7.6568 + 3.6567 = 11.3135 (term by term gave 11.3136: rounding). One multiply instead of four.

</details>

---

## Part 3. From X to amplitude, phase and the complex DFT (sl.16–21, 36)

The signal (sl.13) is dc + a fundamental + a 3rd harmonic. Read each harmonic from its (cos, sin) pair.

**DC:** amplitude = X1/N = 8/8 = **1** (sl.17 ✓)

**Fundamental (X2, X3):** a = 2·11.3136/8 = 2.8284, b = 2·(−11.3136)/8 = −2.8284  
A = √(7.9998 + 7.9998) = √15.9996 = **4**  
φ = tan⁻¹(−b/a) = tan⁻¹(2.8284/2.8284) = tan⁻¹(1) = **0.7854 rad** (π/4 = 0.7854, sl.18 ✓; A = 4, sl.17 ✓)

**3rd harmonic (X6, X7):** a = 2·4/8 = 1, b = 2·(−6.9280)/8 = −1.7320  
A = √(1 + 2.9998) = √3.9998 = **2**  
φ = tan⁻¹(−b/a) = tan⁻¹(1.7320/1) = tan⁻¹(1.7320) = **1.0472 rad** (π/3 = 1.0472, sl.18 ✓; A = 2, sl.17 ✓)

**Complex DFT (sl.36):** X[h] = X_cos − j·X_sin.
- h = 1: 11.3136 − j·(−11.3136) = 11.3136 + 11.3136j (slide 11.31 + 11.31i ✓)
- h = 3: 4 − j·(−6.9280) = 4 + 6.9280j (slide 4.00 + 6.93i ✓)
- h = 5, 7 are the conjugates of h = 3, 1: the "negative frequencies", no new information (sl.16).
- Check against sl.17: |X[1]| = √(11.3136² + 11.3136²) = √256.0 = 16.0 → 16·2/8 = 4 ✓.

<details>
<summary>Note: why b = −A sin φ (sl.20–21)</summary>

A cos(ωt + φ) = [A cos φ] cos ωt − [A sin φ] sin ωt. The sine row picks up the coefficient of sin ωt, which is −A sin φ. That minus sign is also why X[h] has −j·X_sin. Use atan2 (or check the quadrant) if a < 0.

</details>

---

## Part 4. Rebuild x from X *(added; the slides say "no information lost", sl.37)*

T Tᵀ = diag(8, 4, 4, 4, 4, 4, 4, 8), so divide each Xᵢ by its row's length² first:

| i | Xᵢ | ‖Bᵢ‖² | Xᵢ/‖Bᵢ‖² |
|---|---|---|---|
| 1 | 8 | 8 | 1 |
| 2 | 11.3136 | 4 | 2.8284 |
| 3 | −11.3136 | 4 | −2.8284 |
| 4 | 0 | 4 | 0 |
| 5 | 0 | 4 | 0 |
| 6 | 4 | 4 | 1 |
| 7 | −6.9280 | 4 | −1.7320 |
| 8 | 0 | 8 | 0 |

x(0) = column 0 of T · amounts = 1·1 + 2.8284·1 + 1·1  
= 1 + 2.8284 + 1 = **4.8284** (sl.14: 4.8284 ✓)

x(1) = column 1 of T · amounts = 1·1 + 2.8284·0.7071 + (−2.8284)·0.7071 + 1·(−0.7071) + (−1.7320)·0.7071  
= 1 + 2 + (−2) + (−0.7071) + (−1.2247) = **−0.9318** (sl.14: −0.9319 ✓)

---

## Part 5. Aliasing: why only 8 rows (sl.33)

Try the 5th harmonic at k = 0…7: angle steps 5π/4.
- cos(5π/4·k) = 1, −0.7071, 0, 0.7071, −1, 0.7071, 0, −0.7071 = **B6** (cos 3rd). Because 5π/4·k = 2πk − 3π/4·k and cos is even.
- sin(5π/4·k) = 0, −0.7071, 1, −0.7071, 0, 0.7071, −1, 0.7071 = **−B7**.
- sin 0th and sin 4th: sin(0) = 0 and sin(πk) = 0 for every k → all zeros, dropped.

So 1 (dc) + 2 + 2 + 2 + 1 (cos 4th) = **8 unique rows** for 8 samples.

---

## Part 6. 4-point Hartley matrix (sl.39, 44)

cas(n) = cos(2πnk/4) + sin(2πnk/4) = cos(πnk/2) + sin(πnk/2). Rows k, columns n = 0…3.

| k | n = 0 | n = 1 | n = 2 | n = 3 |
|---|---|---|---|---|
| 0 | 1 + 0 = 1 | 1 + 0 = 1 | 1 + 0 = 1 | 1 + 0 = 1 |
| 1 | 1 + 0 = 1 | cos(π/2) + sin(π/2) = 0 + 1 = 1 | cos π + sin π = −1 + 0 = −1 | cos(3π/2) + sin(3π/2) = 0 − 1 = −1 |
| 2 | 1 + 0 = 1 | cos π + sin π = −1 | cos 2π + sin 2π = 1 | cos 3π + sin 3π = −1 |
| 3 | 1 + 0 = 1 | cos(3π/2) + sin(3π/2) = −1 | cos 3π + sin 3π = −1 | cos(9π/2) + sin(9π/2) = 0 + 1 = 1 |

T = [1 1 1 1; 1 1 −1 −1; 1 −1 1 −1; 1 −1 −1 1] (sl.44 ✓). Orthogonality, e.g. row 1 · row 3 = 1 − 1 + 1 − 1 = 0. T Tᵀ = 4I.

<details>
<summary>Note: N = 3 is not all ±1 (added)</summary>

For N = 3 the cas values are 1, 0.366, −1.366 (e.g. k = 1, n = 1: cos 120° + sin 120° = −0.5 + 0.866 = 0.366). The 4-point case is special because every angle is a multiple of 90°. sl.43 note (1): for N = 3, k = 3 gives cas(2πn) = 1 for every n, the same as dc (aliasing).

</details>

---

## Part 7. DCT-II matrices (sl.46–47)

DCT(k, n) = cos(π(n + 0.5)k/N).

**N = 3** (π/3 = 60°): angles (n + 0.5)·60°·k.

| k | n = 0 | n = 1 | n = 2 |
|---|---|---|---|
| 0 | cos 0 = 1 | 1 | 1 |
| 1 | cos 30° = 0.866 | cos 90° = 0 | cos 150° = −0.866 |
| 2 | cos 60° = 0.5 | cos 180° = −1 | cos 300° = 0.5 |

**N = 4** (π/4 = 45°): angles (n + 0.5)·45°·k = 22.5°·(2n + 1)·k.

| k | n = 0 | n = 1 | n = 2 | n = 3 |
|---|---|---|---|---|
| 0 | 1 | 1 | 1 | 1 |
| 1 | cos 22.5° = 0.9239 | cos 67.5° = 0.3827 | cos 112.5° = −0.3827 | cos 157.5° = −0.9239 |
| 2 | cos 45° = 0.7071 | cos 135° = −0.7071 | cos 225° = −0.7071 | cos 315° = 0.7071 |
| 3 | cos 67.5° = 0.3827 | cos 202.5° = −0.9239 | cos 337.5° = 0.9239 | cos 472.5° = cos 112.5° = −0.3827 |

Both match sl.47 ✓. Orthogonality check (N = 4, rows 1 and 3): 0.9239·0.3827 + 0.3827·(−0.9239) + (−0.3827)·0.9239 + (−0.9239)·(−0.3827) = 0.3536 − 0.3536 − 0.3536 + 0.3536 = 0 ✓.
Row lengths²: N = 3 → 3, 1.5, 1.5; N = 4 → 4, 2, 2, 2.

---

## Part 8. 4-point Haar by sums and differences (sl.53–56) *(invented numbers)*

T = [1 1 1 1; 1 1 −1 −1; 1 −1 0 0; 0 0 1 −1], output order (s₂, d₂, d₁⁽¹⁾, d₁⁽²⁾).

**8a. x = [5 5 1 1]** (one edge, in the middle)
- s₁ = [5 + 5, 1 + 1] = [10, 2]; d₁ = [5 − 5, 1 − 1] = [0, 0]
- s₂ = 10 + 2 = 12; d₂ = 10 − 2 = 8
- X = (12, 8, 0, 0). Matrix check, row 2: 1·5 + 1·5 + (−1)·1 + (−1)·1 = 8 ✓
- Two of four coefficients are zero: store 2 numbers, lose nothing.

**8b. x = [5 1 1 1]** (edge between samples 1 and 2)
- s₁ = [6, 2]; d₁ = [5 − 1, 1 − 1] = [4, 0]
- s₂ = 8; d₂ = 6 − 2 = 4
- X = (8, 4, 4, 0). d₁⁽¹⁾ = 4 says "edge in the first pair"; d₁⁽²⁾ = 0 says "no edge in the second pair". That is the localisation (sl.57).

**8c. Rebuild 8b** *(added)*: T Tᵀ = diag(4, 4, 2, 2), so amounts = (8/4, 4/4, 4/2, 0/2) = (2, 1, 2, 0).
x = 2·[1 1 1 1] + 1·[1 1 −1 −1] + 2·[1 −1 0 0] + 0·[0 0 1 −1]
= [2 + 1 + 2, 2 + 1 − 2, 2 − 1 + 0, 2 − 1 + 0] = **[5 1 1 1]** ✓

**8d. Same x = [5 5 1 1] through the other 4-point transforms** *(added comparison)*
- Hartley (Part 6): (5 + 5 + 1 + 1, 5 + 5 − 1 − 1, 5 − 5 + 1 − 1, 5 − 5 − 1 + 1) = (12, 8, 0, 0)
- DCT-II (Part 7): row 1 = 0.9239·5 + 0.3827·5 − 0.3827·1 − 0.9239·1 = 4.6195 + 1.9135 − 0.3827 − 0.9239 = 5.2264; row 2 = 0.7071·(5 − 5 − 1 + 1) = 0; row 3 = 0.3827·5 − 0.9239·5 + 0.9239·1 − 0.3827·1 = 1.9135 − 4.6195 + 0.9239 − 0.3827 = −2.1648 → (12, 5.2264, 0, −2.1648)
- Haar: (12, 8, 0, 0). The step looks exactly like Haar's d₂ row, so Haar needs 2 numbers and DCT needs 3 (sl.64: pick the basis that resembles the signal).

---

## Part 9. 8-point Haar and where it wins *(invented numbers)*

Rows (sl.57 picture, same order as 4-point): s₃ = [1 1 1 1 1 1 1 1]; d₃ = [1 1 1 1 −1 −1 −1 −1]; d₂ = [1 1 −1 −1 0 0 0 0], [0 0 0 0 1 1 −1 −1]; d₁ = [1 −1 0 0 0 0 0 0], [0 0 1 −1 0 0 0 0], [0 0 0 0 1 −1 0 0], [0 0 0 0 0 0 1 −1].
Row lengths²: 8, 8, 4, 4, 2, 2, 2, 2.

**9a. Pulse x = [0 0 4 4 4 4 0 0]**
- s₁ = [0, 8, 8, 0]; d₁ = [0, 0, 0, 0]
- s₂ = [8, 8]; d₂ = [0 − 8, 8 − 0] = [−8, 8]
- s₃ = 16; d₃ = 8 − 8 = 0
- X = (16, 0, −8, 8, 0, 0, 0, 0): **3 non-zero**. The real DFT of the same x is (16, −9.6569, 4, 0, 0, 1.6569, −4, 0): 5 non-zero.

**9b. Shift it one sample: x = [0 0 0 4 4 4 4 0]**
- s₁ = [0, 4, 8, 4]; d₁ = [0, −4, 0, 4]
- s₂ = [4, 12]; d₂ = [0 − 4, 8 − 4] = [−4, 4]
- s₃ = 16; d₃ = 4 − 12 = −8
- X = (16, −8, −4, 4, 0, −4, 0, 4): **6 non-zero**. Real DFT: (16, −9.6569, −4, 0, 0, 1.6569, 4, 0), still 5.

<details>
<summary>Note: what 9b shows (added)</summary>

Haar's edges sit on a fixed grid (pairs, quads, halves). An edge on that grid costs one coarse coefficient; an edge between grid points needs the fine d₁ rows. The DFT doesn't care about shifts (only the sin/cos split changes), but it always spreads a sharp edge over many harmonics (sl.50). The lab's edge slider shows this.

</details>

---

## Part 10. 4-point Walsh–Hadamard from sums and differences (sl.62) *(letters, as sl.53)*

Haar stops processing the differences. Walsh–Hadamard does the same sum/difference step on them too.
- Step 1 (pairs): s = [a + b, c + d], d = [a − b, c − d]
- Step 2 on s: (a + b) + (c + d) and (a + b) − (c + d)
- Step 2 on d: (a − b) + (c − d) and (a − b) − (c − d)

In the slide's row order: [a + b + c + d, a − b + c − d, a + b − c − d, a − b − c + d] → T = [1 1 1 1; 1 −1 1 −1; 1 1 −1 −1; 1 −1 −1 1] (sl.62 ✓). Every row spans all 4 samples: no localisation, so not a wavelet (sl.62). T Tᵀ = 4I.

On x = [5 5 1 1]: (12, 0, 8, 0).

<details>
<summary>Note: the 4-point Hartley and Walsh–Hadamard have the same rows (added)</summary>

Part 6's Hartley rows are [1 1 1 1], [1 1 −1 −1], [1 −1 1 −1], [1 −1 −1 1]: the same four rows as Walsh–Hadamard, in a different order. This is a coincidence of N = 4 (all angles multiples of 90°); at N = 8 they differ.

</details>

---

## Part 11. PCA storage counts (sl.6–11)

32 measurements, 16 samples each.
- Method 1: X is 32 × 16, XXᵀ is 32 × 32. Method 2: X is 16 × 32, XXᵀ is 16 × 16 (smaller, so use it). Its eigenvectors are 16-sample signals: the basis functions.
- Original: 32 × 16 = **512** values.
- 3 PCs: basis 3 × 16 = 48, coefficients 3 × 32 = 96, total **144** (sl.10 ✓).
- 2 PCs: basis 2 × 16 = **32**, coefficients 2 × 32 = 64, total **96**.

<details>
<summary>Note: slide arithmetic in sl.11</summary>

sl.11 says "48 + 64 = 112" for the 2-PC version. With 2 PCs the basis is 2 × 16 = 32 numbers, not 48, so the total is 96. The 48 seems carried over from the 3-PC count. Flagged for you; your call.

</details>

---

## Recall table

| Question | Answer |
|---|---|
| What is Xᵢ? | row i of T · x: how much x looks like basis function i |
| Rows of the N-point real DFT? | dc, (cos, sin) for h = 1 … N/2 − 1, cos at N/2 |
| Why no more rows? | sin 0 and sin N/2 are zero; h > N/2 aliases onto N − h |
| a, b, A, φ from X? | a = 2X_cos/N, b = 2X_sin/N, A = √(a² + b²), φ = tan⁻¹(−b/a) |
| Complex X[h]? | X_cos − j X_sin; h and N − h are conjugates |
| Inverse? | x = Tᵀ D⁻¹ X, D = diag of row lengths² *(added)* |
| Hartley vs DCT? | cas = cos + sin, full cycles; DCT-II = cos(π(n + ½)k/N), half cycles, even extension |
| Leakage? | non-whole number of cycles in the window → spread over many harmonics (sl.48) |
| Haar? | sums and differences, recurse on sums; d's = edges at that scale and place |
| Walsh–Hadamard? | sums and differences, recurse on everything; ±1 rows, all full-length |
| Which basis? | the one that resembles the signal: oscillations → Fourier; sharp edges → Haar (sl.64) |

