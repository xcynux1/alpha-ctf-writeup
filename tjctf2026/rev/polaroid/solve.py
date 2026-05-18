#!/usr/bin/env python3
# TJCTF 2026 — rev/polaroid solver
# Password recovered from byte-by-byte cmp in _main: "exposeTheNegative" (17 chars)
# Decrypt loop: out[i] = data[0x720 + i] XOR password[i mod 17], for i in 0..0x18b4

import sys

BIN_PATH = "polaroid"
DATA_OFFSET = 0x720
DATA_LEN = 0x18b4
PASSWORD = b"exposeTheNegative"

with open(BIN_PATH, "rb") as f:
    blob = f.read()

cipher = blob[DATA_OFFSET:DATA_OFFSET + DATA_LEN]
plain = bytes(c ^ PASSWORD[i % len(PASSWORD)] for i, c in enumerate(cipher))

with open("flag.png", "wb") as f:
    f.write(plain)

print(f"wrote flag.png ({len(plain)} bytes), magic = {plain[:8].hex()}")
