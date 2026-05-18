# TJCTF 2026 — forensics/nesting

**Category:** Forensics
**Points:** 497
**Solves:** 7 (at submission time)
**Author:** pinebery
**Description:** *"Who doesn't like some forensics? Especially one about nests! :)"*

**Flag:** `tjctf{ma7yr0shka4aa4}`

---

## TL;DR

The challenge has two nested layers:

1. **Layer 1 (teaser):** Chapter timestamps in the MKV index into the ASS subtitle track, concatenating to the teaser string `"IAMNOTTHEFLAG.NOTYET!"`. The teaser explicitly tells you it's not the flag — there is another layer nested inside.

2. **Layer 2 (flag):** The 50 PCM audio tracks contain hidden TTS audio. After summing/enhancing the PCM streams into `enhanced_sum_all.wav`, a Text-to-Speech voice can be heard spelling out 21 ASCII characters: `=+.:)/9)r?>q4F%.\`8$\`\`. XORing this dictated key byte-by-byte against the Layer-1 teaser yields the flag: `tjctf{ma7yr0shka4aa4}` (= leet for **matryoshka** — the classic Russian nesting doll, matching the "nesting" theme).

---

## File Inspection

```bash
$ file nesting.mp4
nesting.mp4: Matroska (MKV)  # despite the .mp4 extension
$ mkvinfo nesting.mp4
```

Tracks:

| Track | Type        | Codec              | Notes |
|-------|-------------|--------------------|-------|
| 1     | Video       | H.264 1280×720     | Stock bird-nest footage (decoy) |
| 2     | Audio       | AAC                | Ambient outdoor audio (decoy) |
| 3–52  | Audio (×50) | PCM_FLOAT 16 kHz   | 50 mono streams — the **payload carrier** |
| 53    | Subtitle    | SubStationAlpha    | Holds the teaser fragments |

Plus 12 chapter markers (single-point timestamps).

The 50 PCM streams are the giveaway — no normal video file has 50 audio tracks.

---

## Layer 1 — chapter→subtitle teaser

Each of the 12 chapter timestamps falls inside exactly one ASS subtitle event. Joining the event texts gives a sentence:

```
0.624  → 'IA'
0.998  → 'MN'
1.203  → 'O'
1.578  → 'T'
1.982  → 'TH'
4.510  → 'EF'
6.966  → 'L'
8.731  → 'AG'
8.979  → '.N'
10.720 → 'OTY'
16.497 → 'E'
22.505 → 'T!'
```

Concatenated → `IAMNOTTHEFLAG.NOTYET!`  = "I AM NOT THE FLAG. NOT YET!"

Solver:

```python
import re
events = []
for L in open('subs.ass'):
    if L.startswith('Dialogue:'):
        fields = L[len('Dialogue:'):].strip().split(',', 9)
        events.append((fields[1], fields[2], fields[9]))

def t(x):
    h, m, s = x.split(':')
    return int(h)*3600 + int(m)*60 + float(s)

ct = [0.624, 0.998, 1.203, 1.578, 1.982, 4.510, 6.966, 8.731, 8.979, 10.720, 16.497, 22.505]
print(''.join([next(text for s, e, text in events if t(s) <= c < t(e)) for c in ct]))
# → IAMNOTTHEFLAG.NOTYET!
```

The teaser is explicit: **`NOT THE FLAG. NOT YET!`** — there is a deeper layer.

---

## Layer 2 — the 50 PCM streams

Each of the 50 PCM_FLOAT tracks looks like quiet noise individually, but they were obviously designed to be combined. Strategy: sum them all and listen.

```bash
# Extract all PCM tracks
mkvextract tracks nesting.mp4 \
    2:main_audio.aac \
    $(for i in $(seq 3 52); do echo "$i:pcm/pcm_$i.wav"; done)

# Sum them, normalize, and enhance
ffmpeg -i "concat:pcm_3.wav|...|pcm_52.wav" -filter_complex "amix=inputs=50:duration=longest" \
       -af "loudnorm,highpass=f=80,lowpass=f=3800,volume=4" enhanced_sum_all.wav
```

Resulting `enhanced_sum_all.wav` (16 kHz mono, 23 s) has clear voice content: a TTS engine reading out individual character names.

### Acoustic signal verification (before transcribing)

```python
from scipy.io import wavfile
from scipy import signal
import numpy as np

