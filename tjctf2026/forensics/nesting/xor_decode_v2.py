#!/usr/bin/env python3
"""XOR with corrected key (uppercase F instead of S per Whisper)."""

teaser = "IAMNOTTHEFLAG.NOTYET!"
# Whisper transcribed: "...four uppercase f percent period back tick eight dollar back tick back slash"
key_v2 = "=+.:)/9)r?>q4F%.`8$`\\"

print(f"Teaser: {teaser}")
print(f"Key:    {key_v2}")
print()

result = []
for i, (t, k) in enumerate(zip(teaser, key_v2)):
    xor_val = ord(t) ^ ord(k)
    ch = chr(xor_val) if 32 <= xor_val < 127 else '?'
    result.append(ch)
    print(f"  {i:>2}: '{t}'^'{k}' = {xor_val} = '{ch}'")

print(f"\nFULL: {''.join(result)}")
