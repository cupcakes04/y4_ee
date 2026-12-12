"""Python replica of cw_params + cw2_main + cw2_figures (tables only) + cw2_explore variants.
For study only: the submitted results must come from MATLAB."""
import sys, numpy as np
from PIL import Image

ID = 20617556
FACES = sys.argv[1]

# ---- cw_params: MATLAB rng(seed,'twister') + rand == numpy RandomState(seed).random_sample
rs = np.random.RandomState(ID)
randi = lambda imax: int(np.ceil(rs.random_sample() * imax))
letters = 'ACDEFHJKLMNPRTUVWXY3479'
code = ''.join(letters[randi(len(letters)) - 1] for _ in range(4))
T1 = [99.0, 99.3, 99.5, 99.7, 99.9][randi(5) - 1]
T = [80, 85, 90, 95][randi(4) - 1]
C = randi(4)
print(f'code={code} CW1 T={T1} CW2 T={T} C={C}')

train = ['N1','N2','N3','N4','N5','N6','E1','E2','E3','E4']
def load(labels):
    A = np.zeros((128*128, len(labels)))
    for i, l in enumerate(labels):
        im = Image.open(f'{FACES}/{l}.png')
        assert im.mode == 'L', im.mode
        x = np.asarray(im, dtype=float) / 255.0
        A[:, i] = x.flatten(order='F')       # MATLAB column-major x(:)
    return A

def run(change=0):
    X0 = load(train); n = X0.shape[1]
    m = X0.mean(axis=1, keepdims=True)
    X = X0 if change == 1 else X0 - m
    L = X.T @ X / (n - 1)
    lam, W = np.linalg.eigh((L + L.T) / 2)
    idx = np.argsort(lam)[::-1]; lam = lam[idx]; W = W[:, idx]
    for i in range(n):
        j = np.argmax(np.abs(W[:, i]))
        if change == 2:
            if W[j, i] > 0: W[:, i] = -W[:, i]
        elif W[j, i] < 0: W[:, i] = -W[:, i]
    U = X @ W[:, :n-1]
    if change != 3: U = U / np.sqrt((U**2).sum(0))
    cum = np.cumsum(lam) / lam.sum()
    kT = int(np.argmax(cum >= T/100)) + 1
    Yr = load(['H1', 'S2'])
    Y = Yr if change in (1, 4) else Yr - m
    res = np.zeros((2, n-1))
    for k in range(1, n):
        Uk = U[:, :k]
        for c in range(2):
            y = Y[:, c]; res[c, k-1] = np.linalg.norm(y - Uk @ (Uk.T @ y)) / np.linalg.norm(y)
    def nearest(Uk):
        Z = Uk.T @ X; z = Uk.T @ Y
        return [train[int(np.argmin(((Z - z[:, [c]])**2).sum(0)))] for c in range(2)]
    return dict(X=X, m=m, U=U, lam=lam, cum=cum, kT=kT, res=res,
                sc6=U[:, :6].T @ X, nn=nearest(U[:, :kT]), nn_d3=nearest(U[:, 3:n-1]))

R = run()
n = 10
sig2 = np.linalg.svd(R['X'], compute_uv=False)**2 / (n - 1)
pct = 100 * R['lam'] / R['lam'].sum()
np.set_printoptions(linewidth=200)
print(f"kT = {R['kT']}")
print('Table 1: i lambda %var cum% sig2')
for i in range(n):
    print(f"{i+1:2d} {R['lam'][i]:.6g} {pct[i]:.6g} {100*R['cum'][i]:.6g} {sig2[i]:.6g}")
print('Table 2: scores (rows u1..u6, cols', train, ')')
for i in range(6):
    print(f'u{i+1}', ' '.join(f'{v:8.3f}' for v in R['sc6'][i]))
print('Table 3: H1', R['nn'][0], R['nn_d3'][0], '| S2', R['nn'][1], R['nn_d3'][1])
print('res H1', np.round(R['res'][0], 4)); print('res S2', np.round(R['res'][1], 4))

def t4(R):
    k = R0['kT']
    return [R['lam'][0], R['lam'][1], R['lam'][2], R['lam'][-1], R['kT'],
            R['sc6'][0, 0] if 'sc6' in R else None, R['sc6'][1, 0], R['sc6'][2, 0],
            R['res'][0, k-1], R['res'][1, k-1], *R['nn'], *R['nn_d3']]
R0 = R
for c in (1, 2, 3, 4):
    R2 = run(c)
    print(f'--- Table 4 preview C={c}' + ('  <== yours' if c == C else ''))
    for a, b in zip(t4(R0), t4(R2)):
        f = lambda v: v if isinstance(v, str) else f'{v:.4g}'
        print(f'   {f(a):>12} {f(b):>12}')
np.save(sys.argv[2], dict(U=R['U'][:, :6], m=R['m']), allow_pickle=True)
