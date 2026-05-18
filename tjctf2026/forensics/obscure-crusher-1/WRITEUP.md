# TJCTF 2026 — forensics/obscure-crusher-1

**Category:** forensics
**Description:** "What if I make it so you need 3 keys to unlock the flag..."
**File:** `chall.bin` (169 bytes, claims to be a Mac OS X icon)
**Flag:** `tjctf{0bscur3_crush3r_1cns_ttf_lzm3}`

## Recon

```
$ file chall.bin
chall.bin: Mac OS X icon, 256 bytes, "icns" type
$ xxd chall.bin
00000000: 6963 6e73 0000 0100 6963 6e73 0100 0000  icns....icns....
00000010: 0000 0000 0000 0000 0000 0000 0000 0000  ................
00000020: 0000 0000 0000 0000 0000 0000 0000 0000  ................
00000030: 0000 0000 0000 0100 0000 0000 0000 0000  ................
00000040: 0000 0000 0000 0000 0000 0000 006e 616d  .............nam
00000050: 6500 0874 7466 0278 7900 0000 0000 0000  e..ttf.xy.......
00000060: 0000 0000 0000 0000 0000 0000 005d 0000  .............]..
00000070: 8000 6c7a 6d61 4b4c 5a4d 415f 4441 5441  ..lzmaKLZMA_DATA
00000080: 3a1d 090d 0767 0f44 0471 1b0c 1e49 3202  :....g.D.q...I2.
00000090: 391c 1006 4073 2b45 056c 0b26 180e 0b3e  9...@s+E.l.&...>
000000a0: 2713 0e5d 0e00 0000 00                   '..].....
```

The file *claims* to be a 256-byte ICNS but is only 169 bytes, and the
ICNS structure is bogus (sub-element size `0x01000000` etc). Three red
herrings stand out:

1. **`icns` magic** — file is not an icon.
2. **`5d 00 00 80 00`** at `0x6d` looks exactly like an LZMA "alone"
   props + dict-size header.
3. **`lzmaKLZMA_DATA:`** — a marker that almost begs `lzma.decompress`.

All three are decoys. Every LZMA / xz format attempt fails, and the
36-byte payload after `KLZMA_DATA:` is too high-entropy to compress
itself.

## The real channel: XOR with the metadata strings

```
$ python3 -c "
data = open('chall.bin','rb').read()
payload = data[data.find(b'KLZMA_DATA:')+11:].rstrip(b'\\x00')
print(bytes(payload[i] ^ b'icns'[i%4] for i in range(8)))"
b'tjct\\x0el*w'
```

XOR-ing the payload against the 4-byte string `icns` immediately
recovers `tjct…` — known-plaintext confirms the encoding scheme is XOR
and the key is sourced from the file's own strings.

The challenge says **three keys**. The file literally contains three
metadata strings before the payload:

| Field    | Bytes                | Role               |
|----------|----------------------|--------------------|
| magic    | `icns` + `\x01`      | container tag      |
| name     | `ttf` + `\x02` + `xy`| extension + name   |
| algo     | `lzma`               | "compression" name |

Concatenated in their file order — and adding the single byte `K` from
the data marker that follows — gives a **16-byte key**:

```
key = b"icns" + b"\x01" + b"ttf" + b"\x02" + b"xy" + b"lzma" + b"K"
    = b"icns\x01ttf\x02xylzmaK"
```

Length 16 was easy to triangulate: known-plaintext at `payload[0..14]`
fixes 15 key bytes; the final byte is determined by the constraint
`payload[35] ^ key[35 % 16] == '}'` ⇒ `key[3] == 's'`, which is already
consistent ⇒ try `len = 16` ⇒ first cycle wrap shifts in the `K` from
`KLZMA_DATA` and everything aligns.

## Solver

```python
data    = open("chall.bin","rb").read()
payload = data[data.find(b"KLZMA_DATA:") + 11:].rstrip(b"\x00")
key     = b"icns\x01ttf\x02xylzmaK"
print(bytes(payload[i] ^ key[i % 16] for i in range(len(payload))).decode())
```

```
$ python3 solve.py
Flag: tjctf{0bscur3_crush3r_1cns_ttf_lzm3}
```

## Flag

```
tjctf{0bscur3_crush3r_1cns_ttf_lzm3}
```

The flag itself spells it out: an *obscure crusher* whose **three
keys** are **`1cns`**, **`ttf`**, and **`lzm`** — the very strings
the file dangled in your face. LZMA decompression, ICNS parsing, and
TTF font dissection all dead-end. The puzzle is to notice the only
plaintext bytes in the file *are* the key.
