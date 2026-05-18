#!/usr/bin/env python3
"""Parse decrypted maze_core into named arrays per the asm layout (0x17cd onward).

Layout from asm:
  offset  0-3  : magic "MZV8"
  offset  4-5  : sVar17 = 3
  offset  6-7  : uVar15 = 33 (total input length)
  offset  8-9  : N = 26 (inner chars)
  offset 10-11 : sVar51 = 0xfb (sentinel)
  offset 12-13 : ver_minor = 11
  offset 14    : byte_14
  offset 15    : byte_15
  offset 16-17 : sVar16 = 37 (charset size)
  offset 18-19 : edges = N*(N-1)/2 = 325
  offset 20-21 : uVar46 = 7 (text-region byte_count)
  offset 22    : byte_22
  offset 23    : byte_23
  offset 24-31 : uVar27 = first 64-bit hash target
  offset 32-39 : Var59 = second 64-bit hash target
  offset 40-76 : 37-byte permutation (local_390)
  offset 77 (0x4d) onward: per-row N-byte arrays then per-edge E-byte arrays etc.

From asm 0x17cd onward, pointers are:
  r11 = decrypted maze_core base
  rsi at 0x17cd = r11 + 0x28 = base + 40
  ecx = 0x25 (37); rep movsb copies 37 bytes → local_390
  rsi at 0x17e4 = r11 + 0x4d (77); rcx = N (26); rep movsb → local_36b (N bytes)
  rbx (at 0x17e0) = r11 + r8  where r8 = N + 0x4d  → lVar38 base (offset 0x4d+N=103)
  At 0x180e: lea rbx, [r11 + rcx]  where rcx = N + (N+0x4d) → next array

Following the chain (each subsequent +N or +E):
  lVar38 = base + 0x4d + N         offset 103 (data1, N bytes)
  lVar50 = base + 0x4d + 2N        offset 129 (data2, N bytes)
  lVar1  = base + 0x4d + 3N        offset 155 (data3, N bytes)
  lVar2  = base + 0x4d + 4N        offset 181 (data4, N bytes)
  lVar3  = base + 0x4d + 5N        offset 207 (data5, N bytes)
  lVar4  = base + 0x4d + 6N        offset 233 (data6, N bytes)
  lVar5  = base + 0x4d + 7N        offset 259 (edge1, E bytes)
  lVar6  = base + 0x4d + 7N + E    offset 584 (edge2, E bytes)
  lVar7  = base + 0x4d + 7N + 2E   offset 909 (edge3-matrix? wait)
  ... actually need to re-check from asm

But the C code labels:
  lVar5 = ... + uVar55 (the "edges" use position)

Wait — re-read the C carefully. lVar2-lVar4 are used INDEXED BY i (row), while lVar5-lVar7 are indexed by edge (uVar33 = j + i*(i-1)/2).

lVar34 in C = +uVar28 → also edges
lVar7 in C used as `lVar7 + lVar50 + uVar57` for matrix → suggests lVar7 is matrix
lVar8 in C is `bias[lVar38]` → N-byte bias array
lVar9 in C used `lVar9 + ...% uVar55` → N-byte
lVar40 in C is the "text" region

From asm at 0x17e4 onward (after the lea rsi, [r11+0x4d]):
  0x180e: lea rbx, [r11+rcx]; rcx = N + (N+0x4d)        → lVar38 base = offset 0x4d+N=103
  0x1822: ...
"""
import struct

core = open('maze_core_decrypted.bin','rb').read()

# Header
N = 26
E = N * (N - 1) // 2  # 325
assert len(core) == 14286

# Header offsets
uVar27_hash = struct.unpack('<Q', core[24:32])[0]
Var59_hash = struct.unpack('<Q', core[32:40])[0]
uVar46 = struct.unpack('<H', core[20:22])[0]   # = 7

# Following the C variable order
# local_390 starts at offset 40, length 37
off = 40
local_390 = list(core[off:off+37]); off += 37   # offset 40..76 (length 37)
# local_36b copy starts at offset 0x4d = 77, length N
assert off == 0x4d, f'off={off}'
local_36b = list(core[off:off+N]); off += N     # 77..102

# Then in C: lVar38 = r11+r8, where r8 = N + 0x4d. So lVar38 = r11+N+0x4d... wait
# Re-reading asm 0x17e0: lea rbx, [r11+r8]; r8 = r12 + 0x4d = N + 0x4d
# But that's the base address. Then lVar38 in C is "iVar20 = uVar52 * 0xb" - no that's
# different. Let me trust the C ordering: after copying local_390 + local_36b, the
# next arrays are accessed as lVar38, lVar50, lVar1, lVar2, lVar3, lVar4, lVar5 etc.

