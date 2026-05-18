"""
TJCTF 2026 — forensics/obscure-crusher-1
chall.bin masquerades as a Mac OS X icon (icns) and even advertises an
LZMA-compressed payload via the markers "lzma" and "KLZMA_DATA:". Both
are decoys: the payload is just XOR'd against a 16-byte repeating key
built from the visible "metadata" strings.

Key construction:  "icns" + \x01 + "ttf" + \x02 + "xy" + "lzma" + "K"
                    └──┬──┘       └─┬─┘       └┬┘   └──┬──┘    └┬┘
                       icns (magic) ttf (ext)  xy   lzma (algo)   first byte
                       + tag        + len      name + tag         of data marker

Three "keys": icns / ttf / lzma — matches the challenge description.
"""

data = open("chall.bin", "rb").read()
payload = data[data.find(b"KLZMA_DATA:") + len(b"KLZMA_DATA:"):].rstrip(b"\x00")

key = b"icns\x01ttf\x02xylzmaK"
flag = bytes(payload[i] ^ key[i % len(key)] for i in range(len(payload)))
print("Flag:", flag.decode())
