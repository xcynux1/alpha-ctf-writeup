#!/usr/bin/env python3
"""XOR teaser 'IAMNOTTHEFLAG.NOTYET!' with audio-dictated key."""

teaser = "IAMNOTTHEFLAG.NOTYET!"
# User-transcribed audio chars (assuming "uppercase set" = 'S')
key = "=+.:)/9)r?>q4S%.`8$`\\"

print(f"Teaser ({len(teaser)} chars): {teaser}")
print(f"Audio  ({len(key)} chars): {key}")
print()
print(f"{'pos':>3} {'teaser':>6} {'key':>4} {'XOR':>5} {'ASCII':>5} {'chr':>3}")
result = []
for i, (t, k) in enumerate(zip(teaser, key)):
    xor_val = ord(t) ^ ord(k)
    ch = chr(xor_val) if 32 <= xor_val < 127 else '?'
    result.append(ch)
    print(f"{i:>3} {repr(t):>6} {repr(k):>4} {xor_val:>5} {xor_val:>5} {ch:>3}")

print()
print(f"FULL XOR RESULT: {''.join(result)}")

# Find first '}' — that closes the flag
joined = ''.join(result)
if '{' in joined and '}' in joined:
    start = joined.index('{')
    end = joined.index('}', start) + 1
    flag = joined[:end]
    print(f"\nFLAG (first {{...}} extracted): {flag}")
