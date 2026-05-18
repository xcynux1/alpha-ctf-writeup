#!/usr/bin/env python3
"""Extract W and b assuming linear leak: leak(x) = W @ x + b.

Strategy in ONE session:
- 30 queries baseline '0'*16 → b
- For each nibble position p (0..15), 16 queries with input where nibble p = '8', rest 0
- 16 * 16 = 256 queries
- Additionally test nibble p = '1' to verify linearity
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

def gather(s, hex_str, n=20):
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

s = session()
print('Extracting bias b (50 queries of "0"*16)...')
c0, b = gather(s, '0'*16, n=50)
print(f'  class={c0}, b[0:8] = {b[:8]}')

print('\nExtracting W column by column (16 nibble positions, value 8)...')
W = np.zeros((64, 16))
for p in range(16):
    inp = '0' * p + '8' + '0' * (15 - p)
    cls, leak_p = gather(s, inp, n=20)
    # leak = W @ x + b, where x_p = 8 (others 0)
    # → 8 * W[:, p] = leak - b
    W[:, p] = (leak_p - b) / 8.0
    print(f'  pos {p:2d}: class={cls}, W[0:4, {p}] = {W[:4, p].round(2)}')

s.close()

# Save extracted weights
np.save('extract_b.npy', b)
np.save('extract_W.npy', W)
print('\n=== Extracted W shape:', W.shape, 'b shape:', b.shape, '===')

# Inspect: maybe flag is encoded in W
# Try: per column (nibble position), interpret as float value or byte
print('\nW column means (per nibble position 0..15):')
print(W.mean(axis=0).round(2))
print('\nW column std:')
print(W.std(axis=0).round(2))
print('\nb (bias):')
print(b.round(2))
