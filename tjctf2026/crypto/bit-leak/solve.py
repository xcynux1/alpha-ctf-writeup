"""
TJCTF 2026 — crypto/bit-leak
RSA LSB Parity Oracle attack.

Standard textbook attack:
  Given c = m^e mod n, query oracle on c·2^e mod n.
  This decrypts to 2m mod n.  Since n is odd,
    2m < n  ⇒  2m mod n = 2m       (even, LSB=0) ⇒ m < n/2
    2m ≥ n  ⇒  2m mod n = 2m - n   (odd,  LSB=1) ⇒ m ≥ n/2
  Repeat with c·4^e, c·8^e, … halving the range each query.
  After ~log2(n) ≈ 512 queries m is pinned down exactly.

  Use fractions.Fraction to avoid rounding error in the binary search.
"""
import re, socket
from fractions import Fraction

HOST, PORT = 'tjc.tf', 31001
s = socket.create_connection((HOST, PORT), timeout=120)
f = s.makefile('rwb', buffering=0)

def read_until(marker):
    buf = b''
    while marker not in buf:
        chunk = f.read(1)
        if not chunk: raise EOFError
        buf += chunk
    return buf

banner = read_until(b'you may ask for up to')
text = banner.decode()
n = int(re.search(r'n = (\d+)', text).group(1))
e = int(re.search(r'e = (\d+)', text).group(1))
c = int(re.search(r'ciphertext = (\d+)', text).group(1))
print(f'n bits: {n.bit_length()}, e={e}')

def oracle(ct):
    read_until(b'> ')
    f.write(b'1\n')
    read_until(b'ciphertext = ')
    f.write(f'{ct}\n'.encode())
    line = read_until(b'lsb = ')
    bit_bytes = b''
    while True:
        c2 = f.read(1)
        if c2 in (b'\n', b''): break
        bit_bytes += c2
    return int(bit_bytes.strip())

lo, hi = Fraction(0), Fraction(n)
bits = n.bit_length()
for i in range(bits):
    mult = pow(2, e * (i + 1), n)
    c_new = (c * mult) % n
    parity = oracle(c_new)
    mid = (lo + hi) / 2
    if parity == 0:
        hi = mid
    else:
        lo = mid
    if i % 32 == 31:
        approx = int(hi)
        try:
            preview = approx.to_bytes((approx.bit_length()+7)//8, 'big')[-20:]
        except:
            preview = b''
        print(f'  [{i+1:3d}] range size ≈ {(hi-lo)} preview={preview}')

s.close()

# Take the upper bound, slightly adjust if needed
for m_try in (int(hi), int(hi) - 1, int(lo), int(lo) + 1):
    try:
        b = m_try.to_bytes((m_try.bit_length() + 7) // 8, 'big')
        if b'tjctf' in b:
            print(f'\nFlag: {b}')
            break
    except Exception:
        pass
else:
    m = int(hi)
    print(f'\nm = {m}')
    print(f'bytes = {m.to_bytes((m.bit_length()+7)//8, "big")}')
