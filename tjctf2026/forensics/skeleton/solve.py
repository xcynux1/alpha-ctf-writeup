"""
TJCTF 2026 — forensics/skeleton
Given only the zip2john PKZIP hash (no zip, no password), recover the
PNG inside via Biham-Kocher's known-plaintext attack on ZipCrypto.

Why this works:
  * zip2john's `$pkzip2$…$/pkzip2$` blob contains the *full* encrypted
    file bytes (12-byte ZipCrypto header + 288 bytes payload).
  * Hash field 4 = '0' → compression method is STORED, so the encrypted
    bytes are the PNG *directly* (no DEFLATE in the way).
  * Every PNG begins with a known 16-byte prefix:
        89 50 4E 47 0D 0A 1A 0A  00 00 00 0D 49 48 44 52
    That's enough plaintext for bkcrack to recover the 96-bit internal
    state, which then deciphers the rest of the entry.
"""

import subprocess, sys

# 1. Pull encrypted bytes out of the zip2john hash
hash_line = open('hash.txt').read().strip()
pk = hash_line.split('$pkzip2$')[1].split('$/pkzip2$')[0]
enc_hex = max(pk.split('*'), key=len)
open('cipher.bin', 'wb').write(bytes.fromhex(enc_hex))

# 2. Write 16-byte PNG signature as known plaintext
open('plain.bin', 'wb').write(bytes.fromhex('89504E470D0A1A0A0000000D49484452'))

# 3. Run bkcrack — recovers 3x32-bit internal keys in ~5 min
print('[*] running bkcrack…')
r = subprocess.run(['bkcrack', '-c', 'cipher.bin', '-p', 'plain.bin', '-o', '0'],
                   capture_output=True, text=True)
print(r.stdout.splitlines()[-3:])

# 4. Parse keys, decipher PNG
keys = next(l for l in r.stdout.splitlines() if l.startswith('Keys:'))
x, y, z = keys.split()[1:]
subprocess.run(['bkcrack', '-k', x, y, z, '-c', 'cipher.bin', '-d', 'flag.png'],
               check=True)
print('[*] flag.png recovered →', open('flag.png','rb').read()[:8].hex())
