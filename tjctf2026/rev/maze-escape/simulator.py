#!/usr/bin/env python3
"""Python simulator of the maze-escape validation (lines 376-510 of decompiled.c)."""
import struct

CORE = open('maze_core_decrypted.bin', 'rb').read()
STATE = open('state.bin', 'rb').read()   # 32-byte key (post-breadcrumb-mixer)
N = 26
E = N * (N - 1) // 2

CHARSET = b'abcdefghijklmnopqrstuvwxyz0123456789_'
CHAR2IDX = {c: i for i, c in enumerate(CHARSET)}

H_uVar27 = struct.unpack('<Q', CORE[24:32])[0]
H_Var59  = struct.unpack('<Q', CORE[32:40])[0]
uVar46   = struct.unpack('<H', CORE[20:22])[0]

off = 40
local_390 = CORE[off:off+37]; off += 37
local_36b = CORE[off:off+N]; off += N
data1   = CORE[off:off+N]; off += N    # lVar38 (offset 103) — init uVar37
data2   = CORE[off:off+N]; off += N    # lVar50 (offset 129) — init uVar36
data3   = CORE[off:off+N]; off += N    # lVar1  (offset 155) — init uVar21
fin_lV2 = CORE[off:off+N]; off += N    # lVar2  (offset 181) — uVar36 finisher coeff
fin_lV3 = CORE[off:off+N]; off += N    # lVar3  (offset 207) — used inside (% 37 + uVar21 + ...)
fin_lV4 = CORE[off:off+N]; off += N    # lVar4  (offset 233) — additive in val formula
edge1 = CORE[off:off+E]; off += E
edge2 = CORE[off:off+E]; off += E
edge3 = CORE[off:off+E]; off += E
matrix = CORE[off:off+N*N]; off += N*N
bias_arr = CORE[off:off+N]; off += N
finalN = CORE[off:off+N]; off += N
off += 4*uVar46
size_text = struct.unpack('<I', CORE[off:off+4])[0]; off += 4
text = CORE[off:off+size_text]; off += size_text

def u32(x): return x & 0xffffffff
def u64(x): return x & 0xffffffffffffffff
def rol32(x, n): n &= 31; x = u32(x); return u32((x << n) | (x >> (32 - n)))
def rol64(x, n): n &= 63; x = u64(x); return u64((x << n) | (x >> (64 - n)))

def fxhash(data, length):
    h = 0x6d2b79f5
    for i in range(length):
        v = u32(((i * 0x13) & 0xff) + data[i]) ^ h
        h = rol32(u32(v * 0x27d4eb2d), 11)
    return h

# Precomputed constants
uVar23_state = fxhash(STATE, 32)
print(f'uVar23 (hash of state) = 0x{uVar23_state:08x}')

