#!/usr/bin/env python3
"""Measure timing of 'Validating answer' response per char-position guess.

Hypothesis: if validator times match expected[i] one-by-one with sleep per char,
the time-to-Verdict scales with matching prefix length.
"""
import socket, time, sys

def measure(answer):
    s = socket.create_connection(('tjc.tf', 31003), timeout=15)
    s.settimeout(2)
    # drain init
    try:
        while s.recv(8192): pass
    except: pass
    t0 = time.time()
    s.send((answer + '\n').encode())
    # read until "Correct!" or "denied"
    buf=b''
    s.settimeout(15)
    try:
        while True:
            c = s.recv(8192)
            if not c: break
            buf += c
            if b'Correct' in buf or b'denied' in buf:
                break
    except socket.timeout:
        pass
    elapsed = time.time() - t0
    s.close()
    dots = buf.count(b'.')
    verdict = 'CORRECT' if b'Correct' in buf else 'WRONG'
    return elapsed, dots, verdict

# Q1: correct = "1964"
# Test answers with varying prefix-match lengths to 1964
tests = ['1', '19', '196', '1964', '1965', '2964', '0000', '99999', 'abcd', '1964extra']
for t in tests:
    times = []
    dots_list = []
    for trial in range(3):
        try:
            e, d, v = measure(t)
            times.append(e); dots_list.append(d)
        except Exception as ex:
            print(f'  err: {ex}')
        time.sleep(2)
    avg_t = sum(times)/len(times) if times else 0
    print(f'{t!r:15} dots={dots_list} times={[f"{x:.2f}" for x in times]} avg={avg_t:.2f}')
