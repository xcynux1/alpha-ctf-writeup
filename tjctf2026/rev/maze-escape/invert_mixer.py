#!/usr/bin/env python3
"""Backward inversion of the 4096-iter final mixer.

Forward iter:
  bVar29 = text[((uV57 ^ uV28) & 0xffff + l*0x11) % size_text]
  sV30   = ((bVar29 ^ l) & 0x1f) + 1
  bVar10 = matrix[(l*0x13 + 7) % NN]      (constant)
  edge_v = edge1[(l*0x17 + 5) % E]         (constant)
  val    = (edge_v << 32) + ((bVar10 << 8) | bVar29) + l
  uV57_xor = val ^ uV57
  uV57   = rol64(uV57_xor, sV30)
  sV30b  = ((uV57 >> 0x3d) & 0xff) + 1
  text2  = text[(l + bVar10) % size_text]   (constant)
  uV28_pre_rol = text2*0x10000 + uV28 + MAGIC + uV57
  uV28   = rol64(uV28_pre_rol, sV30b)
"""
import struct, random
from collections import deque

CORE = open('maze_core_decrypted.bin', 'rb').read()
N = 26
E = N * (N - 1) // 2
NN = N * N
MAGIC = 0x94d049bb133111eb

off = 40
local_390 = CORE[off:off+37]; off += 37
local_36b = CORE[off:off+N]; off += N
off += 6 * N
edge1 = CORE[off:off+E]; off += E
off += 2 * E
matrix = CORE[off:off+NN]; off += NN
off += 2 * N
off += 28
size_text = struct.unpack('<I', CORE[off:off+4])[0]; off += 4
text = CORE[off:off+size_text]; off += size_text

H_uVar27 = struct.unpack('<Q', CORE[24:32])[0]
H_Var59  = struct.unpack('<Q', CORE[32:40])[0]

def u64(x): return x & 0xffffffffffffffff
def rol64(x, n): n &= 63; x = u64(x); return u64((x << n) | (x >> (64 - n)))
def ror64(x, n): n &= 63; x = u64(x); return u64((x >> n) | (x << (64 - n)))

# Precompute per-iter constants
ITER_CONST = []
for l in range(0x1000):
    bVar10 = matrix[(l*0x13 + 7) % NN]
    edge_v = edge1[(l*0x17 + 5) % E]
    text2  = text[(l + bVar10) % size_text]
    ITER_CONST.append((l, bVar10, edge_v, text2))


def forward_step(uV57, uV28, l, bVar10, edge_v, text2):
    idx_t = (((uV57 ^ uV28) & 0xffff) + l * 0x11) % size_text
    bVar29 = text[idx_t]
    sV30 = ((bVar29 ^ (l & 0xff)) & 0x1f) + 1
    val = ((edge_v & 0xff) << 32) + ((bVar10 << 8) | bVar29) + l
    uV57 = u64(val ^ uV57)
    uV57 = rol64(uV57, sV30)
    sV30b = ((uV57 >> 0x3d) & 0xff) + 1
    uV28 = u64(text2 * 0x10000 + uV28 + MAGIC + uV57)
    uV28 = rol64(uV28, sV30b)
    return uV57, uV28


def backward_candidates(uV57_post, uV28_post, l, bVar10, edge_v, text2):
    """Yield possible (uV57_pre, uV28_pre) for this iter."""
    # Step: undo uV28 rol
    sV30b = ((uV57_post >> 0x3d) & 0xff) + 1
    uV28_pre_rol = ror64(uV28_post, sV30b)
    uV28_pre = u64(uV28_pre_rol - text2 * 0x10000 - MAGIC - uV57_post)

    # Step: undo uV57 rol — enumerate sV30 ∈ {1..32}
    for sV30 in range(1, 33):
        uV57_xor = ror64(uV57_post, sV30)
        # bVar29 must satisfy ((bVar29 ^ l) & 0x1f) + 1 == sV30
        # → (bVar29 ^ l) & 0x1f == sV30 - 1
        # → bVar29 & 0x1f == (sV30 - 1) ^ (l & 0x1f)
        bv_low = (sV30 - 1) ^ (l & 0x1f)
        for high in range(8):
            bVar29 = (high << 5) | bv_low
            val = ((edge_v & 0xff) << 32) + ((bVar10 << 8) | bVar29) + l
            uV57_pre = u64(uV57_xor ^ val)
            # Verify consistency: bVar29 == text[((uV57_pre ^ uV28_pre) & 0xffff + l*0x11) % size_text]
            idx_check = (((uV57_pre ^ uV28_pre) & 0xffff) + l * 0x11) % size_text
            if text[idx_check] == bVar29:
                yield uV57_pre, uV28_pre


def round_trip_test():
    random.seed(42)
    for trial in range(3):
        uV57_orig = random.getrandbits(64)
        uV28_orig = random.getrandbits(64)
        uV57, uV28 = uV57_orig, uV28_orig
        for l, b10, ev, t2 in ITER_CONST:
            uV57, uV28 = forward_step(uV57, uV28, l, b10, ev, t2)
        # Now backward
        uV57_post, uV28_post = uV57, uV28
        # Try to recover by backward-stepping through all iters
        # Branch on candidates; track stack
        success = False
        # Simple DFS with state at the END of each iter
        stack = [(0xfff, uV57_post, uV28_post, [])]   # (next_l_to_undo, uV57, uV28, history)
        steps = 0
        while stack:
            steps += 1
            if steps > 100000:
                print(f'  trial {trial}: stack exhausted after {steps} steps')
                break
            l_idx, uV57_now, uV28_now, hist = stack.pop()
            if l_idx < 0:
                # All iters undone — check vs original
                if uV57_now == uV57_orig and uV28_now == uV28_orig:
                    print(f'  trial {trial}: RECOVERED in {steps} steps')
                    success = True
                else:
                    continue
                break
            l, b10, ev, t2 = ITER_CONST[l_idx]
            cands = list(backward_candidates(uV57_now, uV28_now, l, b10, ev, t2))
            for uV57_pre, uV28_pre in cands:
                stack.append((l_idx - 1, uV57_pre, uV28_pre, hist + [l_idx]))
        if not success:
            print(f'  trial {trial}: FAILED (steps={steps})')


if __name__ == '__main__':
    print('Round-trip test:')
    round_trip_test()
