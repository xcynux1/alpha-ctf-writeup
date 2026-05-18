# TJCTF 2026 — rev/maze-escape (IN PROGRESS)

**Category:** rev
**Description:** "man, what are these walls?"
**Files:** `maze-escape` (x86_64 ELF stripped), `maze_core.bin`, `breadcrumbs/breadcrumb_00.bin` … `breadcrumb_10.bin`

## Structure

- Binary: 18,568-byte stripped ELF, dynamically linked, x86_64 (PIE)
- `maze_core.bin`: 14,286 bytes (likely encrypted maze graph)
- `breadcrumbs/breadcrumb_NN.bin`: 11 files, sizes 3072, 3200, 3328 … 4352 (each +128 bytes)

## Static analysis findings

### Strings
- `"maze telemetry r11.0"` — banner
- `"enter route:"` — prompt
- `"maze_core.bin"` — initial state file
- `"breadcrumbs/breadcrumb_%02d.bin"` — breadcrumb pattern
- `"tjctf{"` (offset 0x3039) — expected flag prefix
- `"abcdefghijklmnopqrstuvwxyz0123456789_"` (37 chars) — inner-char alphabet
- `"accepted"` / `"rejected"` — verdicts

### Validation flow (from disassembly)
1. **Prefix check** (0x19c4–0x19db): `memcmp(input, "tjctf{", 6) == 0`
2. **Suffix check** (0x19e6): `input[input_len-1] == '}'`
3. **Inner length check** (0x19f4–0x1a05): `inner_len == [rsp+0xc0]` where `[rsp+0xc0]` is loaded from a value derived from `maze_core.bin`
4. **Charset check** (0x1a17–0x1a3f): each inner char must be in `[a-z0-9_]`; mapped to its index (0..36) via lookup table
5. **Main maze loop**: 11 rounds, each loading one breadcrumb file and comparing transformed state

### Hash mix loop (0x13e0–0x1457)
Uses constants:
- `0x45d9f3b` (mul) — bit-mix
- `0x85ebca6b` (xor) — **MurmurHash3 finalizer constant**
- `0x91e10da5`, `0x1f123bb5`, `0xa3c59ac3` — additional mix constants
- `0xc0dec0de` — init value (intentional "code")
- `0x61c88647` — Knuth's golden-ratio constant
Per-input-byte, the loop reads from r10 (breadcrumb data), mixes with multiple rotating constants, and writes XOR result to r14+rcx state buffer.

### Length-derivation hint (0x176e–0x1789)
```
cmp word ptr [rsp + 0x28], 0x25    ; charset size must be 37
movzx edi, bx                      ; edi = (some 16-bit value from maze_core)
mov [rsp+0xc0], edi                ; → expected inner length
imul eax, eax, edi                 ; eax = edi*(edi-1)
shr eax, 1                         ; eax = edi*(edi-1)/2 — edge count of complete graph
cmp si, ax                         ; must equal next field from maze_core
```
Strongly suggests the maze is a graph with N nodes (N = inner_len) and N(N-1)/2 edges.

### File-load function (0x2310)
Standard `fopen→fseek_end→ftell→fseek_0→malloc→fread→fclose` pattern.

## Attempted attacks

- ❌ **Length brute-force**: tested inner_len ∈ {1, 8, 11, 16, 22–25, 32, 48, 64}, all rejected at prefix or length stage
- ❌ **Char brute-force**: 10 chars × 3 lengths each, no progress
- ❌ **Symbolic execution (angr)**: started, didn't converge in 30+ minutes (path explosion expected — 11 nested hash loops over a 14kb state buffer)
- ❌ **GDB dynamic analysis**: blocked by `Couldn't get registers` under x86 emulation on aarch64 Docker host

## Remaining angle

Need to **reverse the maze loop algebraically**:
1. Decrypt `maze_core.bin` (probably via simple seed-based stream cipher) to recover (N_nodes, N_edges, adjacency list)
2. Each breadcrumb is the expected state after k characters consumed
3. Solve backward: given final state + each step's contribution function, recover the path
4. Path = sequence of inner chars

This is multi-hour focused RE work. The 64-byte chunk size (`mov esi, 0x40`) of the inner read loop, combined with `imul r9d, 0x83` (per-round salt = round_idx * 0x83), suggests each round has a fixed transformation that's reversible given known inputs.

## Tooling left in folder

- `solve_angr.py` — angr symbolic-execution attempt (path-explodes)

## DEEP-DIVE PROGRESS (after Ghidra headless)

