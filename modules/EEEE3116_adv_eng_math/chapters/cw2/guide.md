# CW2 Eigenfaces: a step-by-step guide

This guide is for reading straight through. It goes in this order:

1. What CW2 is
2. What you hand in and where the marks are
3. What the code does, step by step, with your numbers
4. Your experiment (C = 4)
5. Each question: what it asks, how to answer it, and your answer
6. Traps to avoid
7. A self-test

Your numbers: **ID 20617556 · T = 90 % · k_T = 5 · C = 4**

Files referred to below:
- [submission/results.pdf](submission/results.pdf): the typed results page
- [analysis_draft.md](analysis_draft.md): the handwritten answers to copy out
- [submission/cw2_main.m](submission/cw2_main.m): the code being reviewed

---

## 1. CW2 in one paragraph

You have 10 photos of your face: 6 neutral photos under different lamps (N1–N6) and 4 expressions under a front lamp (E1–E4). Each photo is 128×128 = 16384 pixels, so each photo is one long column of numbers.

**PCA** finds the directions in which these photos differ from each other the most. Each direction is itself an image, called an **eigenface**. Any of your faces can then be approximated as:

> **face ≈ mean face + a₁·(eigenface 1) + a₂·(eigenface 2) + …**

The weights a₁, a₂, … are the face's **scores**.

The coursework asks three things:
1. Which eigenfaces are lighting and which are expression?
2. Can the eigenfaces recognise a new smile (S2)?
3. Can you explain the code and the maths behind it?

**How CW2 differs from CW1.** CW1 ran the SVD on the raw photos. CW2 subtracts the **mean face** first (this is called centring). After centring, the eigenfaces describe *how the photos differ*, not *what a face looks like on average*.

---

## 2. What you hand in, and where the marks are

| Part | What | Marks | Status |
|---|---|---|---|
| A | `results_cw2.mat` re-computed automatically from your photos | 10 | ✅ done (run on the unchanged code) |
| B | One typed results page: Tables 1–4, Figures 1–2, k_T marked, AI declaration | 15 | ✅ `results.pdf` |
| C | **Handwritten** analysis, Q1–Q4, at most 2 A4 pages | **75** | ✍️ you copy out `analysis_draft.md` |

There are two **must-meet rules**. Breaking either one caps your mark at 30/100:
1. Use the same faces folder as CW1. Already checked: it is byte-identical.
2. The analysis must be handwritten by you.

The **evidence rule**: any answer that quotes none of your own numbers is capped at 10/20. So every answer must quote numbers from your tables.

> **Lesson:** 75 % of the marks are for explaining your own results. The code is supplied, so understanding what it does is what earns the marks.

---

## 3. The code, step by step ([cw2_main.m](submission/cw2_main.m))

Notation:
- **X0** is the 16384 × 10 matrix of photos, one photo per column.
- **n = 10** is the number of photos.

### Step 1: centre the data (lines 20–21)
```matlab
m = mean(X0, 2);     % mean face: the average of the 10 photos, pixel by pixel
X = X0 - m;          % every column is now (photo − mean face)
```
- **What it means:** each column now holds only *what is different* about that photo, such as a shadow or an open mouth.
- **Why:** PCA describes *variation*. Without centring, the first direction would just be "the average face". That is what happened in CW1, where σ₁ was huge.

### Step 2: the small-matrix trick (lines 26–29)
```matlab
L = (X' * X) / (n - 1);          % 10 × 10   (cheap)
[W, D] = eig((L + L') / 2);      % eigenvectors w, eigenvalues λ
[lam, idx] = sort(diag(D), 'descend');
```
- **What PCA normally needs:** the eigenvectors of the covariance C = XXᵀ/(n−1). C is **16384 × 16384**, about 2 GB.
- **The trick:** L = XᵀX/(n−1) is only **10 × 10** and has the *same non-zero eigenvalues* as C. Q3 asks you to prove this.
- **Why `(L+L')/2`:** L is symmetric in theory, but round-off can make it very slightly unsymmetric. Averaging L with its transpose makes it exactly symmetric, so `eig` returns real eigenvalues and orthogonal eigenvectors.
- **Why sort:** `eig` does not return the eigenvalues in order. Sorting puts the biggest variance first, so eigenface 1 is the most important.

