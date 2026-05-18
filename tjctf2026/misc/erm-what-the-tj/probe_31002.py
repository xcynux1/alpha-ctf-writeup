#!/usr/bin/env python3
"""Probe port 31002 — sister service. Test what input it expects."""
import socket, time

def probe(input_data, label):
    print(f'=== {label}: {input_data[:80]!r} ===')
    try:
        s = socket.create_connection(('tjc.tf', 31002), timeout=8)
        s.settimeout(3)
        # First, drain anything sent automatically
        initial = b''
        try:
            while True:
                c = s.recv(8192)
                if not c: break
                initial += c
        except socket.timeout:
            pass
        if initial:
            print(f'INITIAL: {initial[:300]!r}')
        if input_data:
            s.send(input_data)
            time.sleep(2)
            buf=b''
            s.settimeout(3)
            try:
                while True:
                    c=s.recv(8192)
                    if not c: break
                    buf+=c
            except socket.timeout:
                pass
            print(f'OUT: {buf[:500]!r}')
        s.close()
    except Exception as e:
        print(f'ERR: {e}')
    print()

probes = [
    (b'', 'empty'),
    (b'\n', 'newline'),
    (b'help\n', 'help'),
    (b'flag\n', 'flag'),
    (b'GET / HTTP/1.0\r\n\r\n', 'http'),
    (b'TJHSST Quiz\n', 'quiz-prefix'),
    (b'login\n', 'login'),
    (b'tjctf\n', 'tjctf'),
    (b'\x16\x03\x01\x00\x00', 'tls'),
]
for inp, lbl in probes:
    probe(inp, lbl)
    time.sleep(1)
