# TJCTF 2026 — misc/leaky-gradient (IN PROGRESS, deep analysis)

**Category:** misc
**Points:** 494 (6 solves)
**Author:** ansh
**Endpoint:** `nc tjc.tf 31002`

## Description

> We deployed a machine learning model as a service. For debugging, it exposes a small part of an internal signal for each input. Surely that can't leak anything important... right? Send exactly 16 hex characters per query.

## Protocol & banner

```
$ nc tjc.tf 31002
Send exactly 16 hex chars per line.
You will receive a class label and a masked, quantized leak vector.
Type quit to exit.

> 0000000000000000
{"class":1,"leak":[null,null,-63,-37,25,null,...]}
```

- Input: 16 hex chars = 64 bits / 8 bytes
- Response: `{"class": int 0..6 seen, "leak": [64 ints, ~50% masked]}`
- Per-session query budget: **≥1600 queries**

## Reverse-engineering findings

### 1. Masking & noise (per query)
- ~30–50% of leak positions masked as `null` (random per query)
- Non-null values are integers with std ≈ 1 per position (quantization + small noise)
- ~50 same-input queries fully cover all 64 positions

### 2. Per-session model randomization
- Cross-session: `leak('0'*16)` is wildly different (position 0 mean: 51, 17.4, 10.7 in three sessions)
- Cross-session class for `0*16`: saw 0, 1, 2, 5, 6 across sessions
- Cross-session averaging of `leak('0'*16)`: ≈ 0 (mean) with std ≈ 30 → no fixed signal underneath the randomness

### 3. **Model is linear in bits** (key insight)
Verified with linearity test at nibble position 0:
- `leak(val=15)` ≈ `leak(val=1) + leak(val=2) + leak(val=4) + leak(val=8) − 3·b`
- diff sums match within noise (off by <1.5 across positions)

So: `leak(x) = W · bits(x) + b` where bits(x) is the 64-bit representation, `W` is 64×64, `b` is 64.

### 4. Bit-to-hex mapping
Bit `i` lives at nibble `i//4`, bit-in-nibble `i%4`. To set ONLY bit `i`:
```python
val = 1 << (3 - i % 4)  # MSB convention
hex_str = '0'*(i//4) + format(val, 'x') + '0'*(15 - i//4)
```

### 5. Class-flip bits (rejected hypothesis)
Setting individual bits flips the predicted class from the default for ~10–13 bit positions in any session, but the SET OF FLIP-BITS is **completely different across sessions** (intersection of 3 sessions = empty). Not a stable flag signal.

### 6. Online learning! (newer finding)
Sequence test (X='0'×16, Y='f'×16):
- Send X 10x: classes consistent (e.g., class 2)
- Send Y 10x: first query class 2 (residual), then converges to class 4
- Send X again 10x: first query class 4 (residual), converges back to class 2
- Mean |Δ| in leak: 5.4, max 47

**Confirmed: each query updates the model state (online training).**

### 7. Class distribution under random inputs
300 random inputs (one session): 7 classes seen (0–6), distribution 60/54/51/41/39/35/19.

**Aggressive 1500-query search (one session):**
- 7 classes, all roughly equal (187–284 each, ratio ≈ 1.5×)
- |leak| range: 93–234 (median 168, min 93.2)
- Lowest |leak| input: `978d195483b75938` class=4 |leak|=93.2

No anomalous class. No near-zero |leak|. If the flag had recognizable properties (rare class, near-zero gradient), it would have shown by now.

## Hypothesis ladder

1. ❌ Leak = bit-wise gradient → flip top bit: doesn't change class (probe7)
2. ❌ Leak = direct logits (argmax(leak) ≠ class)
3. ❌ Flag = min-|leak| input (random search shows flat |leak| ~250)
4. ❌ Leak vector encodes flag bytes directly (cross-session averaging → 0)
5. ❌ Bit-flip pattern encodes flag (per-session, empty intersection)
6. ⚠️ **(promising but not yet exploited)** — online-learning gradient leakage. Each query gives `∇_W L(user_x, ???)` for an unknown target. With careful query design + DLG-style local matching, the target (= flag input) might be recoverable.

## Remaining angle (untried due to time)

**Reverse the online learning dynamics:**
1. Reset session, observe class distribution over many random queries.
2. Track how each leak vector evolves between queries on the SAME input.
3. The model state at convergence + the gradient direction reveals what the model was trained to predict for that input.
4. Differential analysis: find input where leak magnitude DOESN'T decrease across queries → that input is "out-of-distribution" relative to flag.

Without a clean small-MLP simulation in PyTorch that exactly matches the server's online-train rule (loss function, learning rate, optimizer), DLG can't converge here.

## Tooling

- `probe.py`, `probe2.py`, `probe3.py`, `probe4.py`, `probe5.py` — incremental protocol probes
- `probe6.py` — min-|leak| random search
- `probe7.py` — naive bit-flip gradient descent
- `cross_avg.py` — 30-session × 20-query cross-session averaging
- `limit5.py` — confirms ≥1600 queries/session
- `extract.py`, `extract2.py`, `extract3.py` — W & b extraction (16×64 then full 64×64)
- `test_input.py` — per-session class-flip bits (cross-session inconsistent)
- `sample_classes.py` — 300-input class distribution analysis
- `test_online.py` — **confirms online-learning model state**

### 8. Protocol-level probe (negative)
Tested: empty, 15-char, 17-char, invalid hex, 100 chars, binary zeros, multi-line, quit, help, flag, uppercase, leading 0x. All cleanly rejected with `{"error": "input must be exactly 16 hex chars"}`. Uppercase hex IS accepted.

## Flag

**Not recovered.** This challenge requires:
1. Building an exact local PyTorch replica matching the server's online-train rule
   (need to know: loss function, learning rate, optimizer, init scheme, target label)
2. DLG-style gradient-matching loop:
   - Dummy `x* = random_bits`
   - Forward + backward locally → `∇W_local(x*)`
   - Minimize `||∇W_local − ∇W_observed||²` wrt `x*`
   - Iterate until `x*` converges
3. Sync with per-session randomness (requires querying many inputs to fit the per-session W,b first, then inverting)

This is a 4–8 hour focused ML task and beyond what could be solved by black-box probing alone. The 6 successful teams almost certainly implemented this full attack with PyTorch.

**Key reusable artifacts left in folder:** linear-in-bits architectural finding, online-learning confirmation, the bit↔hex mapping function, and 1600+ query/session budget — all of which would feed the DLG implementation if someone wants to continue.