### Step 3: sign convention (lines 33–36)
- If w is an eigenvector, so is −w. MATLAB may return either one.
- The code flips each w so that its largest entry is positive. That makes the results reproducible.
- **What depends on the sign:** the eigenface images (Figure 1 would look like a photo negative) and the signs of the scores. **What doesn't:** the eigenvalues, the residuals, and the nearest-photo answers.

### Step 4: build the eigenfaces (lines 40–41)

> **📝 Refresher: eigenvectors, eigenvalues and matrix shapes**
>
> **What `[W, D] = eig(L)` gives you** (L is 10 × 10):
> - **W** (10 × 10): each **column** is one eigenvector wᵢ.
> - **D** (10 × 10): a diagonal matrix with the eigenvalues λᵢ on its diagonal and zeros everywhere else. `diag(D)` pulls them out as a 10 × 1 list.
> - They pair up by position: column i of W goes with D(i,i). That is why Step 2 reorders W with the same `idx` it uses to sort the λ's.
> - A 10 × 10 symmetric matrix has 10 eigenvalues and 10 orthonormal eigenvectors.
>
> **Every shape in the code:**
>
> | Thing | Shape | What it is |
> |---|---|---|
> | X0, X | 16384 × 10 | 10 photos, one per column (X is the centred version) |
> | m | 16384 × 1 | the mean face |
> | L = XᵀX/(n−1) | (10×16384)(16384×10) = **10 × 10** | the small matrix |
> | C = XXᵀ/(n−1) | (16384×10)(10×16384) = **16384 × 16384** | the huge covariance (never built) |
> | W | 10 × 10 | eigenvectors of L, one per column |
> | wᵢ | 10 × 1 | one eigenvector of L: *how much of each photo to mix* |
> | λ (`lam`) | 10 × 1 | eigenvalues, largest first |
> | uᵢ = X wᵢ | (16384×10)(10×1) = **16384 × 1** | one eigenface (an image) |
> | U | 16384 × 9 | eigenfaces 1–9, one per column |
> | scores Uᵀ(x−m) | (9×16384)(16384×1) = **9 × 1** | how much of each eigenface is in one photo |
>
> **Why u = Xw is an image:** w has 10 numbers, one weight per photo. X w adds up the 10 centred photos using those weights. So an eigenface is literally a **weighted mix of your 10 photos**. Eigenvectors of the small L are recipes, and multiplying by X turns each recipe into a 16384-pixel picture.

```matlab
U = X * W(:, 1:n-1);                 % u = X w   (turns a 10-vector into an image)
U = U ./ sqrt(sum(U.^2, 1));         % scale each eigenface to length 1
```
- Multiplying by X turns each small eigenvector w into an eigenface image u.
- **Why divide by the length:** ‖Xw‖ = √((n−1)λ), which is not 1. Projections only work with unit vectors.
- **Why keep only 9:** centring makes the 10 columns sum to zero, so X has rank at most 9. The 10th eigenvalue is 0 and Xw₁₀ = 0. Dividing that by its length would mean dividing by zero.

### Step 5: how many eigenfaces? (lines 44–46)
- **% variance** of eigenface i is λᵢ / Σλ.
- **k_T** is the smallest k whose cumulative variance is at least T.
- **Yours:** cumulative variance is 89.96 % at k = 4 and **93.53 % at k = 5**, so **k_T = 5**.

### Step 6: scores (line 49)
- zᵢ = Uᵀ(xᵢ − m) is "how much of each eigenface is in photo i".
- These scores make **Table 2**, which is the evidence for Q1.

### Step 7: held-out photos and the residual (lines 54–60)
H1 (a new lighting direction) and S2 (a second smile) were **not used** to build the eigenfaces. For each of them:

**1. Centre the photo the same way as the training photos:**

