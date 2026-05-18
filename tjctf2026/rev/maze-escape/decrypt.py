#!/usr/bin/env python3
"""Decrypt maze_core.bin using the breadcrumb-derived key from state.bin.
Replicates FUN_001022c0 (FxHash) and the per-byte stream cipher from main.
"""

def u32(x):
    return x & 0xffffffff

def rol32(x, n):
    n &= 31
    x = u32(x)
    return u32((x << n) | (x >> (32 - n)))

def rol8(x, n):
    n &= 7
    x &= 0xff
    return ((x << n) | (x >> (8 - n))) & 0xff

def fxhash(data, length):
    """FUN_001022c0: hash = 0x6d2b79f5; for i: v = ((i*0x13)&0xff + data[i]) ^ hash; hash = rol32(v*0x27d4eb2d, 11)"""
    h = 0x6d2b79f5
    for i in range(length):
        v = u32(((i * 0x13) & 0xff) + data[i]) ^ h
        h = rol32(u32(v * 0x27d4eb2d), 11)
    return h

key = bytearray(open('state.bin', 'rb').read())
assert len(key) == 32, len(key)
core = bytearray(open('maze_core.bin', 'rb').read())
print(f'key: {key.hex()}')
print(f'core: {len(core)} bytes, first 16: {bytes(core[:16]).hex()}')

# Compute initial hash
h22 = u32(fxhash(key, 0x20) ^ 0xa5f19d27)
print(f'h22 init: 0x{h22:08x}')

# Decrypt
uVar52 = 0x25
for uVar27 in range(len(core)):
    uVar23 = uVar27 & 0xffffffff
    bVar18 = uVar27 & 0xff
    bVar10 = key[uVar23 & 0x1f]
    bVar11 = key[(uVar23 + 7) & 0x1f]
    uVar36 = u32((h22 >> 0x18) ^ bVar10 ^ uVar52)
    uVar52 = u32(uVar52 + 0x71)
    bVar41 = key[(uVar23 + 0x13) & 0x1f]
    bVar31 = (uVar27 >> 1) & 7
    uVar36 = u32(rol8(bVar11, bVar18 & 7) ^ uVar36 ^ rol8(bVar41, bVar31))
    bVar41 = uVar36 & 0xff
    core[uVar27] ^= bVar41  # DECRYPT
    h22 = u32(key[(uVar23 + 3) & 0x1f] ^ h22 ^ (uVar36 & 0xff))
    sVar30 = ((bVar41 ^ bVar18) & 0xf) + 1
    h22 = u32(rol32(h22, sVar30) + 0x9e3779b9 + uVar23)
    bVar11_new = h22 & 0xff
    key[uVar23 & 0x1f] = u32(bVar10 + (uVar27 >> 2) + bVar41 + bVar11_new) & 0xff
    idx = (uVar23 + 0xb) & 0x1f
    key[idx] ^= rol8(bVar11_new, bVar18 & 7)

print(f'\nDecrypted maze_core, first 64 bytes:')
print(' '.join(f'{b:02x}' for b in core[:64]))
print(f'\nFinal h22 (expected inner_len) = 0x{h22:08x} = {h22}')

# Save decrypted version
open('maze_core_decrypted.bin', 'wb').write(bytes(core))

# Parse header
import struct
magic = struct.unpack('<I', core[0:4])[0]
sVar17 = struct.unpack('<H', core[4:6])[0]
uVar15 = struct.unpack('<H', core[6:8])[0]
N = struct.unpack('<H', core[8:10])[0]          # uVar14 = num nodes
sVar51 = struct.unpack('<H', core[10:12])[0]   # sentinel 0xfb
sVar13 = struct.unpack('<H', core[12:14])[0]   # ver_minor = 11
b14 = core[14]; b15 = core[15]
sVar16 = struct.unpack('<H', core[16:18])[0]   # 0x25 = 37 charset
edges = struct.unpack('<H', core[18:20])[0]
b20_21 = struct.unpack('<H', core[20:22])[0]
b22 = core[22]; b23 = core[23]
print(f'\n=== Decoded header ===')
print(f'magic = "MZV8"')
print(f'sVar17 (ver_major)= {sVar17}')
print(f'uVar15 (offset 6) = {uVar15}')
print(f'N (nodes) = {N}')
print(f'sVar51 = 0x{sVar51:04x}')
print(f'sVar13 (ver_minor)= {sVar13}')
print(f'sVar16 (charset)  = {sVar16}')
print(f'edges = {edges} (expected N*(N-1)/2 = {N*(N-1)//2})')
print(f'b20-21 = 0x{b20_21:04x}')
print(f'\nExpected inner_len = final h22 = {h22}')
# Var59 was qword at offset 32 + 2 more bytes
qwd_24 = struct.unpack('<Q', core[24:32])[0]
print(f'qword at offset 24 = 0x{qwd_24:016x}')
qwd_32 = struct.unpack('<Q', core[32:40])[0]
print(f'qword at offset 32 = 0x{qwd_32:016x}')
b40_41 = struct.unpack('<H', core[40:42])[0]
print(f'short at offset 40 = 0x{b40_41:04x}')