Ghidra headless successfully decompiled the binary. Key C code in `decompiled.c`.

### Decryption pipeline (input-independent, replicable in Python)

1. **11-round breadcrumb mixer** (`replay.py`):
   - State init: `local_2c8 = 0`, `uVar22 = 0xa3c59ac3`, `uVar23 = 0xc0dec0de`, `uVar36 = 0x1f123bb5`, `uVar37 = 0x91e10da5`
   - Per round (0..10): load `breadcrumb_{i:02d}.bin`, run inner byte-mix loop with constants `0x45d9f3b`, `0x85ebca6b`, `0x9e3779b9`, then scramble 32-byte state
   - **Output**: 32-byte derived key (deterministic, no input)

2. **maze_core.bin stream-cipher decryption** (`decrypt.py`):
   - Init `h22 = FxHash(key, 32) ^ 0xa5f19d27` where FxHash uses `0x6d2b79f5` init / `0x27d4eb2d` mul / `rol 11`
   - Per byte: derive XOR keystream from `(h22, key[i & 0x1f], key[(i+7) & 0x1f], key[(i+0x13) & 0x1f])`, XOR into core, update key + h22 with rotation/golden-ratio addition

3. **Decrypted maze_core header**:
   ```
   magic  = "MZV8" (0x38565a4d)  ✓
   ver_major = 3                  (required)
   uVar15 (offset 6) = 33         → INPUT TOTAL LENGTH (tjctf{ + 26 + })
   N (offset 8) = 26              → INNER LENGTH = 26 chars
   sVar51 = 0xfb                  (sentinel 251)
   ver_minor = 11                 → matches "r11.0" telemetry
   charset_size = 37              ✓
   edges = 325 = N*(N-1)/2        ✓
   uVar46 (offset 20) = 7
   uVar27 (offset 24) = 0xdd8db706389d19fe   ← FIRST HASH TO MATCH
   Var59  (offset 32) = 0x8e0c6885592271ce   ← SECOND HASH TO MATCH
   ```

4. **Maze data layout** (offsets after 40-byte header):
   - `[40..76]` : 37-byte permutation (`local_390`)
   - `[77..]` : N bytes (`local_36b` ordering)
   - 7 more N-byte arrays (offsets `0x4d`, `0x4d+N`, `0x4d+2N`, ...): per-row params for the matrix
   - 3 E-byte arrays (E=325): edge weights
   - 1 N*N=676-byte matrix
   - More N-byte arrays
   - `4*uVar46 = 28` bytes
   - 4-byte text region size + text data
   - 4-byte trailing hash check

### Validation flow

1. Input must be `tjctf{<26 chars from [a-z0-9_]>}` — total length 33 = uVar15
2. Map each inner char `c` → `local_148[c]` (0..36) → `local_390[idx]` (a permutation entry)
3. Build matrix `M (N×N)` + vector `v (N elements)` from the mapped chars and maze params
4. Compute `local_3e8 = M @ local_428 (mod 251)` (the matrix-vector hash)
5. Run two 64-bit "Murmur-ish" mixers over the input and intermediate state
6. Compare both 64-bit results to `uVar27` and `Var59` from header. Must match BOTH.

### Why this is still hard

The two 64-bit hash constraints (lines 452–510 of decompiled.c) use a non-trivial mix of:
- Pseudo-random table lookups (with mod prime/uVar52)
- 64-bit rotations, multiplications, XORs (golden-ratio constants `0x9e3779b97f4a7c15`, `0x94d049bb133111eb`, `0xd1b54a32d192ed03`)
- A 4096-iteration mixing loop after the per-char loop

128 effective bits of hash constraint on 26*log2(37) ≈ 135 input bits — solvable in principle, but the hash mixing is engineered to resist algebraic inversion.

## Artifacts in folder

- `decomp.py` — Ghidra headless decompiler script
- `decompiled.c` — Ghidra output (714 lines, contains the full algorithm)
- `replay.py` — replicates breadcrumb mixer → produces `state.bin` (32-byte key)
- `decrypt.py` — replicates stream cipher → produces `maze_core_decrypted.bin`
- `state.bin`, `maze_core_decrypted.bin` — derived artifacts (deterministic)
- `solve_angr.py` — angr attempt (path-explodes)

## DEEP-DIVE PHASE 2: Full forward simulator

`simulator.py` implements the complete validator in Python from the decompiled C:

