# TJCTF 2026 — crypto/multiplication-as-a-service

**Category:** crypto
**Description:** *"Mendacem oportet esse memorem."* (`nc tjc.tf 31313`)
**Flag:** `tjctf{per_mendacium_ad_veritatem}`

## The service

```python
P = 10007; A = 2; B = 3

def point_add(P1, P2):           # uses A, ignores B
    ...
def scalar_mul(k, P1):
    ...

secret_d = int.from_bytes(flag, 'big')

while True:
    x = int(input("x = "))
    y = int(input("y = "))
    Q = scalar_mul(secret_d, (x % P, y % P))   # <-- no on-curve check
    print(f"Q = {qx} {qy}")
```

The server multiplies a user-supplied point by a fixed secret `d` (the
flag) on the curve `y² = x³ + 2x + 3` over F₁₀₀₀₇ and returns the result.

## The lie

Hint: *"Mendacem oportet esse memorem"* — "**a liar must have a good memory.**"
The server *says* it works on the curve `y² = x³ + 2x + 3` but its
`point_add` formula only uses `A`; `B` never appears in the doubling
or addition equations. So if I send a point `(x, y)` that satisfies
`y² ≡ x³ + 2x + B'` for any `B' ≠ 3`, the server happily multiplies it
on **that** curve instead. Classic invalid-curve attack
(Biehl–Meyer–Müller 2000).

## Attack outline

1. **Enumerate all invalid curves.** For every `B' ∈ F_p`, count points
   on `y² = x³ + 2x + B'` (just iterate `x` and check quadratic
   residuosity of the right-hand side — `p = 10007` is tiny).
2. **Collect prime factors.** The orders `|E_{B'}|` are ≈ `p ± 2√p` by
   Hasse. Across the 10006 candidate curves, 274 distinct primes appear
   as factors. Pick a set whose product exceeds the flag bit-length.
3. **Build a point of prime order for each chosen prime `q`.** Pick a
   curve `B'` with `q | |E_{B'}|`, scan `x ∈ F_p` for the first one
   where the RHS is a QR, take `(x, y)` with `y = √rhs`, multiply by
   the cofactor `|E_{B'}| / q` — the result `P_q` has order exactly `q`.
4. **Query the oracle.** Send `P_q` and receive `Q = d · P_q` on the
   *invalid* curve `y² = x³ + 2x + B'`.
5. **Solve a tiny discrete log.** `q ≈ 10⁴`, so baby-step / giant-step
   in ~100 ops gives `d mod q`.
6. **CRT all 23 residues.** Product of moduli is 306 bits ⇒ more than
   enough headroom for a 33-byte ASCII flag.
7. **Decode `d` as big-endian bytes.**

The whole exchange takes < 10 seconds, well inside the server's per-line
10-s timeout.

## Results

```
q=10193  d mod q = 5566       q=10103  d mod q = 5787
q=10181  d mod q = 5572       q=10099  d mod q =  688
q=10177  d mod q = 8270       q=10093  d mod q = 5328
q=10169  d mod q = 3994       q=10091  d mod q = 1208
q=10163  d mod q = 5016       q=10079  d mod q = 7454
q=10159  d mod q = 2487       q=10069  d mod q = 2592
q=10151  d mod q = 3556       q=10067  d mod q = 9464
q=10141  d mod q = 7061       q=10061  d mod q = 1716
q=10139  d mod q = 2847       q=10039  d mod q =  862
q=10133  d mod q =  823       q=10037  d mod q = 4560
q=10111  d mod q = 1604       q=10009  d mod q = 3837
                              q=10007  d mod q =   32
                              ──────────────────────
d = 13480003234703408403126709436951282838902635060439314674537647253922534796914045
```

Decoded as big-endian bytes:

```
tjctf{per_mendacium_ad_veritatem}
```

> *per mendacium ad veritatem* = "through a lie, to the truth" — pulling
> the secret out by feeding the multiplier points that lie about which
> curve they're on.

## Solver

[`solve.py`](solve.py) — runs the full pipeline against the live server.
[`server.py`](server.py) — the vulnerable service for reference.
Pre-computed curve orders and generator points are in
[`attack_points.json`](attack_points.json).

```
$ python3 solve.py
…
d = 13480003234703408403126709436951282838902635060439314674537647253922534796914045
Flag: b'tjctf{per_mendacium_ad_veritatem}'
```
