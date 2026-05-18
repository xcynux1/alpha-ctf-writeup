#!/usr/bin/env python3
"""Z3 model of the maze-escape validator.

26 input chars from [a-z0-9_] (charset of 37). Final constraints:
  uVar57 == 0xdd8db706389d19fe
  uVar28 == 0x8e0c6885592271ce

Strategy: encode the FULL forward simulator as Z3 bit-vector formula, including
the 4096-iter mixer. Use theory of arrays for table lookups.
"""
import struct
from z3 import (BitVec, BitVecVal, Solver, Or, And, Extract, Concat, ZeroExt,
                 RotateLeft, RotateRight, ULT, Array, BitVecSort, Store, Select,
                 If, sat, set_option, Function)

CORE = open('maze_core_decrypted.bin', 'rb').read()
STATE = open('state.bin', 'rb').read()
N = 26
E = N * (N - 1) // 2

CHARSET = b'abcdefghijklmnopqrstuvwxyz0123456789_'

# Header
H_uVar27 = struct.unpack('<Q', CORE[24:32])[0]
H_Var59  = struct.unpack('<Q', CORE[32:40])[0]
uVar46_orig = struct.unpack('<H', CORE[20:22])[0]

off = 40
local_390 = CORE[off:off+37]; off += 37
local_36b = CORE[off:off+N]; off += N
data1   = CORE[off:off+N]; off += N
data2   = CORE[off:off+N]; off += N
data3   = CORE[off:off+N]; off += N
fin_lV2 = CORE[off:off+N]; off += N
fin_lV3 = CORE[off:off+N]; off += N
fin_lV4 = CORE[off:off+N]; off += N
edge1 = CORE[off:off+E]; off += E
edge2 = CORE[off:off+E]; off += E
edge3 = CORE[off:off+E]; off += E
matrix = CORE[off:off+N*N]; off += N*N
bias_arr = CORE[off:off+N]; off += N
finalN = CORE[off:off+N]; off += N
off += 4*uVar46_orig
size_text = struct.unpack('<I', CORE[off:off+4])[0]; off += 4
text = CORE[off:off+size_text]; off += size_text

def u32(x): return x & 0xffffffff
def rol32(x, n):
    n &= 31; x = u32(x); return u32((x << n) | (x >> (32 - n)))

def fxhash(data, length):
    h = 0x6d2b79f5
    for i in range(length):
        v = u32(((i * 0x13) & 0xff) + data[i]) ^ h
        h = rol32(u32(v * 0x27d4eb2d), 11)
    return h

uVar23_state = fxhash(STATE, 32)
print(f'uVar23_state = 0x{uVar23_state:08x}')

# Z3 model
print('Building Z3 model...')
solver = Solver()
set_option('parallel.enable', True)

# Input chars: 26 6-bit unknowns, each must be in [0..36]
c = [BitVec(f'c{i}', 8) for i in range(N)]
for ci in c:
    solver.add(ULT(ci, 37))

# Step 1: char idx → local_288
# local_288[i] = local_390[c[i]] (where c[i] is the charset index)
# We model this as direct value substitution because local_390 is constant.
local_390_vals = list(local_390)
def lookup390(ci):
    """Returns BitVec(8) = local_390[ci]"""
    res = BitVecVal(local_390_vals[0], 8)
    for k in range(1, 37):
        res = If(ci == k, BitVecVal(local_390_vals[k], 8), res)
    return res

local_288 = [lookup390(c[i]) for i in range(N)]
# local_268[i] = local_288[local_36b[i]]  — local_36b is constant
local_268 = [local_288[local_36b[i]] for i in range(N)]

# Step 2: per-row local_428 — uses arithmetic mod 37 + mod 251
def mod37(x):
    """BV37 = x mod 37 (x is BV, may be 16+ bits)."""
    # Compute x mod 37 via x - 37 * (x / 37) (Z3 supports modulo)
    return ZeroExt(8 - x.size() % 8 if x.size() < 8 else 0, x) if False else (x - 37 * (x / 37))

print('Building per-row local_428...')
local_428 = []
for i in range(N):
    bVar29 = ZeroExt(8, local_268[i])  # 16 bits
    uVar37 = BitVecVal(data1[i] % 37, 16)
    uVar36 = BitVecVal(data2[i] % 37, 16)
    uVar21 = BitVecVal(data3[i] % 37, 16)
    for j in range(i):
        bVar10 = ZeroExt(8, local_268[j])
        uVar33 = j + (i * (i-1)) // 2
        # uVar37 = (uVar37 + edge1*bVar10 mod 37) mod 37
        prod1 = bVar10 * BitVecVal(edge1[uVar33], 16)
        uVar37 = (uVar37 + prod1 % 37) % 37
        # uVar36
        prod2 = ((bVar10 * bVar10) % 37) * BitVecVal(edge2[uVar33], 16)
        uVar36 = (uVar36 + prod2 % 37) % 37
        # uVar21
        iVar56 = BitVecVal(j, 16) + bVar10
        prod3 = (iVar56 % 37) * BitVecVal(edge3[uVar33], 16)
        uVar21 = (uVar21 + prod3 % 37) % 37
    bVar29_mod = bVar29 % 37
    uVar37 = (bVar29_mod + uVar37) % 37
    uVar36 = ((BitVecVal(fin_lV2[i] % 37, 16)) * uVar37 + bVar29_mod * bVar29_mod + uVar36) % 37
    val = (uVar37 * 0x11
           + BitVecVal(fin_lV4[i], 16)
           + ((uVar37 * uVar37) % 37) * 0x47
           + uVar36 * 0x1f
           + ((bVar29_mod * uVar36) % 37) * 0x3b
           + ((BitVecVal(fin_lV3[i] % 37, 16) + uVar21 + uVar37 * uVar36) % 37) * 0x2b) % 251
    local_428.append(val)

