#!/usr/bin/env python3
"""Find max queries per session."""
import socket, json

s = socket.create_connection(('tjc.tf', 31002), timeout=10)
s.settimeout(3)
buf=b''
import time
time.sleep(0.5)
try:
    while True:
        c=s.recv(8192)
        if not c: break
        buf+=c
        if b'quit' in buf or b'exit' in buf: break
except: pass
print(f'BANNER: {buf!r}')

n_ok = 0
for i in range(2000):
    try:
        s.send(b'0'*16 + b'\n')
        s.settimeout(10)
        buf = b''
        while True:
            try: c = s.recv(8192)
            except: break
            if not c: break
            buf += c
            if b'\n' in buf: break
        if not buf:
            print(f'No response at query {i}')
            break
        line = buf.split(b'\n')[0]
        try:
            r = json.loads(line)
            n_ok += 1
            if i % 50 == 0: print(f'  query {i}: OK class={r["class"]}')
        except:
            print(f'  query {i}: parse fail: {line[:100]!r}')
            break
    except BrokenPipeError as e:
        print(f'  query {i}: BrokenPipe')
        break
    except Exception as e:
        print(f'  query {i}: {e}')
        break
s.close()
print(f'\nTotal OK queries in session: {n_ok}')
