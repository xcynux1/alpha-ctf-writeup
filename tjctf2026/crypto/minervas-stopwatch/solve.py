"""
TJCTF 2026 — crypto/minervas-stopwatch
Minerva timing side-channel on ECDSA P-256 + custom stream-cipher decrypt.

Pipeline
--------
1. Parse 1600 (h, r, s, elapsed_ns) ECDSA signatures.
2. Sort by `elapsed_ns`; the fastest signings come from nonces k_i with
   short bit-length.  Take the N fastest as biased samples.
3. Build a Boneh-Venkatesan HNP lattice (centered, integer scaled),
   reduce with LLL, read off the private scalar d from the column
   that encoded `d` in the target row.  Verify d·G == Q against the
   supplied public key.
4. Decrypt `flag.enc` with the custom stream cipher used by the
   challenge:  pt[i] = ct[i] XOR S[i],
              S = sha256(sha256(d)‖cnt) for cnt = 0, 1, 2, …
"""
import csv, hashlib
from fpylll import IntegerMatrix, LLL

# P-256 parameters
n = 0xffffffff00000000ffffffffffffffffbce6faada7179e84f3b9cac2fc632551
p_curve = 0xffffffff00000001000000000000000000000000ffffffffffffffffffffffff
a_curve = -3 % p_curve
Gx = 0x6b17d1f2e12c4247f8bce6e563a440f277037d812deb33a0f4a13945d898c296
Gy = 0x4fe342e2fe1a7f9b8ee7eb4a7c0f9e162bce33576b315ececbb6406837bf51f5
Qx = 0xa51b379a175d3a2593d698e47379becb0c1a541357bca5aa8324edf182a7ac44
Qy = 0x00c4b6868e9610c21282b31fb59d988f842fa4179ce9803c84de2501391cc656

def padd(P1, P2):
    if P1 is None: return P2
    if P2 is None: return P1
    x1, y1 = P1; x2, y2 = P2
    if x1 == x2:
        if (y1 + y2) % p_curve == 0: return None
        s = (3 * x1 * x1 + a_curve) * pow(2 * y1, -1, p_curve) % p_curve
    else:
        s = (y2 - y1) * pow(x2 - x1, -1, p_curve) % p_curve
    x3 = (s * s - x1 - x2) % p_curve
    y3 = (s * (x1 - x3) - y1) % p_curve
    return (x3, y3)

def smul(k, Pt):
    r = None; a = Pt
    while k:
        if k & 1: r = padd(r, a)
        a = padd(a, a); k >>= 1
    return r

# 1+2. Load and sort signatures by timing
sigs = []
with open('trace.csv') as f:
    for row in csv.DictReader(f):
        sigs.append({
            'h': int(row['h'], 16),
            'r': int(row['r'], 16),
            's': int(row['s'], 16),
            't': int(row['elapsed_ns']),
        })
sigs.sort(key=lambda x: x['t'])
print(f'Fastest 6 timings (ns): {[s["t"] for s in sigs[:6]]}')

# 3. HNP lattice. The 4 fastest sigs are heavily biased (k well below
# 2^L for L≈160); centred HNP form recovers d exactly.
def lattice_recover_d(chosen, L):
    N = len(chosen)
    K = 1 << L
    M = IntegerMatrix(N + 2, N + 2)
    for i in range(N):
        M[i, i] = K * n
    for j, sig in enumerate(chosen):
        s_inv = pow(sig['s'], -1, n)
        t = (sig['r'] * s_inv) % n
        u = (sig['h'] * s_inv) % n
        v = (u + K // 2) % n
        M[N,     j] = K * t
        M[N + 1, j] = K * v
    M[N,     N]     = 1
    M[N + 1, N + 1] = n * K
    LLL.reduction(M)
    for r in range(N + 2):
        cand = M[r, N]
        for c in (cand % n, (-cand) % n):
            if 1 < c < n and smul(c, (Gx, Gy)) == (Qx, Qy):
                return c
    return None

d = lattice_recover_d(sigs[:4], L=160)
assert d, 'lattice attack failed'
print(f'd = {hex(d)}')

# 4. Decrypt: custom stream pt[i] = ct[i] XOR S[i] where
#    S = sha256(sha256(d) || cnt) for cnt = 0, 1, 2, …
seed = hashlib.sha256(d.to_bytes(32, 'big')).digest()
enc = bytes.fromhex(open('flag.enc').read().strip())
stream = bytearray()
cnt = 0
while len(stream) < len(enc):
    stream.extend(hashlib.sha256(seed + cnt.to_bytes(4, 'big')).digest())
    cnt += 1
flag = bytes(c ^ k for c, k in zip(enc, stream))
print(f'flag = {flag.decode()}')
