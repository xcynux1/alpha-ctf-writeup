#!/usr/bin/env python3
"""Within-session stability + cross-session variability test.

Key Q: does same input give same leak values within a session vs across sessions?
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

INPUT = '0' * 16

# Three separate sessions, each with 40 queries on '0'*16
runs = []
for sess in range(3):
    s = session()
    pos_vals = defaultdict(list)
    classes = []
    for _ in range(40):
        try:
            r = query(s, INPUT)
        except BrokenPipeError:
            break
        if r is None: continue
        classes.append(r['class'])
        for i, v in enumerate(r['leak']):
            if v is not None:
                pos_vals[i].append(v)
    s.close()
    means = [statistics.mean(pos_vals[i]) if pos_vals[i] else None for i in range(64)]
    cls = statistics.mode(classes) if classes else None
    runs.append((cls, means))
    print(f'Session {sess+1}: class={cls}, leak[0:8] = {[round(v,1) if v else None for v in means[:8]]}')
    print(f'                                  leak[8:16] = {[round(v,1) if v else None for v in means[8:16]]}')

print('\nCross-session mean diff:')
for i in range(8):
    vals = [r[1][i] for r in runs if r[1][i] is not None]
    if len(vals) >= 2:
        print(f'  pos {i}: {[round(v,1) for v in vals]} → spread {max(vals)-min(vals):.1f}')
