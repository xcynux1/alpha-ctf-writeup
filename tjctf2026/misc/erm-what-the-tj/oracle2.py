#!/usr/bin/env python3
"""Refined timing oracle test — multiple trials per char, slow.

Tests hypothesis on Q1 (answer "1964") to learn the timing model before
attacking Q6.
"""
import socket, time, statistics

HOST, PORT = 'tjc.tf', 31003

def measure_once(prefix):
    s = socket.create_connection((HOST, PORT), timeout=20)
    s.settimeout(2)
    buf=b''
    try:
        while True:
            c=s.recv(8192)
            if not c: break
            buf+=c
    except: pass
    t0 = time.time()
    s.send((prefix+'\n').encode())
    s.settimeout(45)
    buf=b''
    try:
        while True:
            c=s.recv(8192)
            if not c: break
            buf+=c
            if b'Correct' in buf or b'denied' in buf:
                break
    except socket.timeout:
        pass
    elapsed = time.time() - t0
    correct = b'Correct' in buf
    s.close()
    return elapsed, correct

def measure(prefix, trials=3):
    ts = []
    for _ in range(trials):
        try:
            e, ok = measure_once(prefix)
            ts.append(e)
        except Exception as ex:
            print(f'  err: {ex}')
        time.sleep(4)   # cool-down between connections
    return ts

# Test 5 prefixes with 3 trials each: short wrong, full wrong, half-wrong, full correct
tests = ['', '0', '1', '1964', '1965', '1966', '1965', 'abcd', '199999']
for t in tests:
    ts = measure(t)
    if ts:
        print(f'{t!r:12} trials={[f"{x:.2f}" for x in ts]} median={statistics.median(ts):.2f}')