$$
\mathbf{y} = \mathbf{x} - \mathbf{m} \qquad (16384 \times 1)
$$

**2. Project it onto the first $k$ eigenfaces.** Here $U_k = [\mathbf{u}_1, \dots, \mathbf{u}_k]$ is $16384 \times k$.

$$
\mathbf{z} = U_k^{\mathsf T}\mathbf{y} \quad (k \times 1,\ \text{the scores}), \qquad
\hat{\mathbf{y}} = U_k\,\mathbf{z} = U_k U_k^{\mathsf T}\mathbf{y} \quad (16384 \times 1,\ \text{the rebuilt image})
$$

- $\mathbf{z}$ answers "how much of each eigenface is in this photo?"
- $\hat{\mathbf{y}} = z_1\mathbf{u}_1 + \dots + z_k\mathbf{u}_k$ rebuilds the photo from those amounts. Because the $\mathbf{u}_i$ are orthonormal, this is the closest you can get to $\mathbf{y}$ using only those $k$ eigenfaces.

**3. Measure what's left over:**

$$
\text{residual}(k) = \frac{\lVert \mathbf{y} - U_k U_k^{\mathsf T}\mathbf{y} \rVert}{\lVert \mathbf{y} \rVert}
= \frac{\text{length of the part the eigenfaces miss}}{\text{length of the whole (centred) photo}}
$$

- $0$ means the eigenfaces rebuild the photo perfectly.
- $1$ means the eigenfaces explain nothing.
- It can only go **down** as $k$ grows, because adding eigenfaces never makes the fit worse. That is the shape of the curves in Figure 2.

**Why subtract $\mathbf{m}$:** the eigenfaces only describe *differences from the mean face*, $\mathbf{x}_i - \mathbf{m}$. The test photo has to be in the same form, or you're comparing different things. Your C = 4 experiment shows what happens otherwise (Section 4).

**Your numbers (Figure 2):**

| | $\lVert \mathbf{y} \rVert$ | residual at $k = 1$ | residual at $k_T = 5$ | residual at $k = 9$ |
|---|---|---|---|---|
| H1 (new lighting) | 19.27 | 0.969 | **0.8849** | 0.865 |
| S2 (second smile) | 14.22 | 0.974 | **0.9287** | 0.906 |

Both stay high: about 90 % of each photo's difference from the mean is *not* captured. The smile is always the worse of the two.

### Step 8: recognition with `nearest()` (lines 65–66, 73–79)
- Every training photo becomes a point (its score vector), and so does the held-out photo.
- The code picks the training photo **closest in Euclidean distance**.
- It does this twice:
  - with eigenfaces **1..k_T** (1–5)
  - with eigenfaces **4–9**, discarding the first three. This is a classic trick, used on the assumption that "the first 3 eigenfaces are lighting, so throw them away".

### cw2_figures.m: the independent check in Table 1
It also computes `svd(X)`. Since σᵢ = ‖Xwᵢ‖, we get **σᵢ²/(n−1) = λᵢ**. If those two columns of Table 1 match, Step 2 is confirmed by a completely different method.

---

## 4. Your experiment: C = 4

**The change (line 55 of [cw2_explore.m](submission/cw2_explore.m)):** stop subtracting m from H1 and S2.
```matlab
Y = load_faces({'H1','S2'});   % was:  ... - m
```

**How to predict what changes.** Ask: *which steps use the thing I changed?*
- Steps 1–6 use only the training photos, so **λ, k_T and the scores stay the same**. ✅ Table 4 shows identical numbers.
- Steps 7–8 use Y, so **the residuals and the nearest photos change**. ✅ They did.

**What went wrong:**
- The training points are measured *from the mean face*: they sit around 0.
- The un-centred H1 and S2 carry the mean face with them, so every score is shifted by **Uᵀm**.
- On eigenfaces 4–9, raw H1's scores are (−20.03, 1.57, −14.28, …) and Uᵀm is (−19.50, 2.22, −15.59, …). They are almost the same, so **both photos land on the mean's position**.
- That is why H1 and S2 get the same answer (N6), even though one is a lighting change and one is a smile.

