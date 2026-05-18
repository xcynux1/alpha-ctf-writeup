#!/usr/bin/env python3
"""Sample many random inputs in one session. If one class is super-rare,
that's likely the flag class.

Also test: invert the model. We have W and b from extraction. For each class C,
predicted_class(x) = something. Find x* maximizing class C.
"""
import socket, json, random, statistics
from collections import defaultdict, Counter
import numpy as np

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
print('Sampling 300 random inputs to learn class distribution...')
random.seed(1)
class_counts = Counter()
samples = []  # (input_bits, class, leak)

for trial in range(300):
    inp = ''.join(random.choice('0123456789abcdef') for _ in range(16))
    r = query(s, inp)
    if r is None: continue
    class_counts[r['class']] += 1
    samples.append((inp, r['class'], r['leak']))
    if trial % 50 == 0:
        print(f'  trial {trial}: {inp} class={r["class"]}, classes so far: {dict(class_counts)}')

print(f'\nFinal class distribution: {dict(class_counts.most_common())}')
print(f'Total classes seen: {len(class_counts)}')
print(f'Rarest class: {class_counts.most_common()[-1] if class_counts else None}')

# Find inputs producing the rarest class
rare_cls = class_counts.most_common()[-1][0] if class_counts else None
rare_inputs = [s for s in samples if s[1] == rare_cls]
print(f'\nInputs producing class {rare_cls}: {len(rare_inputs)} samples')
for inp, cls, _ in rare_inputs[:5]:
    print(f'  {inp}')

s.close()
