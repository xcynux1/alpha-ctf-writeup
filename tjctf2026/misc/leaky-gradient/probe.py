#!/usr/bin/env python3
"""Probe leaky-gradient ML service. Goals:
1. Determine if mask is deterministic per-input or random.
2. Determine model arch (look at how leak depends on input).
3. Find structure to invert.
"""
import socket, time, json

def query(s, hex_str):
    s.send(hex_str.encode() + b'\n')
    # read one line of JSON response
    s.settimeout(5)
    buf = b''
    try:
        while True:
            c = s.recv(8192)
            if not c: break
            buf += c
            if b'\n' in buf: break
    except: pass
    line = buf.split(b'\n')[0]
    try:
        return json.loads(line)
    except:
        return {'raw': buf.decode(errors='replace')}

def session():
    s = socket.create_connection(('tjc.tf', 31002), timeout=10)
    s.settimeout(3)
    # skip banner
    try:
        while True:
            c = s.recv(8192)
            if not c: break
    except: pass
    return s

# Test 1: same input twice — is mask deterministic?
s = session()
r1 = query(s, '0'*16)
r2 = query(s, '0'*16)
r3 = query(s, '0'*16)
s.close()
print('SAME-INPUT determinism:')
print('  r1:', r1)
print('  r2:', r2)
print('  r3:', r3)
mask1 = [i for i, v in enumerate(r1['leak']) if v is None]
mask2 = [i for i, v in enumerate(r2['leak']) if v is None]
print(f'  null indices r1 ({len(mask1)}):', mask1[:20])
print(f'  null indices r2 ({len(mask2)}):', mask2[:20])
print(f'  same mask?: {mask1 == mask2}')

# Test 2: how many positions are unmasked per query?
print(f'\n  Unmasked count r1: {64 - len(mask1)}')
print(f'  Unmasked count r2: {64 - len(mask2)}')

# Test 3: across-session — does mask depend on session or query?
s = session()
r4 = query(s, '0'*16)
s.close()
mask4 = [i for i, v in enumerate(r4['leak']) if v is None]
print(f'  null indices r4 ({len(mask4)}):', mask4[:20])
print(f'  same as r1? {mask1 == mask4}')
