#!/usr/bin/env python3
"""Interactive probe of tjc.tf:31003 — read prompt, allow manual answer per turn."""
import socket, sys, select

s = socket.create_connection(('tjc.tf', 31003), timeout=8)
s.settimeout(2)

def drain():
    buf = b''
    try:
        while True:
            chunk = s.recv(8192)
            if not chunk: break
            buf += chunk
    except socket.timeout:
        pass
    return buf

while True:
    data = drain()
    if not data:
        print('--- no more data ---')
        break
    sys.stdout.write(data.decode(errors='replace'))
    sys.stdout.flush()
    if data.rstrip().endswith(b':') or b'answer' in data.lower():
        ans = sys.stdin.readline()
        s.send(ans.encode())
    else:
        break
