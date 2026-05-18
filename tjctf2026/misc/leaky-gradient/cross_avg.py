#!/usr/bin/env python3
"""Cross-session averaging hypothesis.

If model has random init per session, but a FIXED bias/structure related to flag,
then averaging leak('0'*16) across many sessions should reveal the fixed part.

Strategy: 30 sessions × 20 queries per session on '0'*16. Average all leak values.
"""
import socket, json, statistics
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

INPUT = '0' * 16
N_SESSIONS = 30
N_PER_SESS = 20

all_vals = defaultdict(list)
all_classes = []
session_means = []  # per-session mean for variance check
for sess_i in range(N_SESSIONS):
    s = session()
    sess_vals = defaultdict(list)
    sess_classes = []
    for _ in range(N_PER_SESS):
        try: r = query(s, INPUT)
        except BrokenPipeError: break
        if r is None: continue
        sess_classes.append(r['class'])
        for i, v in enumerate(r['leak']):
            if v is not None:
                all_vals[i].append(v)
                sess_vals[i].append(v)
    s.close()
    if sess_classes: all_classes.extend(sess_classes)
    sm = [statistics.mean(sess_vals[i]) if sess_vals[i] else 0 for i in range(64)]
    session_means.append(sm)
    if sess_i % 5 == 0:
        print(f'  sess {sess_i}: class={statistics.mode(sess_classes) if sess_classes else "?"}, '
              f'sample leak[0:4]={[round(v,1) for v in sm[:4]]}')

print('\n=== Cross-session averaged leak for input "0*16" ===')
print('Pos: mean ± std (n_total)')
for i in range(64):
    vs = all_vals[i]
    if vs:
        m = statistics.mean(vs)
        sd = statistics.stdev(vs) if len(vs) > 1 else 0
        # Highlight values with low std (= consistent across sessions = potential flag signal)
        consistent = '*' if (sd < 30 and abs(m) > 5) else ' '
        print(f'  {i:2d}:{consistent} {m:7.2f} ± {sd:5.1f} (n={len(vs)})')

print(f'\nClass distribution: {dict([(c, all_classes.count(c)) for c in set(all_classes)])}')

# Try interpreting as bytes (signed → unsigned)
avg_per_pos = [round(statistics.mean(all_vals[i])) if all_vals[i] else 0 for i in range(64)]
print(f'\nAvg vector (rounded): {avg_per_pos}')
print(f'\nAs unsigned bytes (mod 256): {[v & 0xff for v in avg_per_pos]}')
# Try as ASCII (8-byte groups treated as one ASCII char)
print(f'\nGroups of 8 (positive→1, neg→0): ')
for g in range(8):
    bits = [1 if avg_per_pos[g*8+b] > 0 else 0 for b in range(8)]
    byte = sum(bits[i] * (1 << (7-i)) for i in range(8))
    print(f'  group {g}: bits={bits} byte=0x{byte:02x} ascii={chr(byte) if 32 <= byte < 127 else "?"}')
