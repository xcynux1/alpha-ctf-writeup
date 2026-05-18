#!/usr/bin/env python3
"""Aggressive search for anomalous responses:
- 1500 random inputs in one session
- Track: classes seen, |leak| distribution, any "lucky" minima
- Look for inputs giving uncommon class or near-zero leak
"""
import socket, json, random, math, statistics
from collections import Counter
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

random.seed(2026)
s = session()
classes = Counter()
mags = []
records = []  # (input, class, mag)

N = 1500
print(f'Running {N} queries...')
for i in range(N):
    inp = ''.join(random.choice('0123456789abcdef') for _ in range(16))
    r = query(s, inp)
    if r is None: break
    classes[r['class']] += 1
    vals = [v for v in r['leak'] if v is not None]
    mag = math.sqrt(sum(v*v for v in vals)) if vals else 0
    mags.append(mag)
    records.append((inp, r['class'], mag, r['leak']))
    if i % 300 == 0:
        print(f'  {i}: class={r["class"]} mag={mag:.1f}, classes={dict(classes)}')

s.close()

print(f'\nClass distribution: {dict(classes.most_common())}')
print(f'|leak| distribution: min={min(mags):.1f} max={max(mags):.1f} median={statistics.median(mags):.1f}')

# Bottom 10 inputs by |leak|
records.sort(key=lambda r: r[2])
print('\nTop 10 lowest |leak| inputs:')
for inp, cls, mag, _ in records[:10]:
    print(f'  {inp} class={cls} |leak|={mag:.1f}')

# Inputs giving rare classes
rare_threshold = N // (len(classes) * 4)
print(f'\nInputs giving rare classes (count<{rare_threshold}):')
for cls, count in classes.most_common():
    if count < rare_threshold:
        rare = [r for r in records if r[1] == cls][:5]
        print(f'  class {cls} (n={count}):')
        for inp, _, mag, _ in rare:
            print(f'    {inp} |leak|={mag:.1f}')
