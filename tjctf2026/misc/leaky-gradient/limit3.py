#!/usr/bin/env python3
"""Find max queries per session, using the proven probe2 query pattern."""
import socket, json, time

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
n = 0
for i in range(2000):
    try:
        r = query(s, '0'*16)
    except BrokenPipeError:
        print(f'  query {i}: BrokenPipe')
        break
    if r is None:
        print(f'  query {i}: no response')
        break
    n += 1
    if i % 100 == 0 or i == 50: print(f'  query {i}: ok class={r["class"]}')
s.close()
print(f'\nSuccessful queries: {n}')
