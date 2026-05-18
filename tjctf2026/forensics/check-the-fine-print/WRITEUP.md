# TJCTF 2026 — forensics/check-the-fine-print

**Category:** forensics
**Description:** "what? the details matter? but why can't i see them..."
**File:** `logo.png` (purple flag icon, 150x150)
**Flag:** `tjctf{wow_you_actually_read_it}`

## Recon

```
$ file logo.png
logo.png: PNG image data, 150 x 150, 8-bit/color RGBA, non-interlaced

$ exiftool logo.png | grep -i warning
Warning : [minor] Trailer data after PNG IEND chunk
```

Trailer after IEND — classic appended payload.

```python
data = open('logo.png','rb').read()
trailer = data[data.find(b'IEND') + 8:]
open('trailer.bin','wb').write(trailer)
```

```
$ file trailer.bin
trailer.bin: Zip archive data, at least v2.0 to extract, compression method=store
$ unzip -l trailer.bin | tail -3
      ...
      111  01-01-1980 00:00   248.png
---------                     -------
    25024                     248 files
```

248 PNGs named `001.png` … `248.png`.

## False trail — the rendered numbers

Every extracted PNG is **19 × 9 RGB**, only two colors (pure black + pure
white), and just renders its own filename as a line number:

```
=== 001.png ===
...................
...............#...      ← a tiny "1"
..............##...
...............#...
...............#...
...............#...
...............#...
..............###..
...................
```

Stitched vertically, the output is a 19 × 2232 image that reads `1, 2, 3,
… 248` top-to-bottom — no flag content. Pixel values, filter bytes,
zlib headers, ZIP timestamps, ZIP extras, CRCs, and filenames are all
uniform across the set. Dead end if you only look at what the file
*draws*.

## The fine print — invalid IHDR compression byte

Iterating each PNG's chunk structure:

```python
ihdrs = set()
for f in files:
    ihdrs.add(open(f,'rb').read()[16:29])      # IHDR body
# → 2 unique IHDR bodies
#   19x9 bd=8 color=2 compr=0 filter=0 interlace=0
#   19x9 bd=8 color=2 compr=1 filter=0 interlace=0
#                              ^^^^^^^
```

The **compression method** byte (IHDR offset +10 = file offset 26) is
either `0` (the only value the PNG spec allows — deflate) or `1`
(illegal, but most viewers don't check). One covert bit per file.
248 files × 1 bit ÷ 8 = **31 bytes** — exactly flag-length.

## Solver

```python
import io, zipfile

raw = open('logo.png','rb').read()
zf = zipfile.ZipFile(io.BytesIO(raw[raw.find(b'IEND')+8:]))

bits = [zf.read(n)[26] for n in sorted(zf.namelist())]
out  = bytearray()
for i in range(0, len(bits), 8):
    b = 0
    for bit in bits[i:i+8]:
        b = (b<<1) | bit
    out.append(b)
print(out.decode())
```

```
$ python3 solve.py
Flag: tjctf{wow_you_actually_read_it}
```

## Flag

```
tjctf{wow_you_actually_read_it}
```

The "fine print" was literally the *compression method* byte — a single
spec-disallowed value that no renderer surfaces and no eyeball ever
sees. The line numbers were misdirection: the details matter, but you
can't see them, because they're encoded in a struct field below the
pixel data.
