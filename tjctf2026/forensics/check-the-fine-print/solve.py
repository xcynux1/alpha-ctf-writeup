"""
TJCTF 2026 — forensics/check-the-fine-print
The challenge logo PNG has a ZIP appended after IEND, containing
248 tiny 19x9 PNGs showing line numbers 1..248. The visible content
is decoy.

The real signal lives in each PNG's IHDR `compression method` byte
(file offset 26). The PNG spec only allows value 0 (deflate); the
author abused it as a covert channel — value 0 or 1 → one bit per
file. 248 bits, MSB-first → 31 ASCII bytes = the flag.
"""

import io, struct, zipfile

raw = open("logo.png", "rb").read()
trailer = raw[raw.find(b"IEND") + 8:]
zf = zipfile.ZipFile(io.BytesIO(trailer))

bits = []
for name in sorted(zf.namelist()):
    body = zf.read(name)
    bits.append(body[26])          # IHDR.compression — abused

out = bytearray()
for i in range(0, len(bits), 8):
    b = 0
    for bit in bits[i:i + 8]:
        b = (b << 1) | bit
    out.append(b)

print("Flag:", out.decode())
