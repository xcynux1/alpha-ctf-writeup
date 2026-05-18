#!/usr/bin/env python3
"""Verify online-learning hypothesis.

If server trains per query, then:
- 10 queries of X, then 10 of Y, then back to X: leak(X) should differ from initial.
"""
import socket, json
from collections import defaultdict
import statistics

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

s = session()

def avg_class(hex_str, n=10):
    classes = []
    leaks = defaultdict(list)
    for _ in range(n):
        r = query(s, hex_str)
        if r is None: continue
        classes.append(r['class'])
        for i, v in enumerate(r['leak']):
            if v is not None:
                leaks[i].append(v)
    mean_leak = [statistics.mean(leaks[i]) if leaks[i] else None for i in range(64)]
    return classes, mean_leak

# Pattern A: A B A
X = '0'*16
Y = 'f'*16

print('=== Sequence test: X, Y, X (each 10 queries) ===')
cX1, lX1 = avg_class(X, 10)
print(f'X first 10: classes={cX1}, leak[0:4]={[round(v,1) if v else None for v in lX1[:4]]}')
cY, lY = avg_class(Y, 10)
print(f'Y 10:       classes={cY}, leak[0:4]={[round(v,1) if v else None for v in lY[:4]]}')
cX2, lX2 = avg_class(X, 10)
print(f'X next 10:  classes={cX2}, leak[0:4]={[round(v,1) if v else None for v in lX2[:4]]}')

# Compare X first vs X after Y
if all(lX1[i] is not None and lX2[i] is not None for i in range(4)):
    diffs = [abs(lX1[i] - lX2[i]) for i in range(64) if lX1[i] is not None and lX2[i] is not None]
    print(f'\nX leak shift mean |Δ|: {statistics.mean(diffs):.2f}, max: {max(diffs):.2f}')
    if statistics.mean(diffs) > 5:
        print('=> ONLINE LEARNING confirmed (model state changes between queries)')
    else:
        print('=> Model state STABLE (no online training)')

s.close()
