#!/usr/bin/env python3
"""Gather repeated queries of same input to denoise leak vector and characterize the model."""
import socket, time, json, sys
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
        try:
            c = s.recv(8192)
        except: break
        if not c: break
        buf += c
        if b'\n' in buf: break
    line = buf.split(b'\n')[0]
    try:
        return json.loads(line)
    except:
        return None

def gather(hex_str, n=50):
    """Query same input n times, aggregate."""
    s = session()
    classes = []
    pos_vals = defaultdict(list)
    for _ in range(n):
        r = query(s, hex_str)
        if r is None: continue
        classes.append(r['class'])
        for i, v in enumerate(r['leak']):
            if v is not None:
                pos_vals[i].append(v)
    s.close()
    return classes, pos_vals

import statistics

INPUT = '0' * 16
print(f'Gathering 50 queries for input "{INPUT}"...')
classes, pos_vals = gather(INPUT, 50)
print(f'Classes seen: {set(classes)} (count={len(classes)})')
print(f'Positions covered: {len(pos_vals)}/64')
print()
print('Per-position stats (idx: mean ± std, n_samples):')
for i in range(64):
    vs = pos_vals.get(i, [])
    if vs:
        m = statistics.mean(vs)
        sd = statistics.stdev(vs) if len(vs) > 1 else 0
        print(f'  {i:2d}: {m:7.2f} ± {sd:5.2f} (n={len(vs):2d})  raw={vs[:5]}')
    else:
        print(f'  {i:2d}: <never revealed>')
