# TJCTF 2026 — forensics/skeleton

**Category:** forensics
**Description:** "I zipped up a picture of the flag, but I forgot the password. Luckily, I saved the zip2john hash. Can you recover the image?"
**File:** `hash.txt` (a single zip2john PKZIP hash)
**Flag:** `tjctf{1ts_4ll_ab0ut_th3_keys}`

## Anatomy of the hash

```
flag.zip/flag.png:$pkzip2$1*1*2*0*12c*120*c8a6617a*0*26*0*12c*c8a6*81bd*<300-byte-hex>*$/pkzip2$:flag.png:flag.zip::flag.zip
```

The `*`-separated fields:

| idx | value      | meaning                                            |
|-----|------------|----------------------------------------------------|
| 0   | `1`        | number of files                                    |
| 1   | `1`        | files-in-set / hash-type marker                    |
| 2   | `2`        | type-2 hash → **the full encrypted entry is embedded** |
| 3   | `0`        | compression method (**0 = STORED, no DEFLATE**)    |
| 4   | `0x12c`=300| compressed size                                    |
| 5   | `0x120`=288| uncompressed size                                  |
| 6   | `c8a6617a` | CRC-32 of the cleartext                            |
| 13  | 300-byte hex | **the encrypted bytes themselves**               |

Two huge wins jump out:

1. **STORED compression** — the 288 cleartext bytes are encrypted
   directly, no DEFLATE wrapper. So PNG magic bytes appear unmodified
   inside the ciphertext at offset 0.
2. **Encrypted bytes embedded** — `bkcrack` only needs the ciphertext
   blob, not a real `.zip`.

Title hint "skeleton" → ZIP **skeleton key** → Biham-Kocher
known-plaintext attack on ZipCrypto. Tool: `bkcrack`.

## Wordlist sanity check (fast fail)

```
$ john --format=PKZIP --wordlist=rockyou.txt hash.txt
… 8.5 Mp/s, DONE, 0 cracked
```

rockyou + Single rules + skeleton-themed dicts all dry. Password is
clearly not in any common list — confirms the intended path is the
plaintext attack.

## Known-plaintext attack

Every PNG starts with these 16 bytes (signature + length of IHDR +
"IHDR"):

```
89 50 4E 47 0D 0A 1A 0A 00 00 00 0D 49 48 44 52
```

```python
# pull encrypted bytes out of the hash
pk     = open('hash.txt').read().split('$pkzip2$')[1].split('$/pkzip2$')[0]
cipher = bytes.fromhex(max(pk.split('*'), key=len))            # 300 bytes
open('cipher.bin','wb').write(cipher)
open('plain.bin','wb').write(bytes.fromhex('89504E470D0A1A0A0000000D49484452'))
```

```
$ bkcrack -c cipher.bin -p plain.bin -o 0
bkcrack 1.8.1 - 2025-10-25
[00:59:38] Z reduction using 8 bytes of known plaintext
[00:59:38] Attack on 789686 Z values at index 7
…
Keys: c639d1ca b1fd3d6c 25bb9b08
Found a solution. Stopping.
[01:05:24] Keys
c639d1ca b1fd3d6c 25bb9b08
```

~6 minutes on an M-series Mac → the 96-bit internal ZipCrypto state.

## Decipher

```
$ bkcrack -k c639d1ca b1fd3d6c 25bb9b08 -c cipher.bin -d flag.png
Wrote deciphered data.
$ file flag.png
flag.png: PNG image data, 220 x 20, 1-bit grayscale, non-interlaced
```

`flag.png` is a 220 × 20 monochrome strip reading:

```
tjctf{1ts_4ll_ab0ut_th3_keys}
```

## Flag

```
tjctf{1ts_4ll_ab0ut_th3_keys}
```

The flag is self-aware: the ZipCrypto "skeleton key" *is* the three
32-bit internal keys (`X`, `Y`, `Z`), and you never needed the original
password at all. Owning the keys = owning every file in the archive.
