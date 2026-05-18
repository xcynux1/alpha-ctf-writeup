# TJCTF 2026 — rev/remoose

**Category:** rev
**Description:** "I changed just one little thing and my racing moose won't run anymore!"
**File:** `chall` (broken ELF, 16808 bytes)
**Flag:** `tjctf{5ma11_m00s3}`

## Recon

```
$ file chall
chall: data
```

Not detected as ELF — yet the magic is *almost* right:

```
$ xxd chall | head -2
00000000: 7f45 4c4b 0201 0120 2020 2020 2020 2020  .ELK...
00000010: 0320 3e20 0120 2020 6010 2020 2020 2020  . > .   `.
```

Two oddities:

1. **Magic byte 3** is `0x4B` ('K'), should be `0x46` ('F') — file calls itself **ELK** instead of **ELF**. The "moose" pun.
2. Every byte that *should* be `0x00` (header padding, alignment, string terminators) is `0x20` (space) instead.

```python
>>> data.count(b'\x00'), data.count(b'\x20')
(0, 14106)
```

The transformation is essentially `tr '\x00' ' '` applied to a normal ELF, plus the ELF→ELK rename. That's the "one little thing" the author flipped.

## Repair attempt (false start)

Blindly reversing `tr ' ' '\x00'` and fixing the magic byte:

```python
data = bytearray(open('chall','rb').read())
data[3] = 0x46
data = bytes(b if b != 0x20 else 0x00 for b in data)
```

That produces a valid-looking ELF, but the `.text` section gets corrupted because legitimate `0x20` bytes appear inside x86_64 instructions — most importantly inside the **call displacement** at `flag4 +0x1d`:

```
chall (correct):    e8 20 fe ff ff   →  call 0x1030  (putchar)
chall_blind_fixed:  e8 00 fe ff ff   →  call 0x1010  (mid-_init stub, crashes)
```

So a global substitution destroys real code. The right approach is to skip running the binary entirely — disassemble the **original** bytes directly with capstone; the `0x20` corruption only inflates the size of immediate / displacement values, but the *low byte* of every call target and every `mov edi, imm32` is intact:

```
mov edi, 0x20202074    ; really mov edi, 't'
call 0x20203179        ; really call 0x1179 (one of flag*)
```

Mask the high bits with `& 0xffff` (for jumps) or `& 0xff` (for putchar args) and the original program is recovered.

## Reversing the flag chain

```
$ nm chall_fixed | grep -E "flag|main"
0000000000001145 ? main
000000000000115a ? flag3
000000000000117f ? flag
00000000000011c9 ? flag1
00000000000011ee ? flag4
0000000000001229 ? flag2
```

Capstone disassembly of each (after masking the 0x2020… inflation):

```
main:    call flag

flag:    putchar 't')  putchar 'j')  putchar 'c')  putchar 't')
         printf("f{")
         call flag1

flag1:   putchar '5')  putchar 'm')
         call flag2

flag2:   putchar 'a')  putchar '1')  putchar '1')  putchar '_')
         call flag3

flag3:   putchar 'm')  putchar '0')
         call flag4

flag4:   putchar '0')  putchar 's')  putchar '3')
         printf("%c\r", '}')
```

The two format strings live in `.rodata` at `0x2004` (`"f{"`) and `0x2007` (`"%c\r"`).

Concatenating the output stream:

```
t j c t  f {  5 m  a 1 1 _  m 0  0 s 3  }
└── flag ──┘└flag1┘└──flag2──┘└flag3┘└flag4┘
```

→ **`tjctf{5ma11_m00s3}`** (leetspeak for "small moose").

## Solver

[`solve.py`](solve.py) — uses capstone on the raw, *unrepaired* `chall`:

```
$ python3 solve.py
Flag: tjctf{5ma11_m00s3}
```

## Flag

```
tjctf{5ma11_m00s3}
```