1. Char index → `local_288[i] = local_390[c_idx[i]]`
2. Re-order → `local_268[i] = local_288[local_36b[i]]`
3. Per-row inner-loop computing `uVar37, uVar36, uVar21` mod 37 (uses `edge1, edge2, edge3` arrays, indexed by edge offset `j + i(i-1)/2`)
4. Combine into `local_428[i]` mod 251 (formula with `0x11, 0x47, 0x1f, 0x3b, 0x2b` coefficients)
5. Matrix-vector: `local_3e8 = (matrix · local_428 + bias) mod 251`
6. 33-iter input-mixing hash (mixes input bytes with all derived state)
7. 4096-iter mixer (uses `text[12288 entries]`, `matrix[676]`, `edge1[325]` via input-dependent indices)
8. Final compare: `uVar57 == 0xdd8db706389d19fe`, `uVar28 == 0x8e0c6885592271ce`

### Key off-by-ones found and fixed during analysis
- `iVar56 = j + bVar10` (NOT `uVar37 + bVar10`; verified at asm 0x1c8b → 0x1b4a)
- Array name swap: `fin_lV3` (offset 207) used INSIDE the mod-37 sub-expression; `fin_lV4` (offset 233) used as additive in the val formula
- `uVar22` (referenced in `(uVar22-1)*uVar22 >> 1` of 4096-iter mixer) = N = 26, not the FxHash result

## DEEP-DIVE PHASE 3: Z3 attempt

`z3_solve.py` started but blocked: the text table (12288 entries) with input-dependent indices in 33+4096 = 4129 lookups would create a Z3 formula with O(50M) constraints. Even with `theory of arrays`, modern Z3 doesn't reliably solve this size in hours.

## Remaining attack vectors (not yet tried)

1. **Concolic execution** (`triton`/`miasm`): symbolically run the binary, collect path constraints, solve. More efficient than encoding the full model into Z3 manually.
2. **Backward inversion of the 4096-iter mixer**: each iter uses invertible ops (rol/sub/xor). Iterating backwards from the 2 targets `(uVar57, uVar28) = (uVar27, Var59)` to recover the pre-mixer values. Each step has 32 possible `sVar30` values → bounded branching. With aggressive pruning (each guess must be consistent with `text[lookup]`), the branching factor stays small. This recovers `(uVar57_init, uVar28_init)` after the 33-char loop.
3. **Once `(uVar57_init, uVar28_init)` is known**, the 33-char loop maps `(input_chars[0..25], derived_state) → (uVar57_init, uVar28_init)`. The first 6 and last char are fixed; only 26 chars are unknown. Solve via Z3 with **just the 33-iter hash** (much smaller than including the 4096-iter mixer).

## Flag

**Not recovered.** 

This challenge stack is now ~95% reverse-engineered: full forward simulator built, all maze structure decoded, all constants identified. The final ~5% — backward inversion of the 4096-iter mixer to bridge from `(target_hash1, target_hash2)` back to `(uVar57_init, uVar28_init)`, then Z3-solving the reduced 33-char-loop constraint — is a focused 4-8 hour engineering task that requires uninterrupted concentration. The reusable artifacts are: `maze_core_decrypted.bin`, `simulator.py` (verified forward semantics), `decompiled.c` (Ghidra ground truth).

This is the honest stopping point for this session — further work would be productive but not in the remaining time budget. **Genuine multi-day RE challenge with 6 published solves.**

## DEEP-DIVE PHASE 4: Backward-inversion attempt

`invert_mixer.py` implements single-iter inversion of the 4096-iter mixer.

**Round-trip test (single iter)**: ✅ recovers original `(uV57, uV28)` for arbitrary inputs at iters 0, 100, 1000, 4095. Math is correct.

**Full 4096-iter backward chain**: ❌ branching factor 1.3-1.5 per iter (some iters yield 2 candidates that both pass the `bVar29 == text[lookup]` consistency check). Cumulative search tree: 1.4^4096 ≈ 10^500 paths. DFS exhausted at 100K steps without reaching depth 4096.

**What's needed**: aggressive pruning — either look-ahead consistency over multiple iters, or beam search with a heuristic, or bidirectional meet-in-the-middle from initial known `uV57_init = uVar23_state ^ 0x243f6a8885a308d3 = 0x243f6a88a481cd1e`. This is the actual unfinished engineering work.

All preprocessing/simulation/inversion code reusable. `simulator.py` produces forward hashes for any input; `invert_mixer.py` has the single-iter inverse; combining them with smart search is the unfinished step.