def simulate(inner_str):
    inner_bytes = inner_str.encode() if isinstance(inner_str, str) else inner_str
    assert len(inner_bytes) == N
    inp = b'tjctf{' + inner_bytes + b'}'
    sVar26 = 33

    # === Step 1: map chars ===
    local_288 = [0]*N
    for i in range(N):
        idx = CHAR2IDX[inner_bytes[i]]
        local_288[i] = local_390[idx]

    # === Step 2: local_268 + local_428 ===
    local_268 = [0]*N
    local_428 = [0]*N
    for i in range(N):
        bVar29 = local_288[local_36b[i]]
        local_268[i] = bVar29
        uVar37 = data1[i] % 37
        uVar36 = data2[i] % 37
        uVar21 = data3[i] % 37
        for j in range(i):
            bVar10 = local_268[j]
            uVar33 = j + (i * (i-1)) // 2   # uVar28 in C = ((i-1)*i)/2
            uVar37 = (uVar37 + (edge1[uVar33] * bVar10) % 37) % 37
            uVar36 = (uVar36 + ((bVar10 * bVar10) % 37) * edge2[uVar33]) % 37
            # iVar56: per decomp, "iVar56 = extraout_EDX + bVar10" — extraout_EDX is
            # signaled by Ghidra as undefined. Per asm at 0x1ae6-0x1af5:
            #   `mov rax, [rsp+0x58]` then `movzx eax, [rax+uVar57]` — reads a byte
            #   from another array.
            # Actually re-reading: the C says
            #   `iVar56 = extraout_EDX + (uint)bVar10`
            #   `uVar21 = ((iVar56 + (iVar56/0x25 + (iVar56>>0x1f)) * -0x25) * uVar33_byte ...)`
            # The (iVar56/0x25 + (iVar56>>0x1f))*-0x25 is the standard "signed mod 37"
            # idiom: x mod 37 where x can be negative.
            # extraout_EDX likely = previous uVar37 (the just-computed value).
            # Or it's the outer-loop counter i. Let me look at asm directly.
            # Per asm 0x1c8b → 0x1b4a: edx = j (reset each iter), then edx += bVar10.
            iVar56 = j + bVar10  # always non-negative
            uVar21 = (uVar21 + ((iVar56 % 37) * edge3[uVar33]) % 37) % 37

        bVar29_mod = bVar29 % 37
        uVar37 = (bVar29_mod + uVar37) % 37
        uVar36 = ((fin_lV2[i] % 37) * uVar37 + bVar29_mod * bVar29_mod + uVar36) % 37
        val = (uVar37 * 0x11
               + fin_lV4[i]
               + ((uVar37 * uVar37) % 37) * 0x47
               + uVar36 * 0x1f
               + ((bVar29_mod * uVar36) % 37) * 0x3b
               + ((fin_lV3[i] % 37 + uVar21 + uVar37 * uVar36) % 37) * 0x2b) % 251
        local_428[i] = val

    # === Step 3: matrix-vector → local_3e8 ===
    local_3e8 = [0]*N
    for i in range(N):
        acc = bias_arr[i]
        for j in range(N):
            acc += matrix[i*N + j] * local_428[j]
        local_3e8[i] = acc % 251

    # === Step 4: final hash mixing ===
    PI = 0x243f6a8885a308d3
    NEG = (-0x61c8864680b583eb) & 0xffffffffffffffff
    uVar57 = u64(uVar23_state ^ PI)
    uVar23_inp = fxhash(inp, sVar26)
    uVar28 = u64((sVar26 << 32) ^ uVar23_inp ^ 0x13198a2e03707344)

    for uVar33 in range(sVar26):
        uVar39 = uVar33 % N
        # uVar45 = pack(local_428[uVar39], local_288[uVar39], local_268[(uVar33*3+1)%N],
        #              finalN[(uVar33*7+3)%N], local_3e8[(uVar33*5+2)%N])
        uVar45 = (
            ((local_428[uVar39] & 0xffff) << 16)
            | (local_288[uVar39] & 0xff)
            | ((local_268[(uVar33*3 + 1) % N] & 0xff) << 8)
            | ((finalN[(uVar33*7 + 3) % N] & 0xff) << 56)
            | ((local_3e8[(uVar33*5 + 2) % N] & 0xffff) << 32)
        )
        # uVar57 = ((text[((uVar28&0xffff)+uVar33*0x71) % uVar46] ^ (inp[uVar33] << shift) ^ uVar57)
        #          + NEG + uVar45)
        text_idx = ((uVar28 & 0xffff) + uVar33 * 0x71) % size_text   # uVar46 → wait, C says % uVar46 BUT uVar46 was earlier reassigned
        # Re-read C: `uVar46 = (ulong)*(ushort *)(__ptr_00 + 5);` → at offset 20 = 7
        # Then `if (uVar55 * 9 + 0x55 + uVar28 * 3 + uVar55 * uVar55 + uVar46 * 4 <= uVar57)` — uses uVar46 + uVar28
        # uVar28 was `Var59` (qword at offset 32) cast somewhere... wait that's a different var
        # Actually uVar28 was assigned earlier as `uVar28 = (ulong)uVar42` where uVar42 = edges = 325
        # Hmm — variable shadowing is BIG issue in Ghidra C
        # Looking at asm 0x17a1: lea r8, [r12 + 0x4d] — so 0x4d is constant
        # Real text region size = uVar52 from `*(uint*)(...+lVar40)` — which is OUR `size_text`
        # And modulo for text[] is `uVar52` (size_text). Let me check more carefully.
        # Actually re-reading C: `*(byte *)(lVar40 + ((uVar28 & 0xffff) + uVar33 * 0x71) % uVar46)`
        # uVar46 here was REASSIGNED at line 348: `uVar46 = (ulong)uVar52;` BEFORE the loop
        # uVar52 = *(uint*)((long)__ptr_00 + lVar40) = the 4-byte size right before text
        # So uVar46 used in loop = size_text = 12288
        text_idx = ((uVar28 & 0xffff) + uVar33 * 0x71) % size_text
        shift = ((uVar33 & 7) * 8) & 63
        uVar57 = u64((text[text_idx] ^ ((inp[uVar33] << shift) & 0xffffffffffffffff) ^ uVar57) + NEG + uVar45)
        sVar30 = (inp[uVar33] & 0x1f) + 1
        uVar57 = rol64(uVar57, sVar30)
        uVar39_b = ((bias_arr[uVar39] & 0xff) << 40) + uVar45 + uVar57
        sVar30 = ((uVar57 >> 0x3b) & 0xff) + 1
        # uVar28 = (matrix[uVar33 % N*N] << 24 ^ 0xd1b54a32d192ed03) + (rol64(uVar39_b, sVar30) ^ uVar28)
        uVar28 = u64(
            (((matrix[uVar33 % (N*N)] & 0xff) << 24) ^ 0xd1b54a32d192ed03)
            + (rol64(uVar39_b, sVar30) ^ uVar28)
        )

    # === Step 5: 4096-iter mixer ===
    for lVar38 in range(0x1000):
        idx_t = ((((uVar57 ^ uVar28) & 0xffff) + lVar38 * 0x11) % size_text)
        bVar29 = text[idx_t]
        sVar30 = ((bVar29 ^ (lVar38 & 0xff)) & 0x1f) + 1
        bVar10 = matrix[(lVar38 * 0x13 + 7) % (N*N)]
        edge_idx = (lVar38 * 0x17 + 5) % E
        # CONCAT11(bVar10, bVar29) = (bVar10 << 8) | bVar29
        val = ((edge1[edge_idx] & 0xff) << 32) + ((bVar10 << 8) | bVar29) + lVar38
        # Wait — C says lVar5 which is edge1. But edge1[(lVar38*0x17+5)%E]
        uVar57 = u64(val ^ uVar57)
        uVar57 = rol64(uVar57, sVar30)
        sVar30 = ((uVar57 >> 0x3d) & 0xff) + 1
        text_idx2 = (lVar38 + bVar10) % size_text
        uVar28 = u64((text[text_idx2] & 0xff) * 0x10000 + uVar28 + 0x94d049bb133111eb + uVar57)
        uVar28 = rol64(uVar28, sVar30)

    return uVar57, uVar28

if __name__ == '__main__':
    import sys
    inner = sys.argv[1] if len(sys.argv) > 1 else 'a' * N
    uV57, uV28 = simulate(inner)
    print(f'\nFor inner={inner!r}:')
    print(f'  uVar57 = 0x{uV57:016x}')
    print(f'  uVar28 = 0x{uV28:016x}')
    print(f'TARGET uVar27 = 0x{H_uVar27:016x} {"✓" if uV57==H_uVar27 else "✗"}')
    print(f'TARGET Var59  = 0x{H_Var59:016x} {"✓" if uV28==H_Var59 else "✗"}')
