# TJCTF 2026 — crypto/minervas-stopwatch

**Category:** crypto
**Description:** "listen closely, it has a lot to say."
**Files:** `trace.csv` (1600 ECDSA P-256 signatures with timings),
`public_key.txt`, `flag.enc`
**Flag:** `tjctf{m1n3rv4_h34rd_th3_n0nc3_tick}`

## The leak — Minerva timing channel

Each row of `trace.csv` is `(msg_hex, h, r, s, elapsed_ns)`. The
elapsed time distribution shows a clean **bimodal+tail** pattern:

```
139 µs   : 1 signature        ←  biased nonce (~181 bits, B≈75)
149 µs   : 2 signatures       ←  ~193 bits     (B≈63)
153 µs   : 2 signatures       ←  ~199 bits     (B≈57)
163 µs   : 1 signature        ←  ~211 bits     (B≈45)
195 µs   : 24 signatures      ←  ~253 bits     (B≈3, weak)
196–197µs: 1570 signatures    ←  full 256-bit
```

This is exactly the [Minerva](https://minerva.crocs.fi.muni.cz) attack
signature: the scalar-multiplication routine runs in time roughly
proportional to `bit_length(k)`, so the fastest signings betray the
biased nonces they used.

For any ECDSA signature
&nbsp;&nbsp;&nbsp;&nbsp;`k ≡ s⁻¹(h + r·d)  (mod n)  =  u + t·d (mod n)`,
with `t = r/s` and `u = h/s`. If `k < 2^L` we can write
&nbsp;&nbsp;&nbsp;&nbsp;`a + t·d − m·n ∈ [0, 2^L)`
for some unknown `m ∈ ℤ`. Stack `N` such equations → Hidden-Number-Problem.

## Lattice — centred HNP

```
       ┌                                                     ┐
       │ K·n                                                 │   N rows
       │       K·n                                           │
       │             ⋱                                       │
       │                  K·n                                │
       │ K·t₁  …  K·t_N           1       0                  │
       │ K·v₁  …  K·v_N           0     n·K                  │
       └                                                     ┘
```
With `K = 2^L`, `vᵢ = uᵢ + K/2 (mod n)` (centre the interval).
After LLL the target row is
`( K·(kᵢ − K/2), …,  d,  n·K )`
— extract `d` from column N. Just **4 fastest signatures** + `L = 160`
are enough; the public key `Q` is recovered directly to verify
`d·G == Q`.

```
d = 0x58286af25b10220cf0f979081becc352de791dabdf90205b84a92537e18a78d1
```

## The flag — custom stream cipher

`flag.enc` is 35 hex-encoded bytes:
`dd2cd0de3cd889b3f09660cd3170ec4b05d6d3831f5edb423f4202b03a05482c73de60`.

After trying the usual suspects (AES-CTR / CBC / CFB / OFB / GCM,
ChaCha20, NaCl, …), the actual scheme is a hand-rolled counter-mode
keystream:

```python
seed = sha256(d.to_bytes(32, 'big'))            # 32-byte PRF key

# Keystream: concat sha256(seed || counter) for counter = 0, 1, 2, …
stream = b''
cnt = 0
while len(stream) < len(enc):
    stream += sha256(seed + cnt.to_bytes(4, 'big')).digest()
    cnt += 1

plaintext = bytes(c ^ k for c, k in zip(enc, stream))
```

Decrypting yields:

```
tjctf{m1n3rv4_h34rd_th3_n0nc3_tick}
```

The flag is on-the-nose: Minerva *did* hear the nonce tick.

## Solver

[`solve.py`](solve.py) — runs the full pipeline end-to-end (LLL on 4
signatures + stream decrypt). Requires `pip install fpylll cysignals`.

```
$ python3 solve.py
Fastest 6 timings (ns): [139661, 149148, 149162, 153317, 153408, 163860]
d = 0x58286af25b10220cf0f979081becc352de791dabdf90205b84a92537e18a78d1
flag = tjctf{m1n3rv4_h34rd_th3_n0nc3_tick}
```
