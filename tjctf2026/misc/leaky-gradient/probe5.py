#!/usr/bin/env python3
"""Within one session: gather leak for baseline + N nibble-changes.

If we toggle ONLY the first hex char (input[0] = '0' vs '8'),
which leak positions change? Tells us about model structure.

KEY: must do this within ONE session (model differs cross-session).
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

def gather_within(s, hex_str, n=8):
    pos_vals = defaultdict(list)
    classes = []
    for _ in range(n):
        try: r = query(s, hex_str)
        except BrokenPipeError: return None, None
        if r is None: continue
        classes.append(r['class'])
        for i, v in enumerate(r['leak']):
            if v is not None:
                pos_vals[i].append(v)
    means = [statistics.mean(pos_vals[i]) if pos_vals[i] else None for i in range(64)]
    cls = statistics.mode(classes) if classes else None
    return cls, means

# Within one session, gather:
# baseline ('0'*16) and 16 variants (each with one hex char set to '8')
print('=== Single session: baseline + 16 nibble variants ===')
s = session()
N_PER = 5  # queries per input (small for quick run)
c0, leak0 = gather_within(s, '0'*16, N_PER)
print(f'baseline class={c0}, leak[0:8]={[round(v,1) if v else None for v in leak0[:8]]}')
print(f'                  leak[56:64]={[round(v,1) if v else None for v in leak0[56:]]}')

variant_diffs = {}
for pos in range(16):
    inp = '0' * pos + '8' + '0' * (15 - pos)
    cv, leakv = gather_within(s, inp, N_PER)
    if leakv is None:
        print(f'  pos {pos}: session died')
        break
    diff = [(leakv[i] - leak0[i]) if (leakv[i] is not None and leak0[i] is not None) else None for i in range(64)]
    variant_diffs[pos] = (cv, diff)

s.close()

print('\nDiff structure (nibble pos → which leak positions changed >5):')
for pos, (cv, diff) in variant_diffs.items():
    changed = [i for i, d in enumerate(diff) if d is not None and abs(d) > 5]
    print(f'  nibble {pos:2d}: class {cv}, |Δ|>5 at {len(changed)} positions: {changed[:20]}{"..." if len(changed)>20 else ""}')