**The residual trap:**
- The residual *looks* better: 0.8849 → 0.849.
- But the denominator jumped from ‖H1−m‖ = 19.27 to ‖H1‖ = 54.83.
- The actual unexplained amount grew from **17.1 to 46.6**.

> **Lesson:** a ratio can improve while the thing you care about gets worse. Always check the numerator and the denominator separately.

---

## 5. The questions: what they want, and how to answer

A good answer follows the same pattern for every question:

> **Claim → mechanism (maths or code) → your numbers (2 or more) → conclusion**

The 18–20 band needs "correct reasoning plus at least two of your own numbers or figures".

### Q1. Lighting or expression? (20 marks)

**Asks:** which eigenfaces capture lighting, and which capture expression? Use Table 2 and Figure 1.

**How to read Table 2:**
- **A lighting eigenface** has big scores on the N photos lit by particular lamps, and the 4 E photos score about the same as each other. They are all front-lit, so the eigenface can't tell them apart.
- **An expression eigenface** separates the E photos from the neutral, front-lit N5 and N6.

**Your answer:**

| Eigenface | Biggest scores | So it is |
|---|---|---|
| u₁ (41 %) | N1 = 24.13, every other photo near −3 | left lamp plus N1's head shift (lighting) |
| u₂ (22 %) | N3 = +14.81, N2 = −8.63 | lamp above vs. not (lighting) |
| u₃ (17 %) | N2 and N3 positive, all E's about −4 | oblique vs. front lamp (lighting) |
| u₄ (10 %) | N4 = 10.45 | lamp below (lighting) |
| u₅ (3.6 %) | N6 = +5.26, N5 = −4.83 | lamp off vs. on (lighting) |
| **u₆ (3.2 %)** | **E2 = +4.18, E1 = +2.30 vs. N5 and N6 about −3.7** | **expression** (Figure 1 shows the mouth edges) |

**Conclusion:** lighting accounts for 93.5 % of the variance, so all k_T = 5 eigenfaces are lighting.

### Q2. Did the eigenspace recognise your smile? (20 marks)

**Asks:** use Table 3, the residuals and Step 8. What changed when the first 3 eigenfaces were discarded? Link to Q1 and CW1.

**How to answer:** explain what `nearest` compares, then state what happened, then explain *why* using Q1.

**Your answer:**
- **With eigenfaces 1–5, S2 → E2 (mouth open), not E1 (the smile).** It is a near miss: the distance to E2 is 0.97 and to E1 is 1.29.
  - It got the *lighting* right: S2 went to the front-lit group, and N5 is much further away at 5.98.
  - It got the *expression* wrong, because eigenfaces 1–5 are lighting eigenfaces and E1–E4 score almost identically on them.
- **The residual for S2 is 0.9287.** 93 % of S2's difference from the mean is outside the eigenspace. Even at k = 9 it is still 0.906, so the smile is barely captured.
- **With eigenfaces 4–9, both photos → N1. Recognition got *worse*.**
  - Discarding 3 eigenfaces assumes lighting lives in the first 3. CW1 suggested that (lighting is about 3-dimensional).
  - In your photos, though, u₄ and u₅ are still lighting.
  - N1 sits at the origin on eigenfaces 4–9 (all its variation was in u₁), so it wins by default.

**Link to CW1:** in CW1 the smile residual was concentrated at the mouth. Expression is a small signal that a lighting-dominated basis cannot represent.

### Q3. The small-matrix trick (15 marks)

**Asks:** a short proof, why some eigenvalues are non-zero, which code lines rely on it, and confirmation from Table 1.

