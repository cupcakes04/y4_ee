# B6 Independent Component Analysis (ICA): worked examples

**What this page is for:** worked calculations with every step written out. Read an example, cover the solution, then redo it on paper.
**Concepts and gaps** live in the lab: `B6_ica_lab.html`, in the same folder. Progress is tracked in [`progress.md`](progress.md).

<details>
<summary>Note: sources</summary>

- B6 is 10 slides. Its only worked numbers are: the independence example (sl.4), the kurtosis of a sine and of a uniform (sl.6), the CLT kurtosis values (sl.5) and the sine + sawtooth example (sl.8). Parts 1, 3a–b, 4a and 7 use those, verbatim.
- **Parts 2, 3c–e, 4b, 5 and 6 use invented numbers** (tagged). The slides give the 3 ICA steps (sl.7) but never run them on numbers you could do by hand, so Part 5 builds a 4-point example where everything comes out exact.
- No practical or example sheet for B6 is in the repo. If you have one, drop it into `drills/` and its questions replace the invented ones.
- Every number was recomputed with sympy/numpy (2026-12-17). Part 7's eigen working is rounded to 4 dp at each step, so its last digit can differ by 1 from the computer's.

</details>

<details>
<summary>Note: the words</summary>

| Word on the slides | What it means | Where you've seen it |
|---|---|---|
| source s | an original signal (a voice). Unknown | — |
| mixture x = A s | what a sensor records: a weighted sum of the sources | B2's X = Bx, but with B unknown |
| blind | neither s nor A is known | — |
| unmixing W | what ICA finds; y = W x ≈ s | ideally A⁻¹ |
| E{·} | expectation = the average. For data: (1/N)Σ. **÷N, not ÷(N−1)** | B1's ÷N covariance |
| independent | p(s₁, s₂) = p₁(s₁)p₂(s₂): knowing one tells you nothing about the other | — |
| uncorrelated | cov = 0: no straight-line link only | B4: PCA output is uncorrelated |
| kurtosis | E{y⁴}/(E{y²})² − 3 for zero-mean y. 0 = Gaussian | — |
| sub- / super-Gaussian | kurtosis < 0 (flat-topped) / > 0 (sharp peak, long tails) | — |
| whitening | rotate to PCs then ÷√λ, so cov = I | B4 sl.41–45 |
| E, D | eigenvectors (columns) and eigenvalues of cov(x) | B4's PCs and λ |
| FastICA | repeat w ← E{z(wᵀz)³} − 3w, normalise, until w stops moving | — |

</details>

## Recipe card

| Step | Formula | Slide |
|---|---|---|
| Model | x = A s, both unknown. Find W with y = W x ≈ s | sl.2 |
| Independence test | E{g(s₁)h(s₂)} = E{g(s₁)}E{h(s₂)} for **every** g, h. One failure ⇒ dependent | sl.4 |
| Kurtosis | centre y, then kurt = E{y⁴}/(E{y²})² − 3 | sl.6 |
| Known values | square −2, sine −1.5, uniform/sawtooth −1.2, Gaussian 0, Laplacian +3 | sl.6 |
| ① Centre | x ← x − mean(x) | sl.7 |
| ② Whiten | C = cov(x), eig → E, D. **z = D^(−1/2) Eᵀ x**. Check cov(z) = I | sl.7 |
| ③ Rotate | w = (cos θ, sin θ). y₁ = wᵀz = cos θ·z₁ + sin θ·z₂. Pick θ with the **largest \|kurt(y₁)\|** | sl.7–8 |
| Unmixing matrix | W = R(θ) D^(−1/2) Eᵀ, R(θ) = [cos θ sin θ; −sin θ cos θ] | sl.8 (added in matrix form) |
| FastICA | w ← E{z (wᵀz)³} − 3w, then w ← w/‖w‖ | sl.7 |
| Limits | order, sign, scale not recoverable; at most one Gaussian source | sl.7 |

---

## Part 1: independent vs uncorrelated (sl.4)

### 1a. s₁ is uniform on [−1, 1] and s₂ = s₁². Show that cov(s₁, s₂) = 0 but s₁, s₂ are not independent.

