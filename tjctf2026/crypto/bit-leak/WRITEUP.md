# TJCTF 2026 — crypto/bit-leak

**Category:** crypto
**Description:** "our security monitor only ever tips us off about the parity of RSA decryptions. turns out 'even or odd' isn't much of a secret. can you recover the message one bit at a time?" (`nc tjc.tf 31001`)
**Flag:** `tjctf{parity_isnt_privacy}`

## The service

Vanilla 512-bit RSA encryption of the flag, plus an oracle that
returns the **LSB of the decryption** of any chosen ciphertext, up to
2100 times:

```python
n = p * q                # p, q each 256-bit primes
e = 65537
ciphertext = pow(flag_int, e, n)
…
parity = pow(candidate, d, n) & 1
print(f"lsb = {parity}")
```

## Textbook LSB parity oracle

For each query we choose `c' = c · 2^e mod n`. The decryption is
`d(c') = 2·m mod n`. Since `n = p·q` is the product of two odd primes
(so `n` itself is odd):

```
2m < n  ⇒  2m mod n = 2m       (even, LSB = 0)  ⇒ m < n/2
2m ≥ n  ⇒  2m mod n = 2m − n   (odd,  LSB = 1)  ⇒ m ≥ n/2
```

So the oracle gives one bit of binary-search information about `m`.
Multiplying by `4^e`, `8^e`, …, `2^(ke) mod n` keeps halving the
interval. After `⌈log₂ n⌉ ≈ 512` queries, the interval shrinks below 1
and `m` is pinned exactly. (We have 2100 queries to spend — comfy.)

Implementation note: do the halving with `fractions.Fraction`, *not*
integer division — otherwise the rounding error compounds into the
final byte being wrong.

## Solver

[`solve.py`](solve.py):

```python
lo, hi = Fraction(0), Fraction(n)
for i in range(n.bit_length()):
    c_new = (c * pow(2, e * (i + 1), n)) % n
    parity = oracle(c_new)
    mid = (lo + hi) / 2
    if parity == 0: hi = mid
    else:           lo = mid
m = int(hi)        # int(lo)+1 also works on the boundary
```

Running against the live server, the high-order bytes of the message
appear after ~64 queries and the flag becomes readable around query 384:

```
[384] preview = b'pari\xf8F\xa0\xc2\x98\xac#\xca?\xf7`\x9f\x93\x1e\xcfq'
[416] preview = b'parity_i\xeb\xf8\xedsvn\x94\x84\xde\x81\x18I'
[448] preview = b'parity_isnt_\x82\x84&\xa9\xe8\r\xb4$'
[480] preview = b'parity_isnt_priw,\x8d\x88\xcd'
[512] preview = b'parity_isnt_privacy}'

Flag: b'tjctf{parity_isnt_privacy}'
```

512 queries, well under the 2100 budget.

## Flag

```
tjctf{parity_isnt_privacy}
```

A single bit of decryption oracle output is enough to break textbook
RSA — Bleichenbacher-style padding oracles are the same idea with a
larger leaked predicate. The cure is to never let *any* side-information
about the plaintext escape, which is exactly what AEAD modes
(or properly padded RSA-OAEP with constant-time error handling)
provide.
