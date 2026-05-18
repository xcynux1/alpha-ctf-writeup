#!/usr/bin/env python3
"""Find max queries per session — robust to banner timing."""
import socket, json, time

s = socket.create_connection(('tjc.tf', 31002), timeout=10)
s.settimeout(5)

# Send first query first; banner will come bundled with response
def read_line():
    buf = b''
    while True:
        try: c = s.recv(8192)
        except socket.timeout: return None
        if not c: return None
        buf += c
        # find JSON line: starts with '{'
        if b'{' in buf and b'}\n' in buf:
            i = buf.index(b'{')
            j = buf.index(b'}\n', i) + 1
            return buf[i:j]
    return None

n = 0
for i in range(1500):
    try:
        s.send(b'0'*16 + b'\n')
    except BrokenPipeError:
        print(f'  query {i}: BrokenPipe (send)')
        break
    line = read_line()
    if line is None:
        print(f'  query {i}: no response')
        break
    try:
        r = json.loads(line)
        n += 1
        if i % 100 == 0: print(f'  query {i}: ok class={r["class"]}')
    except Exception as e:
        print(f'  query {i}: parse fail {line[:80]!r}')
        break
s.close()
print(f'Successful queries: {n}')
