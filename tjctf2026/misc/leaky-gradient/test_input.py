#!/usr/bin/env python3
"""Test the candidate flag input AND also re-extract for a new session.
Hypothesis: bits that flip class to non-default = flag bits.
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
    nibble = bit_idx // 4
    bit_in_nibble = bit_idx % 4
    val = 1 << (3 - bit_in_nibble)
    return '0' * nibble + format(val, 'x') + '0' * (15 - nibble)

# Run multiple sessions to find consistent class-flip bits
sessions_data = []
for sess in range(3):
    s = session()
    c0, b = gather(s, '0'*16, n=30)
    print(f'\nSession {sess+1}: default class={c0}')
    flip_bits = []
    classes_seen = {c0: 0}
    bit_classes = {}
    for bit_i in range(64):
        inp = bit_to_hex(bit_i)
        cls, _ = gather(s, inp, n=8)
        bit_classes[bit_i] = cls
        if cls != c0:
            flip_bits.append(bit_i)
        classes_seen[cls] = classes_seen.get(cls, 0) + 1
    s.close()
    print(f'  classes_seen: {classes_seen}')
    print(f'  flip_bits (n={len(flip_bits)}): {flip_bits}')
    sessions_data.append((c0, flip_bits, bit_classes))

# Compare: is the SET of flip bits consistent across sessions?
print('\n=== Cross-session flip_bits comparison ===')
if len(sessions_data) >= 2:
    sets = [set(s[1]) for s in sessions_data]
    common = set.intersection(*sets) if sets else set()
    union = set.union(*sets) if sets else set()
    print(f'Intersection (always flip): {sorted(common)}')
    print(f'Union (ever flip): {sorted(union)}')
    print(f'Set sizes: {[len(s) for s in sets]}')
