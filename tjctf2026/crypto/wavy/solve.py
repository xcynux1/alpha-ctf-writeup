#!/usr/bin/env python3
# TJCTF 2026 — crypto/wavy
# encrypt() is Chebyshev T_n recurrence:  T_{n+1} = 2*x*T_n - T_{n-1}  mod M
# secret = T_{10^25}(0x1337C0DE) mod M  (secp256k1 prime).
# XOR is symmetric → same secret decrypts flag.enc.
# Matrix form:  [T_n; T_{n-1}] = [[2x,-1],[1,0]]^(n-1) * [x; 1]

from pathlib import Path
from Crypto.Util.number import long_to_bytes

M = 0xfffffffffffffffffffffffffffffffffffffffffffffffffffffffefffffc2f


def mat_mul(A, B, p):
    a, b, c, d = A
    e, f, g, h = B
    return ((a*e + b*g) % p, (a*f + b*h) % p,
            (c*e + d*g) % p, (c*f + d*h) % p)


def mat_pow(A, k, p):
    R = (1, 0, 0, 1)
    while k:
        if k & 1:
            R = mat_mul(R, A, p)
        A = mat_mul(A, A, p)
        k >>= 1
    return R


def chebyshev_T(x, n, p):
    if n == 0:
        return 1 % p
    if n == 1:
        return x % p
    A = ((2*x) % p, (-1) % p, 1, 0)
    a, b, _, _ = mat_pow(A, n - 1, p)
    return (a * x + b) % p


base_val = 0x1337C0DE
frequency_key = 10**25
secret = chebyshev_T(base_val, frequency_key, M)

flag_bytes = Path("flag.enc").read_bytes()
key_bytes = long_to_bytes(secret)
print(f"secret_len = {len(key_bytes)} bytes")
print(f"flag.enc   = {len(flag_bytes)} bytes")

# cycling XOR — script used zip() (truncating), but original encryption
# must have cycled the 32-byte key over the 35-byte plaintext.
decrypted = bytes(flag_bytes[i] ^ key_bytes[i % len(key_bytes)]
                  for i in range(len(flag_bytes)))
print(decrypted)