**The proof (learn this — it's only 3 lines):**
```
Lw = λw   →  (1/(n−1)) XᵀX w = λ w
multiply on the left by X:  (1/(n−1)) XXᵀ (Xw) = λ (Xw)   →  C(Xw) = λ(Xw)  ✔
‖Xw‖² = wᵀXᵀXw = (n−1) wᵀLw = (n−1) λ wᵀw = (n−1)λ        (using ‖w‖ = 1)  ✔
```
So Xw is a genuine (non-zero) eigenvector only when λ ≠ 0.

**Zero vs. non-zero eigenvalues:**
- After centring, the columns sum to zero: X·**1** = 0.
- So **1**/√10 is an eigenvector with λ = 0. Your w₁₀ has every entry equal to 0.3162 = 1/√10, and λ₁₀ = −8×10⁻¹⁶ (zero up to round-off).
- The other 9 eigenvalues are non-zero because your 10 photos really are different. That makes rank = 9.

**Code lines that rely on this:**
- line 26 builds L
- line 27 calls eig on the symmetrised L
- line 40 computes u = Xw and drops w₁₀
- line 41 divides by √((n−1)λ)

**Table 1 check:**
- λᵢ = σᵢ²/(n−1) to every printed digit (75.3828 = 75.3828).
- Row 10: both values are about 0.

### Q4. Code review of your experiment (20 marks)

**Asks:** state C and the line you changed. Predict what should change and what should stay the same. Check against Table 4. Explain what the original line protects against.

**How to answer:** this is exactly Section 4 above:
1. The change (line 55, no `- m`).
2. The prediction (Steps 1–6 unaffected, Steps 7–8 affected).
3. The evidence from Table 4:
   - λ₁ = 75.38, k_T = 5 and N1 on u₁ = 24.13 are unchanged.
   - The residuals changed: 0.8849 → 0.849 and 0.9287 → 0.8773.
   - The nearest photos changed: E3/E2 → N1/N6, and N6/N6 on eigenfaces 4–9.
4. The why: the Uᵀm shift, and the residual-ratio trap.
5. What the original line does: it puts the test photos in the same coordinate system as the training photos (origin = mean face). Without it, every comparison is dominated by the mean face.

**Important:** Q4 must be about *your* C. An answer about a different C is capped at 10/20.

---

## 6. Traps to avoid
- **Generic answers.** "u₁ is usually lighting" gets the 7–11 band. You need *your* scores.
- **Forgetting the evidence rule.** Every answer needs your own numbers.
- **Typing the analysis.** That triggers the 30/100 cap. It must be handwritten.
- **Editing cw2_main.m.** It is re-run at marking. Make changes only in cw2_explore.m.
- **Going over two pages.** Anything past page 2 isn't read.
- **Saying "the residual improved" in Q4.** It didn't; only the denominator changed.

---

## 7. Self-test (answers are hidden in the dropdowns)

<details><summary>1. Why does centring create a zero eigenvalue?</summary>
The centred columns sum to 0, so X·1 = 0. That gives L·1 = 0, so λ = 0 with w = 1/√n.
</details>

<details><summary>2. Why not compute C = XXᵀ/(n−1) directly?</summary>
It is 16384×16384 (about 2 GB) and has at most 9 non-zero eigenvalues. The 10×10 L gives the same non-zero eigenvalues, and u = Xw gives the eigenvectors.
</details>

<details><summary>3. How do you tell a lighting eigenface from an expression one in Table 2?</summary>
On a lighting eigenface, the E1–E4 scores are almost equal (they are all front-lit), while the N photos with particular lamps have big scores. An expression eigenface separates the E photos from the neutral front-lit N5 and N6.
</details>

<details><summary>4. Why did discarding eigenfaces 1–3 fail for you?</summary>
Lighting also lives in u₄ (lamp below) and u₅ (lamp on/off). N1 sits at the origin on eigenfaces 4–9, so the nearly empty S2 projection matched N1.
</details>

<details><summary>5. With C = 4, which Table 4 rows must stay the same, and why?</summary>
λ, k_T and the training scores stay the same, because they come from Steps 1–6, which use only the training photos. The residuals and nearest photos change.
</details>

<details><summary>6. Does flipping the sign of an eigenface change the nearest-photo result?</summary>
No. The training and test scores flip together, so the distances are unchanged.
</details>
