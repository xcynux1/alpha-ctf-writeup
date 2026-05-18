#!/usr/bin/env python3
"""Gradient-descent-style search.

Hypothesis: leak is gradient of CE loss wrt input.
If we treat input as 16 nibbles (each 0-15), and leak as 64-dim, then maybe
leak[i] corresponds to gradient wrt bit i (4 bits per nibble).

Strategy: pick target class, step input bits to descend gradient.
Output converged input; check if it looks like a flag.
"""
import socket, json, statistics, random
from collections import defaultdict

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

def avg_leak(s, hex_str, n=6):
    vals = defaultdict(list)
    classes = []
    for _ in range(n):
        try: r = query(s, hex_str)
        except: return None, None
        if r is None: continue
        classes.append(r['class'])
        for i, v in enumerate(r['leak']):
            if v is not None:
                vals[i].append(v)
    means = [statistics.mean(vals[i]) if vals[i] else 0 for i in range(64)]
    cls = statistics.mode(classes) if classes else None
    return cls, means

# Try: starting from random, descend gradient until class converges to highest class seen
random.seed(0)
hex_chars = '0123456789abcdef'

s = session()
x_bits = [random.randint(0, 1) for _ in range(64)]  # 64-bit input as bit vector
def bits_to_hex(bits):
    out = ''
    for nib in range(16):
        v = 0
        for b in range(4):
            v = (v << 1) | bits[nib*4 + b]
        out += format(v, 'x')
    return out

class_history = []
for step in range(30):
    hex_str = bits_to_hex(x_bits)
    cls, leak = avg_leak(s, hex_str, n=4)
    if cls is None:
        s.close(); s = session(); continue
    class_history.append(cls)
    # Flip the bit with largest positive gradient (descent direction)
    # If leak is gradient of CE wrt input bits, then -leak is descent.
    idx = max(range(64), key=lambda i: abs(leak[i]))
    # Toggle that bit
    x_bits[idx] ^= 1
    print(f'step {step:2d}: {hex_str} class={cls} max|leak|@{idx}={leak[idx]:.1f}')
s.close()

print(f'\nClass history: {class_history}')
print(f'Final hex: {bits_to_hex(x_bits)}')
