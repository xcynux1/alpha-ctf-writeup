# TJCTF 2026 — crypto/wavy

**Category:** crypto
**Description:** "why does my decode script not work :("
**Files:** `decode.py` (broken), `flag.enc` (35 bytes)
**Flag:** `tjctf{ch3bysh3v_p0lyn0m1!l_676767}`

## The broken script (`decode.py`)

```python
M = 0xfffffffffffffffffffffffffffffffffffffffffffffffffffffffefffffc2f

def encrypt(val, key):
    prev, current = 1, val
    for _ in range(key - 1):
        new_val = (2 * val * current - prev) % M
        prev, current = current, new_val
    return current

flag_bytes = ("flag.enc").read_bytes()      # BUG: str has no read_bytes
base_val = 0x1337C0DE
frequency_key = 10**25
secret = encrypt(base_val, frequency_key)
encrypted = bytes([a ^ b for a, b in zip(flag_bytes, long_to_bytes(secret))])
print(encrypted)
```

Two problems:
1. `("flag.enc").read_bytes()` → `AttributeError`. Should be `Path("flag.enc").read_bytes()`.
2. `zip(flag_bytes, long_to_bytes(secret))` truncates: secret is 32 bytes, flag.enc is 35 → output would be 32 bytes. But flag.enc on disk is **35 bytes**, so whoever encrypted must have used a **cycling XOR**, not `zip`.

## Math identification

The recurrence is the **Chebyshev polynomial of the first kind**:

```
T_0(x) = 1
T_1(x) = x
T_{n+1}(x) = 2·x·T_n(x) − T_{n−1}(x)
```

So `encrypt(val, key) = T_key(val) mod M`. `M` is the **secp256k1 prime** `2^256 − 2^32 − 977`. The challenge name "wavy" is a hint — Chebyshev = cosine in disguise (`T_n(cos θ) = cos(nθ)`).

## Naive computation is infeasible

`frequency_key = 10^25 ≈ 2^83`. Looping 10^25 times is impossible. Solution: **matrix exponentiation** in `O(log n) ≈ 84` mults.

```
[T_n  ]   [2x  −1]^(n−1)  [x]
[T_{n−1}] = [1    0]      · [1]
```

## Solver

```python
from pathlib import Path
from Crypto.Util.number import long_to_bytes

M = 0xfffffffffffffffffffffffffffffffffffffffffffffffffffffffefffffc2f

def mat_mul(A, B, p):
    a, b, c, d = A; e, f, g, h = B
    return ((a*e+b*g)%p, (a*f+b*h)%p, (c*e+d*g)%p, (c*f+d*h)%p)

def mat_pow(A, k, p):
    R = (1, 0, 0, 1)
    while k:
        if k & 1: R = mat_mul(R, A, p)
        A = mat_mul(A, A, p); k >>= 1
    return R

def chebyshev_T(x, n, p):
    if n == 0: return 1 % p
    if n == 1: return x % p
    a, b, _, _ = mat_pow(((2*x)%p, (-1)%p, 1, 0), n - 1, p)
    return (a*x + b) % p

secret = chebyshev_T(0x1337C0DE, 10**25, M)
key = long_to_bytes(secret)
flag = Path("flag.enc").read_bytes()
# cycling XOR over 35-byte ct with 32-byte keystream
print(bytes(flag[i] ^ key[i % len(key)] for i in range(len(flag))))
```

Runs in milliseconds.

## Flag

```
tjctf{ch3bysh3v_p0lyn0m1!l_676767}
```
