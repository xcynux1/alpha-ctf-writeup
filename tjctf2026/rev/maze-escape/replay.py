#!/usr/bin/env python3
"""Replay the breadcrumb-derivation loop (input-independent) then decrypt
maze_core.bin, parse header, and prepare for path-finding.

Replicates the C from FUN_001011e0 lines 162-237 (first big do-while loop).
"""
import os, struct

def u32(x):
    return x & 0xffffffff

def rol32(x, n):
    n &= 31
    x = u32(x)
    return u32((x << n) | (x >> (32 - n)))

def ror32(x, n):
    n &= 31
    x = u32(x)
    return u32((x >> n) | (x << (32 - n)))

# Initial state
uVar23 = 0xc0dec0de
uVar37 = 0x91e10da5
uVar36 = 0x1f123bb5
uVar22 = 0xa3c59ac3

state = bytearray(32)   # local_2c8 + local_2b8 (32 bytes total)
iVar56 = 0

uVar52 = 0
while uVar52 != 0xb:  # 11 rounds
    fname = f'breadcrumbs/breadcrumb_{uVar52:02d}.bin'
    data = open(fname, 'rb').read()
    size = len(data)
    print(f'Round {uVar52}: {fname} ({size} bytes)')

    iVar20 = u32(uVar52 * 0x83)
    uVar21 = uVar52 + 1
    uVar54 = u32(uVar21 * 0x10101)

    # First loop: byte-by-byte over breadcrumb
    for cnt in range(size):
        b = data[cnt]
        uVar32 = u32(b + iVar20)
        iVar20 = u32(iVar20 + 0x11)
        uVar53 = uVar32 & 0xff
        sVar30 = (uVar32 & 7) + 1   # 1..8

        # Round update
        uVar22 = u32((uVar53 + uVar23) ^ uVar22)
        uVar22 = u32(rol32(uVar22, sVar30) + 0x9e3779b9)
        uVar36 = u32((uVar53 ^ uVar22) + uVar36)
        sVar30b = ((uVar22 >> 0x1b) & 0xf) + 1
        uVar36 = u32(ror32(uVar36, sVar30b) ^ 0x85ebca6b)
        uVar37 = u32(uVar37 * 0x45d9f3b + uVar54 + uVar53 + uVar36)
        uVar23 = u32(uVar53 * 0x101 ^ uVar23 ^ uVar37)
        bVar10 = ((uVar52 & 0xff) + cnt) & 0x1f
        uVar23 = rol32(uVar23, bVar10)
        # XOR mix into state
        idx = (iVar56 + cnt) & 0x1f
        b_xor = ((uVar22) ^ (uVar36) ^ (uVar37) ^ (uVar23)) & 0xff
        state[idx] ^= b_xor

    # Second loop: scramble state (32 bytes)
    iVar20 = (uVar52 & 0xff) * 0xb
    for lVar38 in range(0x20):
        bVar11 = lVar38 & 0xff
        cVar19 = cnt & 0xff   # uses last cnt from prior loop, then increments
        # actually re-reading C: uVar27 = (uint)((int)uVar27 + (uVar52 & 0xff))
        # cVar19 is char form of pre-increment uVar27
        # But initially uVar27 was from while loop's last value (size)
        # Let me re-read the decomp carefully

        # From C:
        #   bVar11 = (byte)lVar38;
        #   cVar19 = (char)uVar27;
        #   uVar27 = (ulong)((int)uVar27 + (uVar52 & 0xff));
        #   bVar10 = (byte)iVar20;
        #   iVar20 = iVar20 + 0x1d;
        #   local_2c8[lVar38] = local_2c8[lVar38] + cVar19 + 'I' +
        #        ((uVar36 >> (bVar11+3 & 7)) ^ (uVar22 >> (bVar11 & 7)) ^
        #         (uVar37 >> (bVar11+5 & 7)) ^ (uVar23 >> (bVar11+1 & 7))) ^ bVar10;
        # So we need to track uVar27 from first loop's end value
        pass  # rewrite below

    # Scramble loop: per asm at 0x146f, EAX starts at 0 (call 0x22b0 returned 0 to exit).
    # Each iter: ecx = state[i] + eax + mix4 + 0x49; then eax += uVar52
    # Ghidra's "uVar27" here is a misnamed variable; actual init is 0.
    uVar27_scramble = 0
    iVar20 = (uVar52 & 0xff) * 0xb
    for lVar38 in range(0x20):
        bVar11 = lVar38 & 0xff
        cVar19 = uVar27_scramble & 0xff  # current uVar27 byte
        uVar27_scramble = u32(uVar27_scramble + (uVar52 & 0xff))
        bVar10 = iVar20 & 0xff
        iVar20 = u32(iVar20 + 0x1d)
        mix = (((uVar36 >> ((bVar11 + 3) & 7)) ^
                (uVar22 >> (bVar11 & 7)) ^
                (uVar37 >> ((bVar11 + 5) & 7)) ^
                (uVar23 >> ((bVar11 + 1) & 7))) & 0xff)
        # Per C: state[lVar38] = (state[lVar38] + cVar19 + 'I' + mix) ^ bVar10
        val = (state[lVar38] + (cVar19 if cVar19 < 128 else cVar19 - 256) + ord('I') + mix) & 0xff
        val ^= bVar10
        state[lVar38] = val

    iVar56 = u32(iVar56 + 0x11)
    uVar52 += 1

print('\nFinal 32-byte state (breadcrumb-derived key):')
print(' '.join(f'{b:02x}' for b in state))

# Save for next step
open('state.bin', 'wb').write(bytes(state))
print('\nSaved to state.bin')