**Solution**

The uniform pdf on [−1, 1] is ½. Moments:

$$E\{s_1^n\} = \frac12\int_{-1}^{1} s^n\,ds = \begin{cases}\dfrac{1}{n+1} & n \text{ even}\\[4pt] 0 & n \text{ odd}\end{cases}$$

| moment | value |
|---|---|
| E{s₁} | 0 |
| E{s₁²} | 1/3 |
| E{s₁³} | 0 |
| E{s₁⁴} | 1/5 |
| E{s₂} = E{s₁²} | 1/3 |

**Covariance** (the g = h = identity test):

$$\text{cov}(s_1,s_2) = E\{s_1 s_2\} - E\{s_1\}E\{s_2\} = E\{s_1^3\} - 0\cdot\tfrac13 = 0 - 0 = \boxed{0}$$

So they're **uncorrelated**. PCA would see nothing to fix.

**Independence test with g = h = (·)²:**

- Left: E{s₁² · s₂} = E{s₁² · s₁²} = E{s₁⁴} = **1/5**
- Right: E{s₁²} · E{s₂} = (1/3)(1/3) = **1/9**

$$\tfrac15 \neq \tfrac19 \;\Rightarrow\; \boxed{\text{dependent}}$$

<details>
<summary>Note: why one failing g, h is enough</summary>

Independence promises the product rule for **every** g and h. So a single pair that breaks it proves dependence. Proving independence needs the pdf to split, p(s₁, s₂) = p₁(s₁)p₂(s₂); no finite list of g, h tests can show that. In exam terms: to show "dependent", find one counterexample; g = h = (·)² is the usual one to try first.

</details>

---

## Part 2: the same test on a discrete variable <span>(invented)</span>

### 2a. s₁ takes the values −1, 0, 1, each with probability 1/3. s₂ = s₁². Uncorrelated? Independent?

**Solution**

| s₁ | s₂ = s₁² | s₁s₂ = s₁³ | s₁² | s₁²s₂ = s₁⁴ |
|---|---|---|---|---|
| −1 | 1 | −1 | 1 | 1 |
| 0 | 0 | 0 | 0 | 0 |
| 1 | 1 | 1 | 1 | 1 |
| **average** | **2/3** | **0** | **2/3** | **2/3** |

E{s₁} = (−1 + 0 + 1)/3 = 0.

- cov = E{s₁s₂} − E{s₁}E{s₂} = 0 − 0 · (2/3) = **0** → uncorrelated.
- g = h = (·)²: E{s₁²s₂} = **2/3**, E{s₁²}E{s₂} = (2/3)(2/3) = **4/9**. 2/3 ≠ 4/9 → **dependent**.

Plain check: if you're told s₁ = 0, you know s₂ = 0 for certain. Knowing one tells you about the other, so they can't be independent.

---

## Part 3: kurtosis by hand (sl.6)

### 3a. Sine wave y = sin θ over a whole period (sl.6).

**Solution**

$$\sin^2\theta = \frac{1-\cos2\theta}{2} \;\Rightarrow\; E\{\sin^2\} = \frac12 \quad(\cos 2\theta \text{ averages to } 0)$$

$$\sin^4\theta = \left(\frac{1-\cos2\theta}{2}\right)^2 = \frac{1 - 2\cos2\theta + \cos^2 2\theta}{4} \;\Rightarrow\; E\{\sin^4\} = \frac{1 - 0 + \tfrac12}{4} = \frac38$$

$$\text{kurt} = \frac{3/8}{(1/2)^2} - 3 = \frac{3/8}{1/4} - 3 = \frac32 - 3 = \boxed{-1.5}$$

The mean of a sine over a whole period is 0, so no centring needed.

### 3b. Uniform on [−a, a] (sl.6).

**Solution**

pdf = 1/(2a).

$$E\{y^2\} = \frac{1}{2a}\int_{-a}^{a} y^2\,dy = \frac{1}{2a}\cdot\frac{2a^3}{3} = \frac{a^2}{3}, \qquad E\{y^4\} = \frac{1}{2a}\cdot\frac{2a^5}{5} = \frac{a^4}{5}$$

