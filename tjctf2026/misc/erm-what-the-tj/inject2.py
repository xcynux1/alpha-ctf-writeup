#!/usr/bin/env python3
"""Test various edge-case payloads against Q1 only (cheap probe)."""
import socket, time, sys

def trial(payload):
    s = socket.create_connection(('tjc.tf', 31003), timeout=15)
    s.settimeout(2)
    def drain(t=2):
        s.settimeout(t); buf=b''
        try:
            while True:
                c=s.recv(8192)
                if not c: break
                buf+=c
        except socket.timeout:
            pass
        return buf
    initial = drain(3).decode(errors='replace')
    try:
        s.send(payload)
        time.sleep(3)
        out = drain(8).decode(errors='replace')
    except Exception as e:
        out = f'<send-err {e}>'
    try:
        s.close()
    except: pass
    return f'INIT: {initial!r}\nOUT: {out!r}'

# experiment: send raw bytes to see if there's an injection
cases = [
    b'\n',                       # empty
    b'1964\n1964\n',             # double answer
    b'1964' + b'\x00' + b'\n',   # null byte
    b'1964' + b' ' * 5000 + b'\n',  # padding
    b'1964\r\n',                # CRLF
    b'A' * 10000 + b'\n',       # overflow
]
for c in cases:
    try:
        out = trial(c)
    except Exception as e:
        out = f'ERR: {e}'
    print(f'--- {c[:60]!r}...({len(c)} bytes) ---')
    print(out[:600])
    print()
    time.sleep(1)
