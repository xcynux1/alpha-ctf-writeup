#!/usr/bin/env python3
"""Toggle each input position to learn dependence structure.

Hypothesis: input is 64-bit (16 hex chars = 64 bits). Model linear:
    leak = W @ x + b
Then leak(all-zeros) = b, leak(single_bit_i_set) = W[:, i] + b.
"""
import socket, time, json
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

def gather(hex_str, n=60, per_sess=40):
    """Multi-session if needed (per-conn cap suspected ~50)."""
    pos_vals = defaultdict(list)
    classes = []
    remaining = n
    while remaining > 0:
        s = session()
        batch = min(per_sess, remaining)
        for _ in range(batch):
            try:
                r = query(s, hex_str)
            except BrokenPipeError:
                break
            if r is None:
                continue
            classes.append(r['class'])
            for i, v in enumerate(r['leak']):
                if v is not None:
                    pos_vals[i].append(v)
        try: s.close()
        except: pass
        remaining -= batch
    means = [statistics.mean(pos_vals[i]) if pos_vals[i] else None for i in range(64)]
    cls = statistics.mode(classes) if classes else None
    return cls, means

# Quick test: how does leak change when nibble changes?
print('Establishing baseline (all zeros, 60 queries)...')
c0, leak0 = gather('0'*16, n=60)
print(f'  class=0 for input "0000000000000000": {c0}')

# Test: first nibble = 8 vs 0
print('\nFirst nibble = 8, rest zero (60 queries)...')
c1, leak1 = gather('8' + '0'*15, n=60)
print(f'  class={c1}')

diff = [(i, (leak1[i] - leak0[i]) if (leak1[i] is not None and leak0[i] is not None) else None) for i in range(64)]
print(f'  diff (leak1 - leak0): {[d[1] for d in diff[:32]]}')
print(f'  diff (leak1 - leak0): {[d[1] for d in diff[32:]]}')

# Test: last nibble = 8 vs 0
print('\nLast nibble = 8 (60 queries)...')
c2, leak2 = gather('0'*15 + '8', n=60)
print(f'  class={c2}')
diff = [(i, (leak2[i] - leak0[i]) if (leak2[i] is not None and leak0[i] is not None) else None) for i in range(64)]
print(f'  diff[0:32]: {[d[1] for d in diff[:32]]}')
print(f'  diff[32:]: {[d[1] for d in diff[32:]]}')
