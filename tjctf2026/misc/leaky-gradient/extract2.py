#!/usr/bin/env python3
"""Test linearity and check anomaly positions 4,9,13,14.

Tests in ONE session:
1. Baseline '0'*16 with 50 queries → b
2. At pos 0: query nibble values 1, 2, 4, 8 (20 each) — check if linear
3. At positions 4, 9, 13, 14: detailed query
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
print('Baseline (40 queries, "0"*16)...')
c0, b = gather(s, '0'*16, n=40)
print(f'  class={c0}')

# Linearity test at pos 0
print('\nLinearity test at nibble pos 0 (values 1,2,4,8,15):')
results = {}
for val in [1, 2, 4, 8, 15]:
    inp = format(val, 'x') + '0'*15
    cls, leak = gather(s, inp, n=20)
    diff = leak - b
    results[val] = diff
    print(f'  val={val:2d}: class={cls}, diff[0:4] = {diff[:4].round(2)}, diff[10:14] = {diff[10:14].round(2)}')
    # Predict if linear: diff_val = (val/8) * diff_at_8
if 8 in results:
    base = results[8] / 8
    print('\nLinearity check (diff per unit at pos 0):')
    for val in [1, 2, 4, 15]:
        if val in results:
            ratio = results[val] / val
            err = np.abs(ratio - base).mean()
            print(f'  val={val}: mean |ratio - base| = {err:.3f} (should be ~0 if linear)')

# Check anomaly positions: try nibble 8 at positions 0..15 again with more queries
print('\nDetailed check at "anomaly" positions 4, 9, 13, 14:')
for p in [4, 9, 13, 14]:
    inp = '0' * p + '8' + '0' * (15 - p)
    cls, leak = gather(s, inp, n=40)
    diff = leak - b
    print(f'  pos {p}: class={cls}, diff[:8]={diff[:8].round(2)}')
    print(f'           diff std = {diff.std():.2f}, mean = {diff.mean():.2f}')
s.close()
