#!/usr/bin/env python3
"""Test |leak| hypothesis: maybe flag input has smallest leak magnitude.

Random search: try random hex inputs, compute mean |leak|. The minimum should
be near the flag (if leak = gradient and flag is local min).
"""
import socket, json, statistics, random, math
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

def evaluate(s, hex_str, n=4):
    vals = defaultdict(list)
    classes = []
    for _ in range(n):
        try: r = query(s, hex_str)
        except BrokenPipeError: return None
        if r is None: continue
        classes.append(r['class'])
        for i, v in enumerate(r['leak']):
            if v is not None:
                vals[i].append(v)
    means = [statistics.mean(vals[i]) if vals[i] else 0 for i in range(64)]
    mag = math.sqrt(sum(v*v for v in means))
    cls = statistics.mode(classes) if classes else None
    return cls, mag, means

random.seed(42)

# Try random inputs and observe magnitudes
s = session()
print('Random search for minimum |leak|:')
best = (1e9, None, None)
hex_chars = '0123456789abcdef'
for trial in range(40):
    inp = ''.join(random.choice(hex_chars) for _ in range(16))
    r = evaluate(s, inp, n=4)
    if r is None:
        s.close(); s = session(); continue
    cls, mag, means = r
    if mag < best[0]:
        best = (mag, inp, cls)
    if trial % 10 == 0:
        print(f'  trial {trial:3d}: {inp} class={cls} |leak|={mag:.1f}')
s.close()
print(f'\nBest: {best[1]} class={best[2]} |leak|={best[0]:.1f}')

# Also test all-zeros baseline for comparison
s = session()
r0 = evaluate(s, '0'*16, n=8)
print(f'\nBaseline 0*16: class={r0[0]} |leak|={r0[1]:.1f}')
rf = evaluate(s, 'f'*16, n=8)
print(f'Baseline f*16: class={rf[0]} |leak|={rf[1]:.1f}')
s.close()