$$\text{kurt} = \frac{a^4/5}{a^4/9} - 3 = \frac95 - 3 = \boxed{-1.2}$$

a cancels: kurtosis ignores scale. A sawtooth spends equal time at every level, so it has the same value (sl.6 table).

### 3c. Square wave y = ±a, half the time each <span>(added)</span>.

**Solution**

y² = a² always, so E{y²} = a² and E{y⁴} = a⁴.

$$\text{kurt} = \frac{a^4}{(a^2)^2} - 3 = 1 - 3 = \boxed{-2}$$

This is the lowest possible kurtosis (sl.6 table's −2.0).

### 3d. Data y = [−2, −1, 0, 1, 2] <span>(invented)</span>.

**Solution**

Mean = 0/5 = 0, already centred.

| y | y² | y⁴ |
|---|---|---|
| −2 | 4 | 16 |
| −1 | 1 | 1 |
| 0 | 0 | 0 |
| 1 | 1 | 1 |
| 2 | 4 | 16 |
| **Σ** | **10** | **34** |

E{y²} = 10/5 = **2**, E{y⁴} = 34/5 = **6.8**.

$$\text{kurt} = \frac{6.8}{2^2} - 3 = 1.7 - 3 = \boxed{-1.3}$$

Flat-ish (sub-Gaussian): five evenly spaced values look like a coarse uniform, close to −1.2.

### 3e. Data y = [0, 1, 2, 3, 4] <span>(invented)</span>. Same kurtosis as 3d?

**Solution**

The formula is for **zero-mean** y, so centre first. Mean = 10/5 = 2, and y − 2 = [−2, −1, 0, 1, 2]: exactly 3d. So kurt = **−1.3**.

<details>
<summary>Note: what goes wrong if you forget to centre</summary>

Raw: E{y²} = (0+1+4+9+16)/5 = 6, E{y⁴} = (0+1+16+81+256)/5 = 70.8. 70.8/36 − 3 = −1.033. Wrong. That's why step ① of ICA (sl.7) is centring.

</details>

### 3f. Laplacian (sl.6's "speech", +3). Reference only.

pdf = e^(−|y|/b)/(2b). Then E{y²} = 2b², E{y⁴} = 24b⁴ (sympy), so kurt = 24b⁴/(4b⁴) − 3 = 6 − 3 = **+3**. A sharp peak at 0 plus long tails: speech is mostly near-silence with occasional loud bursts.

---

## Part 4: mixing pushes kurtosis to 0 (CLT, sl.5)

### 4a. sl.5 says the sum of 1, 2, 4 independent uniforms has kurtosis −1.2, −0.6, −0.3. Where does that pattern come from?

**Solution**

Formula (derivation below, added): for **independent**, zero-mean, variance-1 sources u₁, u₂ with kurtosis k₁, k₂,

$$\boxed{\text{kurt}(a\,u_1 + b\,u_2) = \frac{a^4 k_1 + b^4 k_2}{(a^2+b^2)^2}}$$

For n equal copies (all weights 1, all kurtosis k), the top is n·k and the bottom is n², so kurt = **k/n**.

| n | k/n | sl.5 |
|---|---|---|
| 1 | −1.2/1 = −1.2 | −1.2 ✓ |
| 2 | −1.2/2 = −0.6 | −0.6 ✓ |
| 4 | −1.2/4 = −0.3 | −0.3 ✓ |

<details>
<summary>Note: derivation of the mixing formula (skippable)</summary>

E{(a u₁ + b u₂)⁴} = a⁴E{u₁⁴} + 4a³b E{u₁³u₂} + 6a²b² E{u₁²u₂²} + 4ab³ E{u₁u₂³} + b⁴E{u₂⁴}.

Independence lets each cross-term split: E{u₁³u₂} = E{u₁³}E{u₂} = 0 (zero mean), same for E{u₁u₂³}, and E{u₁²u₂²} = 1·1 = 1. With E{u⁴} = k + 3:

E{y⁴} = a⁴(k₁+3) + 6a²b² + b⁴(k₂+3) = a⁴k₁ + b⁴k₂ + 3(a² + b²)². And E{y²} = a² + b². Divide and subtract 3.

</details>

### 4b. Mix two square waves <span>(invented, reused in Part 5)</span>. s₁ = [1, 1, −1, −1], s₂ = [1, −1, 1, −1], x₁ = 2s₁ + s₂. Find kurt(x₁) directly and with the formula.

**Solution**

x₁ = 2s₁ + s₂ = [2+1, 2−1, −2+1, −2−1] = **[3, 1, −1, −3]**. Mean 0.

| x₁ | x₁² | x₁⁴ |
|---|---|---|
| 3 | 9 | 81 |
| 1 | 1 | 1 |
| −1 | 1 | 1 |
| −3 | 9 | 81 |
| **Σ** | **20** | **164** |

E{x₁²} = 20/4 = 5, E{x₁⁴} = 164/4 = 41.

$$\text{kurt}(x_1) = \frac{41}{5^2} - 3 = 1.64 - 3 = \boxed{-1.36}$$

Formula (sources have variance 1 and k = −2; a = 2, b = 1):

$$\frac{2^4(-2) + 1^4(-2)}{(4+1)^2} = \frac{-32-2}{25} = -1.36 \;✓$$

The sources sit at −2; the mixture at −1.36 is closer to 0.

<details>
<summary>Note: sl.8's mixtures don't quite follow this formula</summary>

sl.8: x₁ = s₁ + 0.7s₂ (sine, sawtooth) has kurt −0.80. The formula would give −0.93. The difference is because that sine and sawtooth are **not exactly independent**: sin³(4 Hz) has a 12 Hz part and the 3 Hz sawtooth has a 12 Hz harmonic, so E{u₁³u₂} = 0.096 instead of 0. Putting that term back in gives −0.80 (numpy). The slide's conclusion still holds. More in lab panel 5.

</details>

---

## Part 5: the 3 ICA steps on 4 points <span>(invented)</span>

### 5a. Sources s₁ = [1, 1, −1, −1], s₂ = [1, −1, 1, −1] (two square waves; every (±1, ±1) combination appears once, so they're independent). Mixing A = [2 1; 1 2]. ICA is given only x. Recover the sources.

**Setup: the mixtures x = A s**

$$\mathbf x = \begin{bmatrix}2&1\\1&2\end{bmatrix}\begin{bmatrix}s_1\\s_2\end{bmatrix} \Rightarrow x_1 = 2s_1 + s_2,\quad x_2 = s_1 + 2s_2$$

| sample | s₁ | s₂ | x₁ = 2s₁ + s₂ | x₂ = s₁ + 2s₂ |
|---|---|---|---|---|
| 1 | 1 | 1 | 3 | 3 |
| 2 | 1 | −1 | 1 | −1 |
| 3 | −1 | 1 | −1 | 1 |
| 4 | −1 | −1 | −3 | −3 |

From here on, pretend you only have the x columns.

**Step ① centre.** mean(x₁) = (3+1−1−3)/4 = 0, mean(x₂) = (3−1+1−3)/4 = 0. Already centred.

**Step ② whiten.**

Covariance, C = (1/N) Σ x xᵀ:

| sample | x₁² | x₁x₂ | x₂² |
|---|---|---|---|
| 1 | 9 | 9 | 9 |
| 2 | 1 | −1 | 1 |
| 3 | 1 | −1 | 1 |
| 4 | 9 | 9 | 9 |
| **Σ** | **20** | **16** | **20** |

$$\mathbf C = \frac14\begin{bmatrix}20&16\\16&20\end{bmatrix} = \begin{bmatrix}5&4\\4&5\end{bmatrix}$$

Eigenvalues:

$$\det(\mathbf C - \lambda\mathbf I) = (5-\lambda)^2 - 16 = 0 \;\Rightarrow\; 5 - \lambda = \pm4 \;\Rightarrow\; \lambda = 1,\ 9$$

Eigenvectors:

- λ = 1: (C − I)e = [4 4; 4 4]e = 0 ⇒ e₁ + e₂ = 0 ⇒ **e = (1, −1)/√2**
- λ = 9: (C − 9I)e = [−4 4; 4 −4]e = 0 ⇒ e₁ = e₂ ⇒ **e = (1, 1)/√2**

$$\mathbf E = \frac{1}{\sqrt2}\begin{bmatrix}1&1\\-1&1\end{bmatrix},\qquad \mathbf D = \begin{bmatrix}1&0\\0&9\end{bmatrix}$$

Whitening matrix:

$$\mathbf D^{-1/2}\mathbf E^{\mathsf T} = \begin{bmatrix}1&0\\0&\tfrac13\end{bmatrix}\cdot\frac{1}{\sqrt2}\begin{bmatrix}1&-1\\1&1\end{bmatrix} = \frac{1}{\sqrt2}\begin{bmatrix}1&-1\\ \tfrac13&\tfrac13\end{bmatrix}$$

So z₁ = (x₁ − x₂)/√2 and z₂ = (x₁ + x₂)/(3√2).

| sample | x | z₁ = (x₁ − x₂)/√2 | z₂ = (x₁ + x₂)/(3√2) |
|---|---|---|---|
| 1 | (3, 3) | 0/√2 = 0 | 6/(3√2) = √2 |
| 2 | (1, −1) | 2/√2 = √2 | 0 |
| 3 | (−1, 1) | −2/√2 = −√2 | 0 |
| 4 | (−3, −3) | 0 | −6/(3√2) = −√2 |

Check cov(z) = I:

- E{z₁²} = (0 + 2 + 2 + 0)/4 = 1 ✓
- E{z₂²} = (2 + 0 + 0 + 2)/4 = 1 ✓
- E{z₁z₂} = (0 + 0 + 0 + 0)/4 = 0 ✓

The 4 whitened points sit at (0, ±√2) and (±√2, 0): a **diamond**. That's lab panel 4's picture with 4 points.

Kurtosis so far: z₁ = [0, √2, −√2, 0] gives E{z₁²} = 1, E{z₁⁴} = (0+4+4+0)/4 = 2, kurt = 2/1² − 3 = **−1**. Same for z₂. Sources −2, mixtures −1.36, whitened −1: **whitening alone doesn't separate them**.

**Step ③ rotate.** y₁ = cos θ·z₁ + sin θ·z₂ at each sample, then kurtosis.

| θ | y₁ at samples 1–4 | E{y₁²} | E{y₁⁴} | kurt |
|---|---|---|---|---|
| 0° | 0, √2, −√2, 0 | 1 | (4+4)/4 = 2 | **−1** |
| 30° | √2/2, √6/2, −√6/2, −√2/2 | (½+³⁄₂+³⁄₂+½)/4 = 1 | (¼+⁹⁄₄+⁹⁄₄+¼)/4 = 1.25 | **−1.75** |
| 45° | 1, 1, −1, −1 | 1 | 1 | **−2** |
| 90° | √2, 0, 0, −√2 | 1 | 2 | **−1** |
| 135° | 1, −1, 1, −1 | 1 | 1 | **−2** |

How the 45° row is made: cos 45° = sin 45° = 1/√2, so sample 1: (1/√2)(0) + (1/√2)(√2) = 1; sample 2: (1/√2)(√2) + 0 = 1; sample 3: −1; sample 4: −1.

Largest |kurt| = 2 at **θ = 45°** (and at 135°). At 45°, y₁ = [1, 1, −1, −1] = **s₁** exactly.

<details>
<summary>Note: the whole curve in one line (added)</summary>

For this data E{y₁²} = 1 at every θ and E{y₁⁴} = 2(cos⁴θ + sin⁴θ), so kurt(θ) = 2(cos⁴θ + sin⁴θ) − 3 = **−1 − sin²2θ**. It swings between −1 (θ = 0°, 90°) and −2 (θ = 45°, 135°). Lab panel 4 draws the same kind of curve for 1500 points.

</details>

### 5b. Write the unmixing matrix W at θ = 45° and check it against A.

**Solution**

W = R(θ) · D^(−1/2)Eᵀ with R(45°) = (1/√2)[1 1; −1 1]:

$$\mathbf W = \frac{1}{\sqrt2}\begin{bmatrix}1&1\\-1&1\end{bmatrix}\cdot\frac{1}{\sqrt2}\begin{bmatrix}1&-1\\ \tfrac13&\tfrac13\end{bmatrix} = \frac12\begin{bmatrix}1+\tfrac13 & -1+\tfrac13\\ -1+\tfrac13 & 1+\tfrac13\end{bmatrix} = \frac12\begin{bmatrix}\tfrac43&-\tfrac23\\-\tfrac23&\tfrac43\end{bmatrix} = \boxed{\begin{bmatrix}\tfrac23&-\tfrac13\\-\tfrac13&\tfrac23\end{bmatrix}}$$

Compare with A⁻¹ = (1/det A)[2 −1; −1 2] = (1/3)[2 −1; −1 2] = [2/3 −1/3; −1/3 2/3]. **W = A⁻¹ exactly.**

Check W A:

$$\mathbf{WA} = \begin{bmatrix}\tfrac23\cdot2 - \tfrac13\cdot1 & \tfrac23\cdot1 - \tfrac13\cdot2\\ -\tfrac13\cdot2 + \tfrac23\cdot1 & -\tfrac13\cdot1 + \tfrac23\cdot2\end{bmatrix} = \begin{bmatrix}1&0\\0&1\end{bmatrix} \;✓$$

So y = W x = W A s = s.

### 5c. Same data, but you picked θ = 135° (equally large |kurt|). What do you get?

**Solution**

R(135°) = [cos 135° sin 135°; −sin 135° cos 135°] = (1/√2)[−1 1; −1 −1].

$$\mathbf W = \frac12\begin{bmatrix}-1&1\\-1&-1\end{bmatrix}\begin{bmatrix}1&-1\\ \tfrac13&\tfrac13\end{bmatrix} = \frac12\begin{bmatrix}-\tfrac23&\tfrac43\\-\tfrac43&\tfrac23\end{bmatrix} = \begin{bmatrix}-\tfrac13&\tfrac23\\-\tfrac23&\tfrac13\end{bmatrix}$$

$$\mathbf{WA} = \begin{bmatrix}-\tfrac23+\tfrac23 & -\tfrac13+\tfrac43\\ -\tfrac43+\tfrac13 & -\tfrac23+\tfrac23\end{bmatrix} = \boxed{\begin{bmatrix}0&1\\-1&0\end{bmatrix}}$$

So y₁ = s₂ and y₂ = −s₁: the sources come out **swapped, and one is flipped**. ICA can't tell this apart from 5b, because kurtosis is the same. That's sl.7's "cannot recover the order, sign or scale".

<details>
<summary>Note: what "W ≈ A⁻¹" on sl.2 really means</summary>

ICA gives W A = (a permutation) × (a diagonal of ±scales). 5b happens to land on W A = I; 5c gives the swapped and flipped version. Both count as success. In this example the scale is 1 because the sources already have variance 1. In sl.8 they don't, so W A comes out with 1/σ on the "diagonal" (Part 7).

</details>

---

## Part 6: one FastICA step <span>(invented, continuing Part 5)</span>

### 6a. Start from w = (0.8, 0.6) on the whitened z from Part 5. Do one update w ← E{z (wᵀz)³} − 3w, then normalise.

**Solution**

z samples: (0, √2), (√2, 0), (−√2, 0), (0, −√2).

**Project:** p = wᵀz = 0.8z₁ + 0.6z₂.

| sample | z | p = wᵀz | p³ | z · p³ |
|---|---|---|---|---|
| 1 | (0, √2) | 0.6√2 | 0.216 · 2√2 = 0.432√2 | (0, 0.432·2) = (0, 0.864) |
| 2 | (√2, 0) | 0.8√2 | 0.512 · 2√2 = 1.024√2 | (1.024·2, 0) = (2.048, 0) |
| 3 | (−√2, 0) | −0.8√2 | −1.024√2 | (2.048, 0) |
| 4 | (0, −√2) | −0.6√2 | −0.432√2 | (0, 0.864) |
| **Σ** | | | | **(4.096, 1.728)** |

(Using (√2)³ = 2√2, and √2 · √2 = 2.)

E{z p³} = Σ/4 = **(1.024, 0.432)**.

**Update:**

$$\mathbf w_{\text{new}} = (1.024,\ 0.432) - 3(0.8,\ 0.6) = (1.024 - 2.4,\ 0.432 - 1.8) = (-1.376,\ -1.368)$$

**Normalise:** ‖w‖ = √(1.376² + 1.368²) = √(1.893376 + 1.871424) = √3.7648 = 1.9403.

$$\mathbf w = \frac{(-1.376,\ -1.368)}{1.9403} = \boxed{(-0.7092,\ -0.7050)}$$

That points at 225.2°, i.e. the line at **45.2°** (w and −w are the same line; the sign doesn't matter). From 36.9° to 45.2° in one step; the answer is 45°. A second step lands on 45.000° to 4 dp (sympy).

<details>
<summary>Note: what if you start at w = (1, 0)? (added)</summary>

p = z₁ = [0, √2, −√2, 0], p³ = [0, 2√2, −2√2, 0], z·p³ = (0,0), (4, 0), (4, 0), (0,0). E{z p³} = (2, 0). Update: (2, 0) − 3(1, 0) = (−1, 0) → normalised (−1, 0): the same line. **Stuck.** θ = 0° is the curve's flattest point (kurt −1, the *least* non-Gaussian direction), and FastICA's rule also stands still there. Real implementations start from a random w, and you'd almost never land exactly on it.

</details>

---

## Part 7: reading sl.8's numbers

### 7a. sl.8: s₁ = sin(2π·4t) (variance 1/2), s₂ = 3 Hz sawtooth on [−1, 1] (variance 1/3), A = [1 0.7; 0.5 1]. Predict cov(x) from A, then compare with the measured C = [0.6629 0.4829; 0.4829 0.4580] (2000 samples, ÷N, computed; not on the slide).

**Solution**

With independent sources, cov(s) = diag(1/2, 1/3), and cov(x) = A cov(s) Aᵀ (B4's S_y = A S_x Aᵀ):

- c₁₁ = 1²·(1/2) + 0.7²·(1/3) = 0.5 + 0.1633 = **0.6633**
- c₁₂ = 1·0.5·(1/2) + 0.7·1·(1/3) = 0.25 + 0.2333 = **0.4833**
- c₂₂ = 0.5²·(1/2) + 1²·(1/3) = 0.125 + 0.3333 = **0.4583**

Measured: 0.6629, 0.4829, 0.4580. Agrees to about 0.0004; the gap is the sampled signals not being perfectly uncorrelated and zero-mean.

### 7b. Whiten: eigenvalues of C = [0.6629 0.4829; 0.4829 0.4580].

**Solution**

- trace = 0.6629 + 0.4580 = 1.1209
- det = 0.6629 × 0.4580 − 0.4829² = 0.3036 − 0.2332 = 0.0704

$$\lambda = \frac{1.1209 \pm \sqrt{1.1209^2 - 4(0.0704)}}{2} = \frac{1.1209 \pm \sqrt{1.2564 - 0.2816}}{2} = \frac{1.1209 \pm 0.9873}{2}$$

$$\lambda_1 = 0.0668,\qquad \lambda_2 = 1.0541 \quad(\text{numpy: } 1.0542)$$

Eigenvector for λ₁: (C − λ₁I)e = 0, row 1: (0.6629 − 0.0668)e₁ + 0.4829e₂ = 0 ⇒ take e = (0.4829, −0.5961). Length √(0.2332 + 0.3553) = √0.5885 = 0.7671 ⇒ **e = (0.4829/0.7671, −0.5961/0.7671) = (0.6295, −0.7771)** (computer: −0.7770; 4-dp rounding).

The computer gives (4 dp):

$$\mathbf E = \begin{bmatrix}0.6295&-0.7770\\-0.7770&-0.6295\end{bmatrix},\quad \mathbf D^{-1/2}\mathbf E^{\mathsf T} = \begin{bmatrix}2.4356&-3.0064\\-0.7568&-0.6131\end{bmatrix}$$

(Row 1 = E's column 1 ÷ √0.0668; row 2 = column 2 ÷ √1.0542.)

### 7c. The θ scan peaks at 135° (sl.8). The resulting W A is [−1.4112 0.1122; 0.0926 1.7284] (computed). Which output is which source, with what sign and scale?

**Solution**

Read each row as "y = this much of s₁ + this much of s₂":

- y₁ = −1.4112 s₁ + 0.1122 s₂ ≈ **−1.41 × the sine**: the sine, **upside down** (sl.8: "y₁ comes out upside down").
- y₂ = 0.0926 s₁ + 1.7284 s₂ ≈ **1.73 × the sawtooth**.

The scales are 1/σ of each source: 1/√(1/2) = 1.414 and 1/√(1/3) = 1.732. ICA outputs always have variance 1, whatever the sources' sizes were. The small off-diagonals (0.11, 0.09) are the leftover from the sine and sawtooth not being perfectly independent (Part 4 note); the outputs still match the sources with correlation 0.998 (sl.8).

---

## Practice (answers hidden)

**P1.** <span>(invented)</span> Find the kurtosis of y = [−3, −1, 1, 3]. Sub- or super-Gaussian?

<details><summary>Answer</summary>

Mean 0. E{y²} = (9+1+1+9)/4 = 5, E{y⁴} = (81+1+1+81)/4 = 41. kurt = 41/25 − 3 = **−1.36**, sub-Gaussian. (Same numbers as Part 4b: it's the same data.)

</details>

**P2.** <span>(invented)</span> A unit-variance Laplacian source (k = +3) and a unit-variance uniform source (k = −1.2) are mixed with equal weights, y = u₁ + u₂. Kurtosis of y?

<details><summary>Answer</summary>

(1⁴·3 + 1⁴·(−1.2))/(1 + 1)² = 1.8/4 = **0.45**. Super-Gaussian, but much closer to 0 than the Laplacian's +3.

</details>

**P3.** <span>(invented)</span> s₁ uniform on [−1, 1], s₂ = |s₁|. Uncorrelated? Independent?

<details><summary>Answer</summary>

E{s₁} = 0, E{s₁s₂} = E{s₁|s₁|} = 0 (odd function) ⇒ cov = 0 − 0 = **0, uncorrelated**. g = h = (·)²: E{s₁²s₂²} = E{s₁⁴} = 1/5, but E{s₁²}E{s₂²} = (1/3)(1/3) = 1/9 ⇒ **dependent**.

</details>

**P4.** <span>(invented)</span> After an ICA run, W A = [0 −2; 0.5 0]. Which source is in each output?

<details><summary>Answer</summary>

y₁ = −2 s₂ (source 2, flipped, ×2). y₂ = 0.5 s₁ (source 1, ×½). Order swapped, sign flipped on one, scales off: all three ambiguities, and still a perfect separation.

</details>

**P5.** <span>(invented)</span> Two sources are both Gaussian. You whiten the mixtures and scan θ. What does the kurtosis curve look like, and which θ do you pick?

<details><summary>Answer</summary>

Flat at 0: every rotation of a round Gaussian cloud is still Gaussian, so no θ is better than another. You can't separate them (sl.7: "at most one source may be Gaussian"). Lab panel 4 has a Gaussian button to see this.

</details>

---

## Recall table

| Question | Answer |
|---|---|
| What does ICA assume about the sources? | independent, at most one Gaussian; A invertible |
| Why does kurtosis find the sources? | CLT: mixing pushes kurtosis towards 0, so the extreme-|kurt| direction is unmixed |
| Kurtosis formula | centre, then E{y⁴}/(E{y²})² − 3 |
| Sine / uniform / square / Gaussian / Laplacian | −1.5 / −1.2 / −2 / 0 / +3 |
| What does whitening leave? | only a rotation (cov(z) = I ⇒ z = Q s with Q orthogonal) |
| Unmixing matrix | W = R(θ) D^(−1/2) Eᵀ |
| FastICA update | w ← E{z(wᵀz)³} − 3w, then normalise |
| What ICA can't recover | order, sign, scale |
| PCA vs ICA | uncorrelated (2nd order, ranked by variance) vs independent (higher order, unranked) |
