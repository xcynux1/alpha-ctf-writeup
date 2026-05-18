# TJCTF 2026 — rev/polaroid

**Category:** rev
**Description:** "this old polaroid won't develop. it needs a password, and the password is somewhere on the film."
**File:** `polaroid` (Mach-O 64-bit arm64 executable)
**Flag:** `tjctf{develop_the_picture}`

## Recon

```
$ file polaroid
polaroid: Mach-O 64-bit executable arm64

$ strings polaroid | grep -E "usage|flag|nope|developed"
usage: %s <password>
nope
flag.png
developed flag.png
```

Binary takes a password, writes `flag.png` on success, prints `nope` otherwise.

## Reversing `_main`

Disassembled via `otool -tv polaroid`. Two interesting parts:

### 1. Password length + byte-by-byte comparison

```asm
bl   _strlen
cmp  x0, #0x11             ; len must be 0x11 = 17
b.ne nope

ldrb w8, [x19, #0x0]
cmp  w8, #0x65             ; 'e'
ldrb w8, [x19, #0x1]
cmp  w8, #0x78             ; 'x'
...                        ; 17 sequential cmp instructions
```

Extracting the immediate from each `cmp`:

| idx | byte | char |
|-----|------|------|
| 0   | 0x65 | e |
| 1   | 0x78 | x |
| 2   | 0x70 | p |
| 3   | 0x6f | o |
| 4   | 0x73 | s |
| 5   | 0x65 | e |
| 6   | 0x54 | T |
| 7   | 0x68 | h |
| 8   | 0x65 | e |
| 9   | 0x4e | N |
| 10  | 0x65 | e |
| 11  | 0x67 | g |
| 12  | 0x61 | a |
| 13  | 0x74 | t |
| 14  | 0x69 | i |
| 15  | 0x76 | v |
| 16  | 0x65 | e |

Password = **`exposeTheNegative`** (a hint to the polaroid theme).

### 2. Decrypt loop

```asm
mov  w22, #0xf0f1
mov  w23, #0x18b4          ; output length
adrp x24, ...
add  x24, x24, #0x720      ; ciphertext base in __TEXT

loop:
ldrb w8, [x24, x21]        ; cipher byte
mul  w9, w21, w22          ; i * 0xf0f1
lsr  w9, w9, #20           ; >> 20
add  w9, w9, w9, lsl #4    ; q*17
sub  w9, w21, w9           ; i - q*17  ==  i % 17
ldrsb w9, [x19, x9]        ; password[i % 17]
eor  w0, w9, w8            ; XOR
bl   _fputc
add  x21, #1
cmp  x21, x23
b.ne loop
```

The `0xf0f1 / >>20 / *17 / sub` block is compiler-optimized modulo: `2^20 / 17 ≈ 0xf0f1`, so `(i * 0xf0f1) >> 20 == i / 17`, hence the whole block computes `i % 17`.

**Algorithm:** `flag.png[i] = TEXT[0x720 + i] XOR password[i % 17]` for `i in 0..0x18b4`.

## Solver

```python
BIN_PATH = "polaroid"
DATA_OFFSET = 0x720
DATA_LEN = 0x18b4
PASSWORD = b"exposeTheNegative"

blob = open(BIN_PATH, "rb").read()
cipher = blob[DATA_OFFSET:DATA_OFFSET + DATA_LEN]
plain = bytes(c ^ PASSWORD[i % 17] for i, c in enumerate(cipher))
open("flag.png", "wb").write(plain)
```

Why solve in Python instead of `./polaroid exposeTheNegative`: the unsigned arm64 Mach-O is killed by macOS Gatekeeper (exit 137 / SIGKILL). XOR loop is trivial to replicate.

## Flag

Output `flag.png` is a 700×140 PNG. The text is rendered **horizontally flipped** (negative of a polaroid — matches the password and challenge name). Read mirrored:

```
tjctf{develop_the_picture}
```