print('Building local_3e8 (matrix-vector)...')
local_3e8 = []
for i in range(N):
    acc = BitVecVal(bias_arr[i], 32)
    for j in range(N):
        m_ij = BitVecVal(matrix[i*N + j], 32)
        v_j = ZeroExt(32 - 16, local_428[j])
        acc = acc + m_ij * v_j
    local_3e8.append(acc % 251)

# Step 3: final hash mixing
# uVar57_init = uVar23_state ^ 0x243f6a8885a308d3
# uVar28_init: depends on FxHash of input (which depends on c)
# This part is the hard one — FxHash of 33-byte input with 6 fixed + 26 unknown + 1 fixed
PI = 0x243f6a8885a308d3
NEG = (-0x61c8864680b583eb) & 0xffffffffffffffff

uVar57 = BitVecVal(uVar23_state ^ PI, 64)

# Input is "tjctf{" + c[0..25] (each is the CHARSET char value, not index!) + "}"
# Wait — c[i] is the CHARSET INDEX (0-36). Actual byte = CHARSET[c[i]]
def input_byte(i):
    """Returns BV(8) for input byte at position i."""
    fixed_prefix = b'tjctf{'
    fixed_suffix = b'}'
    if i < 6:
        return BitVecVal(fixed_prefix[i], 8)
    if i == 32:
        return BitVecVal(fixed_suffix[0], 8)
    ci = c[i - 6]
    # Lookup CHARSET[ci]
    res = BitVecVal(CHARSET[0], 8)
    for k in range(1, 37):
        res = If(ci == k, BitVecVal(CHARSET[k], 8), res)
    return res

# FxHash of input — 33 byte hash, each iter is (((i*0x13)&0xff + byte) ^ h) * 0x27d4eb2d, rol 11
print('Building FxHash of input...')
input_bytes = [input_byte(i) for i in range(33)]
h = BitVecVal(0x6d2b79f5, 32)
for i in range(33):
    v = (ZeroExt(24, input_bytes[i]) + BitVecVal((i * 0x13) & 0xff, 32)) ^ h
    h = RotateLeft(v * BitVecVal(0x27d4eb2d, 32), 11)
uVar23_inp = h

uVar28 = (BitVecVal(33 << 32, 64) ^ ZeroExt(32, uVar23_inp) ^ BitVecVal(0x13198a2e03707344, 64))

print('Building 33-char loop...')
for uVar33 in range(33):
    uVar39 = uVar33 % N
    # uVar45 pack
    L428_v = ZeroExt(64-16, local_428[uVar39]) << 16
    L288_v = ZeroExt(64-8, local_288[uVar39])
    L268_idx = (uVar33*3 + 1) % N
    L268_v = ZeroExt(64-8, local_268[L268_idx]) << 8
    fN_idx = (uVar33*7 + 3) % N
    fN_v = BitVecVal(finalN[fN_idx] << 56, 64)
    L3e8_idx = (uVar33*5 + 2) % N
    L3e8_v = ZeroExt(64-16, local_3e8[L3e8_idx]) << 32
    uVar45 = L428_v | L288_v | L268_v | fN_v | L3e8_v

    # text_idx = ((uVar28 & 0xffff) + uVar33*0x71) % size_text
    text_idx = (ZeroExt(0, uVar28 & 0xffff) + BitVecVal(uVar33 * 0x71, 64)) % size_text
    # Need to look up text[text_idx] — use If-chain since size_text is big
    # SLOW for full table. Use Z3 Array instead.
    # text is constant, so encode as nested If or Array.
    text_arr = Array('text', BitVecSort(16), BitVecSort(8))
    # populate (only relevant indices, but size_text=12288 is small enough)
    # Actually we'd need to populate the array. Skip for now and use If-chain on values.

    # We'll use If-chain only for THIS index (text_idx is a single BV)
    # but that's still 12288 cases. Let's use Z3 Array properly.
    # ... too slow to encode 12288 stores. Defer to constraint-based approach.
    print(f'(SKIP) loop iter {uVar33} would need theory-of-arrays for text lookup')
    break

print('STOP — encoding text array in Z3 is impractical at full size.')
print('Need different approach: invert 4096-iter mixer + 33-char loop algebraically.')
