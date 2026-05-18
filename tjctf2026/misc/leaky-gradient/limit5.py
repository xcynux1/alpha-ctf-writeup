#!/usr/bin/env python3
"""Use exact probe2 functions to test limit."""
import socket, json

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
    except:
        # Maybe banner+response together — find JSON in buf
        if b'{' in buf and b'}' in buf:
            i = buf.index(b'{')
            j = buf.rindex(b'}') + 1
            try: return json.loads(buf[i:j])
            except: pass
        return None

s = session()
n = 0
for i in range(2000):
    try:
        r = query(s, '0'*16)
    except BrokenPipeError:
        print(f'  q{i}: BrokenPipe')
        break
    if r is None:
        print(f'  q{i}: parse fail')
        # try once more
        break
    n += 1
    if i in (0, 1, 10, 49, 50, 99, 100, 199, 200, 499, 500, 999, 1000):
        print(f'  q{i}: class={r["class"]}')
s.close()
print(f'\nTotal: {n}')