# From C code: bVar29 = local_288[local_36b[uVar57]] — so local_36b is the N-byte
# order array we already copied.

# Then:
#   uVar37 = (*(byte*)(lVar38 + uVar57) % 0x25);  // lVar38[i], N bytes
#   uVar36 = (*(byte*)(lVar50 + uVar57) % 0x25);  // N bytes
#   uVar21 = (*(byte*)(lVar1 + uVar57) % 0x25);   // N bytes
# (Used as accumulator init per row i)
#
# Then for j in 0..i-1:
#   *(byte*)(lVar5 + uVar33)  → E-byte array (1)
#   *(byte*)(lVar6 + uVar33)  → E-byte array (2)
#   *(byte*)(lVar34 + uVar33) → E-byte array (3)
#
# Then per-row finishers:
#   *(byte*)(lVar2 + uVar57)  // N bytes
#   *(byte*)(lVar4 + uVar57)  // N bytes
#   *(byte*)(lVar3 + uVar57)  // N bytes
#
# Matrix-vector:
#   bias = *(byte*)(lVar8 + lVar38)            // N bytes
#   matrix elems: *(byte*)(lVar7 + lVar50 + uVar57)  // outer lVar50 grows by N
# So lVar7 is the N*N matrix.

# Pointers also used in final hash:
#   lVar9  → N bytes
#   lVar40 → text region (uVar52 bytes)

# Layout based on C's order of array introduction (and pointer arithmetic in asm):
# (asm pointers stored at [rsp+0x?] in order):
#   lVar38 (data1, N bytes)
#   lVar50 (data2, N bytes)
#   lVar1  (data3, N bytes)
#   lVar2  (N bytes for finisher)
#   lVar3  (N bytes for finisher)
#   lVar4  (N bytes for finisher)
#   lVar5  (E bytes edge1)
#   lVar6  (E bytes edge2)
#   lVar34 (E bytes edge3)
#   lVar7  (N*N matrix bytes)
#   lVar8  (N bytes bias)
#   lVar9  (N bytes for final hash)
#   4*uVar46 = 28 bytes (text-related count?)
#   uVar52 size (4 bytes)
#   lVar40 (uVar52 bytes text)
#   tail uVar57 hash check (4 bytes)

data1   = list(core[off:off+N]); off += N
data2   = list(core[off:off+N]); off += N
data3   = list(core[off:off+N]); off += N
fin1    = list(core[off:off+N]); off += N
fin2    = list(core[off:off+N]); off += N
fin3    = list(core[off:off+N]); off += N
edge1   = list(core[off:off+E]); off += E
edge2   = list(core[off:off+E]); off += E
edge3   = list(core[off:off+E]); off += E
matrix  = list(core[off:off+N*N]); off += N*N
bias    = list(core[off:off+N]); off += N
final_N = list(core[off:off+N]); off += N
print(f'off after main arrays = {off} (expected 0x4d + 6N + 3E + N*N + 2N = {0x4d + 6*N + 3*E + N*N + 2*N})')
print(f'  remaining = {len(core) - off} bytes')

# uVar46 = 7, so 4*uVar46 = 28 bytes
extra_28 = list(core[off:off+28]); off += 28
size_text = struct.unpack('<I', core[off:off+4])[0]; off += 4
print(f'text region size = {size_text}, current off = {off}')
text = list(core[off:off+size_text]); off += size_text
tail = list(core[off:off+4]); off += 4
print(f'final off = {off}, total = {len(core)}')

# Map C's lVar names → arrays
arrays = {
    'local_390': local_390,
    'local_36b': local_36b,
    'data1_lV38': data1, 'data2_lV50': data2, 'data3_lV1': data3,
    'fin1_lV2': fin1, 'fin2_lV4': fin2, 'fin3_lV3': fin3,  # note swap fin2/fin3 if needed
    'edge1_lV5': edge1, 'edge2_lV6': edge2, 'edge3_lV34': edge3,
    'matrix_lV7': matrix,
    'bias_lV8': bias,
    'finalN_lV9': final_N,
    'extra28': extra_28,
    'text_lV40': text,
}
print('\nArrays summary:')
for k, v in arrays.items():
    print(f'  {k:18s}: len={len(v):4d}, first 8 = {v[:8]}')

import json
open('layout.json', 'w').write(json.dumps({
    'uVar27_hash': hex(uVar27_hash),
    'Var59_hash': hex(Var59_hash),
    'uVar46': uVar46,
    'size_text': size_text,
    'arrays_lengths': {k: len(v) for k, v in arrays.items()},
    'tail_hash': struct.unpack('<I', bytes(tail))[0],
}, indent=2))
print('\nWrote layout.json')
