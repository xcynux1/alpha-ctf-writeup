#!/usr/bin/env python3
"""Find max queries per session — robust banner drain."""
import socket, json, time

def session():
    s = socket.create_connection(('tjc.tf', 31002), timeout=10)
    # robust drain: wait for "exit" marker
    s.settimeout(5)
    banner = b''
    while b'Type quit to exit' not in banner:
        try:
            c = s.recv(8192)
        except socket.timeout:
            break
        if not c: break
        banner += c
    return s

def query(s, hex_str):
    s.send(hex_str.encode() + b'\n')
    s.settimeout(5)
    buf = b''
    while True:
        try: c = s.recv(8192)
        except socket.timeout: return None
        if not c: return None
        buf += c
        # JSON response is on its own line ending with newline
        if b'{' in buf and b'}\n' in buf:
            i = buf.index(b'{')
            j = buf.index(b'}\n', i) + 1
            try: return json.loads(buf[i:j])
            except: return None

s = session()
n = 0
for i in range(2000):
    try:
        r = query(s, '0'*16)
    except BrokenPipeError:
        print(f'  q{i}: BrokenPipe')
        break
    except Exception as e:
        print(f'  q{i}: {e}')
        break
    if r is None:
        print(f'  q{i}: no response')
        break
    n += 1
    if i in (0, 49, 99, 199, 499, 999, 1999) or i % 100 == 0:
        print(f'  q{i}: class={r["class"]}')
s.close()
print(f'\n=== Total successful queries: {n} ===')
