"""
TJCTF 2026 — crypto/multiplication-as-a-service
Invalid Curve Attack on EC scalar multiplication oracle.

Hint "Mendacem oportet esse memorem" = "a liar must have a good memory" —
the server forgot to verify the point lies on its declared curve.

Curve params: y^2 = x^3 + 2x + 3 over F_p, p = 10007. d (the flag) is fixed.
Bug: server's point_add() uses parameter A only; B is never validated.
So we can submit a point lying on a *different* curve y^2 = x^3 + 2x + B'
for any B' of our choice. The scalar mult on that curve computes
d * P mod ord(P) — solve DLP mod q via BSGS, CRT to recover d.
"""
import json, socket, math
from functools import reduce

P = 10007
A = 2

def mod_inv(x, p=P): return pow(x % p, -1, p)

def point_add(P1, P2):
    if P1 is None: return P2
    if P2 is None: return P1
    x1, y1 = P1; x2, y2 = P2
    if x1 == x2 and (y1 + y2) % P == 0: return None
    if x1 == x2 and y1 == y2:
        s = (3 * x1 * x1 + A) * mod_inv(2 * y1)
    else:
        s = (y2 - y1) * mod_inv(x2 - x1)
    s %= P
    x3 = (s * s - x1 - x2) % P
    y3 = (s * (x1 - x3) - y1) % P
    return (x3, y3)

def scalar_mul(k, Pt):
    result = None; addend = Pt
    while k > 0:
        if k & 1: result = point_add(result, addend)
        addend = point_add(addend, addend)
        k >>= 1
    return result

def bsgs(G, target, order):
    m = int(math.isqrt(order)) + 1
    table = {}
    cur = None
    for j in range(m):
        key = cur if cur is not None else 'inf'
        table[key] = j
        cur = point_add(cur, G)
    mG = scalar_mul(m, G)
    neg_mG = (mG[0], (-mG[1]) % P) if mG is not None else None
    cur = target
    for i in range(m + 1):
        key = cur if cur is not None else 'inf'
        if key in table:
            j = table[key]
            return (i * m + j) % order
        cur = point_add(cur, neg_mG)
    return None

# Load precomputed attack data
with open('attack_points.json') as f:
    attack_points = {int(k): tuple(v) for k, v in json.load(f).items()}
# attack_points: {q: [B, [x, y]]}

HOST, PORT = 'tjc.tf', 31313
s = socket.create_connection((HOST, PORT), timeout=30)
f = s.makefile('rwb', buffering=0)

def read_until(marker):
    buf = b''
    while marker not in buf:
        c = f.read(1)
        if not c: break
        buf += c
    return buf

read_until(b'x = ')
residues = []
for q, (B, Pq) in attack_points.items():
    Pq = tuple(Pq)
    px, py = Pq
    f.write(f'{px}\n'.encode())
    read_until(b'y = ')
    f.write(f'{py}\n'.encode())
    line = b''
    while not (b'Q = ' in line and b'\n' in line):
        c = f.read(1)
        if not c: break
        line += c
    line = line.split(b'Q = ')[-1].split(b'\n')[0].decode().strip()
    read_until(b'x = ')
    Q = None if line == 'inf' else tuple(map(int, line.split()))
    d_mod_q = bsgs(Pq, Q, q)
    if d_mod_q is None:
        print(f'q={q}: BSGS failed'); continue
    residues.append((d_mod_q, q))
    print(f'q={q:5d}  d mod q = {d_mod_q}')
s.close()

def crt(residues):
    M = reduce(lambda a, b: a * b, (r[1] for r in residues))
    x = 0
    for a, m in residues:
        Mi = M // m
        x += a * Mi * pow(Mi, -1, m)
    return x % M, M

d, M = crt(residues)
print(f'\nd = {d}\nM bits = {M.bit_length()}')
blen = (d.bit_length() + 7) // 8
flag = d.to_bytes(blen, 'big')
print(f'Flag: {flag}')
