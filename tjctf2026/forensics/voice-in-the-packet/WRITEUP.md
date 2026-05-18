# TJCTF 2026 — forensics/voice-in-the-packet

**Category:** forensics
**Description:** "I intercepted a suspicious phone call over the network. something tells me there's more to this conversation than meets the ear..."
**File:** `call.pcap` (RAW IPv4 pcap, 216 kB, 1002 packets)
**Flag:** `tjctf{h3y_v0ip_s73g_is_4_7hing}`

## Recon — three flows, two decoys

```
$ tcpdump -nn -r call.pcap | awk '{print $3,$5}' | sort | uniq -c | sort -rn
1000 192.168.1.100.10000 192.168.1.200.20000:
   1 172.16.24.10.4242 172.16.24.11.9001:
   1 10.13.37.1.31337 10.13.37.2.31338:
```

The two singletons each carry an ASCII fake flag in cleartext:

```
$ tcpdump -nn -X -r call.pcap 'host 10.13.37.1' | sed -n '4,$p'
0x0010:  ...zizj./`.tjct
0x0020:  f{this_is_a_fake
0x0030:  _flag_keep_looki
0x0040:  ng}

$ tcpdump -nn -X -r call.pcap 'host 172.16.24.10' | sed -n '4,$p'
0x0020:  f{definitely_not
0x0030:  _the_real_flag}
```

`tjctf{this_is_a_fake_flag_keep_looking}` and
`tjctf{definitely_not_the_real_flag}` — the description literally says
*more than meets the ear*, so the answer is in the **third** flow, the
1000-packet voice stream.

## The voice flow

```
src=192.168.1.100:10000  dst=192.168.1.200:20000
1000 UDP packets, each 172 bytes payload
RTP v2, PT=0 (G.711 μ-law / PCMU)
SSRC=0x12345678, seq 1000..1999, timestamp delta 160 (uniform)
TTL=64, IP-ID=1, all packet headers identical
```

Strip IP + UDP + 12-byte RTP header → **160 000 bytes** of μ-law payload
= **20 seconds** @ 8 kHz, mono.

### Spectrogram is wrong — only 10 unique packets

Decoded μ-law looks like white noise across the spectrum and a
constant ~10 900 RMS — no speech, no silences, no DTMF gaps. But
hashing each 160-byte payload reveals only **10** unique patterns:

```python
unique = {}
for i, pkt in enumerate(packets):
    unique.setdefault(pkt, []).append(i)
# ID 0: count=1  (only at packet 0)
# ID 1: count=1  (only at packet 1)
# …
# ID 4: count=1  (only at packet 4)
# ID 5: count=199  ←──── packets 5,10,15,…  (carrier loop)
# ID 6: count=199  ←──── packets 6,11,16,…
# ID 7: count=199  ←──── packets 7,12,17,…
# ID 8: count=199  ←──── packets 8,13,18,…
# ID 9: count=199  ←──── packets 9,14,19,…
```

The stream is a **5-packet carrier** (`ID 5..9` ≈ 100 ms of a clean
400 Hz tone) looping 199 times, **plus one extra cycle** at the very
beginning where packets 0..4 are *almost-but-not-quite* the same as
5..9.

### The covert channel — even-byte LSBs

Diffing packet 0 vs packet 5 (its carrier twin) shows only 39
single-bit differences, all at *even* byte offsets and always in the
**least-significant bit**:

```
pos=2:  0x00 → 0x01     pos=4:  0x78 → 0x79
pos=6:  0x0c → 0x0d     pos=8:  0xb6 → 0xb7
pos=10: 0xec → 0xed     pos=20: 0x22 → 0x23     …
```

So the encoder reused the same 5-packet carrier 200 times and only
ever flipped bit 0 of even-indexed μ-law samples. To recover the
hidden bytes, walk **every even byte across the entire stream**, take
LSB, pack MSB-first into bytes:

```python
bits = [ulaw[j] & 1 for j in range(0, len(ulaw), 2)]
data = bits → bytes (MSB-first, 8 bits per byte)
```

The output begins with two NUL padding bytes, then a backtick (`` ` ``),
then a base64 string ending in `==`:

```
\x00\x00\x01`dGpjdGZ7aDN5X3YwaXBfczczZ19pc180XzdoaW5nfQ==
```

Base64-decoded → flag.

## Solver

[`solve.py`](solve.py):

```
$ python3 solve.py
base64: dGpjdGZ7aDN5X3YwaXBfczczZ19pc180XzdoaW5nfQ==
flag:   tjctf{h3y_v0ip_s73g_is_4_7hing}
```

## Flag

```
tjctf{h3y_v0ip_s73g_is_4_7hing}
```

(Read aloud: "hey, VoIP steg is a thing." Apt — RTP LSB steg only
flips bit 0 of audio samples, so the resulting tone sounds identical
to the unmodified carrier and only sample-level inspection reveals
the channel.)
