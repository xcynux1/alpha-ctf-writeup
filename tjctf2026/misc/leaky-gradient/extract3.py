#!/usr/bin/env python3
"""Extract full W (64x64) and b (64) in one session.

Model: leak(x) = W @ bits(x) + b
where bits(x) is the 64-bit representation of the 16-hex-char input.

For each bit position b in 0..63:
- input with ONLY bit b set: leak = W[:, b] + b_bias
- W[:, b] = leak - b_bias

Bit b is at nibble (b // 4), bit-in-nibble (b % 4). Hex value = 1 << (3 - b%4).
"""
import socket, json, statistics
from collections import defaultdict
import numpy as np

def session():
    s = socket.create_connection(('tjc.tf', 31002), timeout=10)
    s.settimeout(3)
    try:
        while True:
            c = s.recv(8192)
            if not c or b'exit' in c: break
    except: pass
    return s

def query(s, hex_str):
    s.send(hex_str.encode() + b'\n')
    s.settimeout(5)
    buf = b''
    while True:
        try: c = s.recv(8192)
        except: break
        if not c: break
        buf += c
        if b'\n' in buf: break
    line = buf.split(b'\n')[0]
    try: return json.loads(line)
    except: return None

def gather(s, hex_str, n=15):
    vals = defaultdict(list)
    cls_counts = defaultdict(int)
    for _ in range(n):
        try: r = query(s, hex_str)
        except: return None, None
        if r is None: continue
        cls_counts[r['class']] += 1
        for i, v in enumerate(r['leak']):
            if v is not None:
                vals[i].append(v)
    means = np.array([statistics.mean(vals[i]) if vals[i] else 0.0 for i in range(64)])
    cls = max(cls_counts, key=cls_counts.get) if cls_counts else None
    return cls, means

def bit_to_hex(bit_idx):
    """Bit b (0..63): nibble = b//4, bit in nibble = b%4 (MSB=0)."""
    nibble = bit_idx // 4
    bit_in_nibble = bit_idx % 4
    val = 1 << (3 - bit_in_nibble)  # MSB is bit 0
    return '0' * nibble + format(val, 'x') + '0' * (15 - nibble)

s = session()

# Baseline (more queries for precision)
print('Baseline (60 queries of "0"*16)...')
c0, b = gather(s, '0'*16, n=60)
print(f'  class={c0}')

# Extract each of 64 bits
W = np.zeros((64, 64))
print('Extracting 64 bit columns (15 queries each = 960 queries):')
classes_per_bit = {}
for bit_i in range(64):
    inp = bit_to_hex(bit_i)
    cls, leak = gather(s, inp, n=15)
    classes_per_bit[bit_i] = cls
    W[:, bit_i] = leak - b
    if bit_i % 8 == 0:
        print(f'  bit {bit_i:2d} (input {inp[:8]}...): class={cls}')

s.close()

np.save('W_full.npy', W)
np.save('b_full.npy', b)
print('\n=== Saved W (64,64) and b (64,) ===')
print(f'W mean={W.mean():.3f}, std={W.std():.3f}, range=[{W.min():.1f}, {W.max():.1f}]')
print(f'b mean={b.mean():.3f}, std={b.std():.3f}, range=[{b.min():.1f}, {b.max():.1f}]')
print(f'Classes per bit: {[classes_per_bit[i] for i in range(64)]}')

# Look for FLAG patterns:
# 1. Per-row of W (each leak position gets a "fingerprint" of 64 weights)
# 2. Per-column of W (each input bit has effect across all 64 leak positions)
# 3. b as bytes?

# Try b as bytes (round + interpret)
b_int = b.round().astype(int)
print(f'\nb rounded: {b_int}')
print(f'b mod 256 as bytes: {bytes((v % 256) for v in b_int)!r}')

# 8 bytes from 64 bits — for each group of 8 W rows, see if they encode something
# Look at b sign as bits
bits_from_b = (b > 0).astype(int)
print(f'\nb sign bits: {bits_from_b}')
bytes_from_b = bytes(int(''.join(str(x) for x in bits_from_b[i:i+8]), 2) for i in range(0, 64, 8))
print(f'b as 8 bytes (sign bits): {bytes_from_b!r}')