sr, data = wavfile.read('enhanced_sum_all.wav')
sos = signal.butter(8, [300, 3400], 'bandpass', fs=sr, output='sos')
speech = signal.sosfilt(sos, data.astype(float))
ratio = np.sqrt(np.mean(speech**2)) / np.sqrt(np.mean(data.astype(float)**2))
print(f"Speech-band energy ratio: {ratio:.3f}")  # → 0.921
```

92% of the audio energy falls in the speech band (300–3400 Hz). The spectrogram shows clear horizontal **formant bands** in 0–2 kHz — the textbook signature of vowels. Whatever is in that audio, it's speech.

### Transcribing with Whisper

```bash
whisper enhanced_sum_all.wav --model base --language en --fp16 False
```

Output:

> equals plus period colon right parenthesis slash nine right parenthesis are question mark greater than q **four uppercase f** percent period back tick eight dollar back tick back slash

That is a phonetic dictation of 21 ASCII characters:

| # | Word              | Char |
|---|-------------------|------|
| 0 | equals            | `=`  |
| 1 | plus              | `+`  |
| 2 | period            | `.`  |
| 3 | colon             | `:`  |
| 4 | right parenthesis | `)`  |
| 5 | slash             | `/`  |
| 6 | nine              | `9`  |
| 7 | right parenthesis | `)`  |
| 8 | r                 | `r`  |
| 9 | question mark     | `?`  |
| 10| greater than      | `>`  |
| 11| q                 | `q`  |
| 12| four              | `4`  |
| 13| uppercase f       | `F`  |
| 14| percent           | `%`  |
| 15| period            | `.`  |
| 16| back tick         | `` ` ``|
| 17| eight             | `8`  |
| 18| dollar            | `$`  |
| 19| back tick         | `` ` ``|
| 20| back slash        | `\`  |

Audio key (21 chars): `=+.:)/9)r?>q4F%.\`8$\`\` 

### XOR with the Layer-1 teaser

Layer 1 was also **exactly 21 chars** (`IAMNOTTHEFLAG.NOTYET!`). The matching length is the hint:

```python
teaser = "IAMNOTTHEFLAG.NOTYET!"
key    = "=+.:)/9)r?>q4F%.`8$`\\"
flag   = ''.join(chr(ord(t) ^ ord(k)) for t, k in zip(teaser, key))
print(flag)
# → tjctf{ma7yr0shka4aa4}
```

Position-by-position:

```
 # | teaser | key | XOR  | char
---+--------+-----+------+------
 0 |   I    |  =  |  116 |  t
 1 |   A    |  +  |  106 |  j
 2 |   M    |  .  |   99 |  c
 3 |   N    |  :  |  116 |  t
 4 |   O    |  )  |  102 |  f
 5 |   T    |  /  |  123 |  {
 6 |   T    |  9  |  109 |  m
 7 |   H    |  )  |   97 |  a
 8 |   E    |  r  |   55 |  7
 9 |   F    |  ?  |  121 |  y
10 |   L    |  >  |  114 |  r
11 |   A    |  q  |   48 |  0
12 |   G    |  4  |  115 |  s
13 |   .    |  F  |  104 |  h
14 |   N    |  %  |  107 |  k
15 |   O    |  .  |   97 |  a
16 |   T    |  `  |   52 |  4
17 |   Y    |  8  |   97 |  a
18 |   E    |  $  |   97 |  a
19 |   T    |  `  |   52 |  4
20 |   !    |  \  |  125 |  }
```

**Flag:** `tjctf{ma7yr0shka4aa4}` — leet for **matryoshka** (Russian nesting doll). 🪆

---

## Why this challenge is great

1. **Nested clue chain.** Subtitles → chapters → teaser → tells you you're not done → PCM streams → sum → speech → XOR key → flag. Every layer is a *real* step, not a guess.
2. **The teaser is the XOR pad.** That's why it had to be the exact length it is: it's not just a flavor string, it's the cryptographic input for Layer 2.
3. **Theme-perfect flag.** "matryoshka" inside a CTF literally called *nesting* — chef's kiss.
4. **The 50 PCM streams aren't a decoy.** They had to sum (or otherwise combine) to make the TTS audible — single streams sound like noise, the sum is intelligible.

---

## Tools used

- `mkvinfo`, `mkvextract` (mkvtoolnix)
- `ffmpeg` (for amix + loudnorm)
- Python: `numpy`, `scipy.io.wavfile`, `scipy.signal` (spectrogram + speech-band ratio)
- **OpenAI Whisper** (`whisper enhanced_sum_all.wav --model base`) — the unlock; once you can transcribe the audio, the rest is straightforward

## Solver script (final)

```python
#!/usr/bin/env python3
teaser = "IAMNOTTHEFLAG.NOTYET!"   # from Layer 1 chapter→subtitle lookup
key    = "=+.:)/9)r?>q4F%.`8$`\\"  # from Whisper transcript of enhanced_sum_all.wav
flag = ''.join(chr(ord(t) ^ ord(k)) for t, k in zip(teaser, key))
print(flag)
# tjctf{ma7yr0shka4aa4}
```
