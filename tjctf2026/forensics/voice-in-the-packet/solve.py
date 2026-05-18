"""
TJCTF 2026 — forensics/voice-in-the-packet
The capture has three UDP flows: two single-packet decoys that print
fake flags in cleartext, and a 1000-packet RTP G.711 μ-law stream.

The audio decodes to a clean 400 Hz tone (just a carrier). Comparing
packets reveals only 10 distinct payloads — packets 5..9 repeat
verbatim 199 times each, and packets 0..4 are one-off variants.

The covert channel: LSB of every *even-indexed* μ-law byte across the
whole stream. Pack those bits MSB-first → base64 → flag.
"""

import struct, base64, base64

raw = open("call.pcap", "rb").read()
i = 24                                # skip pcap global header
ulaw = bytearray()
while i + 16 <= len(raw):
    incl_len = struct.unpack("<I", raw[i+8:i+12])[0]
    pkt = raw[i+16:i+16+incl_len]
    i += 16 + incl_len
    ihl = (pkt[0] & 0xf) * 4
    if pkt[9] != 17:                  # only UDP
        continue
    src = ".".join(str(b) for b in pkt[12:16])
    if src != "192.168.1.100":        # only the RTP voice flow
        continue
    ulaw += pkt[ihl + 8 + 12:]        # strip IP+UDP+RTP headers

bits = [ulaw[j] & 1 for j in range(0, len(ulaw), 2)]   # even byte LSBs
out = bytearray()
for b0 in range(0, len(bits) - 7, 8):
    v = 0
    for k in range(8):
        v = (v << 1) | bits[b0 + k]
    out.append(v)

import re
m = re.search(rb"[A-Za-z0-9+/]+={0,2}", out)
b64 = m.group(0)
print("base64:", b64.decode())
print("flag:  ", base64.b64decode(b64).decode())
