# TJCTF 2026 — forensics/nesting (IN PROGRESS — UNSOLVED)

**Category:** forensics
**Points:** 497
**Solves (at last check):** 7
**Author:** pinebery
**Description:** "Who doesn't like some forensics? Especially one about nests! :)"
**Files:** `nesting.mp4` (downloaded from https://nesting.tjc.tf/nesting.mp4) — 83,161,580 bytes

---

## File Structure (CONFIRMED)

File is **Matroska (MKV)** despite the `.mp4` extension. Validated with `file` and `mkvinfo`.

| Track | Type        | Codec              | Channels | Rate    | Duration  |
|-------|-------------|--------------------|----------|---------|-----------|
| 1     | Video       | H.264 (1280×720)   | —        | 25 fps  | 23.021 s  |
| 2     | Audio       | AAC                | 2        | 48 kHz  | 23.060 s  |
| 3–52  | Audio (×50) | PCM_FLOAT/IEEE LE  | 1        | 16 kHz  | 23.000 s  |
| 53    | Subtitle    | SubStationAlpha    | —        | —       | 23.000 s  |

- **Chapters:** 12 ChapterAtoms, point timestamps (start == end).
- **Tags:** only DURATION per track + ENCODER (Lavf60.16.100). Nothing hidden.
- **Cues:** 463 cue points (mostly regular 50 ms grid; 4 irregular ones mirror subtitle shifts).
- **No attachments.**
- **Video:** stock footage of a bird's nest with "PEAKVIDEO" watermark (decoy).
- **AAC:** ambient bird/outdoor audio (decoy).

---

## ✅ LAYER 1 — Teaser via chapter→subtitle lookup (SOLVED)

Each of the 12 chapter timestamps falls inside exactly one ASS subtitle event.
Concatenating those event texts yields a sentence:

```
ct=0.624  → 'IA'
ct=0.998  → 'MN'
ct=1.203  → 'O'
ct=1.578  → 'T'
ct=1.982  → 'TH'
ct=4.510  → 'EF'
ct=6.966  → 'L'
ct=8.731  → 'AG'
ct=8.979  → '.N'
ct=10.720 → 'OTY'
ct=16.497 → 'E'
ct=22.505 → 'T!'
```
Joined: `IAMNOTTHEFLAG.NOTYET!` = **"I AM NOT THE FLAG. NOT YET!"**

The teaser tells you it's not the flag — there is another nesting layer.

### Solver snippet
```python
events = [...]  # parse Dialogue lines from subs.ass
for ct in chapter_times:
    for s, e, text in events:
        if t_to_sec(s) <= ct < t_to_sec(e):
            flag += text; break
# → "IAMNOTTHEFLAG.NOTYET!"
```

---

## 🔴 LAYER 2 — Actual flag (NOT FOUND)

The teaser is confirmed but the actual flag is hidden somewhere deeper.
What follows is the full inventory of investigation, so a future session
can pick up without re-doing the work.

### Hypothesis space (kept alive)

- **H1:** Burst peak times are a secondary chapter set → look up subtitle events
- **H2:** Burst frequencies encode a base64-like string
- **H3:** PCM stream samples encode chars via value × scale
- **H4:** Spectrogram of one specific combination/stream contains drawn text
- **H5:** Audio bursts are spoken letters (✗ user confirmed: not speech)
- **H6:** Chapter UIDs encode the flag via some transformation
- **H7:** Stream raw bytes interpret as another file/text
- **H8:** Stride/skip pattern in subtitle text reveals "TJCTF" + flag chars

### What's been ruled out

| Hypothesis | Falsification result |
|---|---|
| H1 | Burst peak times → 23-event join `"EDOYFKQACQYTEEJLRVULXM?BPCZCTKPCRXNJEMESE.FTVRJA"` — not a sentence, candidate `tjctf{BPCZCTKPCRXNJEMESE}` (content between `?` and `.`) **failed** when user submitted |
| H2 | Burst freqs have clean 1/64 Hz fractional → val_64 base64 = `"ZGnynwMOlMYnxa5tT5wJR8g"` → bytes `b"di\xf2\x9f..."` — `tjctf{ZGnynwMOlMYnxa5tT5wJR8g}` and case variants **failed** |
| H3 | Sample × 1000/200/256 at chapter/burst times → mostly DC noise; only stream 33 at sec 22.505 gives `'\|'` (124) |
| H4 | Spectrogram subtraction (24h@CTF Cassette technique), per-stream, per-pair, sum, mean, std, min, max — no readable text in any view |
| H5 | User listened to `clean_bursts_*x.wav` — no spoken words |
| H6 | Chapter UID byte extraction, mod 23060, /10^18, /1e9, low 16/24 bits — only `getattr(uid)` style noise outputs |
| H7 | `strings`, `grep` for `tjctf`/`flag`/MKV magic in PCM bytes — none |
| H8 | Stride×offset search for `TJCTF` substring in subtitle first-chars / last-chars / mid-chars — closest match `TJC` patterns at strides 29/47, no full `TJCTF` |

### What the file uniquely contains

- **22 "loud" PCM bursts** at sec 0–21 (one per second), plus 2 bursts at sec 22 (streams 33 & 18).
- Bursts spell the alphabet sequence `AABCDEFGHIJLMNOPQRSTUVWX` (24 letters, **skips K**, doubles A, missing Y/Z). Each letter maps to a unique start-frequency in PCM streams.
- 26 unique start-frequencies map cleanly to A–Z (so each stream "carries" a letter, with K/Y/Z having quiet streams that never burst).
- **Streams come in pairs:** each letter has 2 streams sharing the same start-frequency. One member usually bursts, the other is quiet (carrier vs payload?).
- Stream 33 at sec 22 is unique: mean DC ≈ 0.247 (vs 0.594 typical), envelope-shaped, NOT a tone burst.
- Subtitle has 4 timing-irregular events (idx 8 'YZE' 40ms; idx 11 'S' 60ms; idx 45 'S' 40ms; idx 189 'LEF' 60ms). The shifts are balanced — they exist to align the chapter times to the right subtitle events.

### Candidates submitted and rejected by user

```
tjctf{i_am_not_the_flag_not_yet}
tjctf{iamnottheflag.notyet!}
tjctf{IAMNOTTHEFLAG.NOTYET!}
tjctf{i_am_not_the_flag.not_yet!}
tjctf{matryoshka}, tjctf{matroska}, tjctf{nested_dolls}
tjctf{ZGnynwMOlMYnxa5tT5wJR8g}
tjctf{BPCZCTKPCRXNJEMESE}, tjctf{bpczctkpcrxnjemese}
tjctf{NBAOYSXRUICO} (last 9 subtitle events after teaser)
tjctf{anxious_...}, tjctf{noxious_...}
~30 leet variations on "nesting", "another_flag", "not_yet", "pinebery"
```
All **failed**. User explicitly forbade further guessing — solver wants a deterministic decode, not brainstorm.

### What I haven't been able to do

- **Listen to audio in real time** — I rely on the user to play `.wav` files.
- **Access TJCTF Discord/forum** — no public writeup found via web search.
- **Run an interactive spectrogram viewer** (Audacity, Sonic Visualiser) — only static PNGs.

### Things worth trying next session

1. **Other CTF spectrogram tools** — `pixelsort`, `sstv` decoders, `qsstv`, `multimon-ng` for digital modes.
2. **Frame-by-frame video inspection** — all 576 frames extracted to `frames/`, but only a few sampled. A specific frame may contain overlaid text only visible at exact playback time.
3. **Subtitle override codes** — recheck for `{\an…}`, `\fad`, `\1c&H…&` style hidden ASS commands (current parse shows none, but worth re-confirming with proper ASS parser).
4. **PCM track ORDER as a permutation** — maybe the track-UID ordering relative to the start-freq letter ordering encodes a permutation cipher key.
5. **Run the file through `binwalk`, `foremost`, `exiftool`** — install missing tools first.
6. **Try the file as an actual playable video in a player** — overlay text may be drawn at runtime via ASS that isn't visible in raw text.
7. **Council round** (`bin/council nesting`) — multi-model second opinion as per CLAUDE.md §17.

### File inventory in this folder

- `nesting.mp4` — original challenge file
- `subs.ass` — extracted ASS subtitle
- `chapters.txt`, `chapters.xml` — extracted chapters
- `tags.xml` — extracted tags
- `main_audio.wav` — decoded AAC
- `pcm/pcm_2.bin` … `pcm/pcm_51.bin` — raw f32le PCM data per stream
- `pcm_wav/` — same as wav files (16 kHz mono)
- `spec/`, `burst_specs/`, `burst_tight/`, `ultra_spec/`, `sox_per_stream/`, `pair_diffs/`, `per_sec/`, `blocks/` — spectrogram images (many hundreds)
- `clean_bursts_*x.wav` — concatenated bursts at 1×/4×/8×/16×/32× speed (user listened, no speech)
- `all_pcm_*.wav`, `quiet_only_sum.wav`, etc. — various combined audio
- `frames/`, `all_frames/` — extracted video frames
- (this file) `PROGRESS.md`

---

## Quick-start for next session

```bash
cd /Users/kayz/ai/dns-recon/ctf/tjctf2026/forensics/nesting/
# Re-derive teaser to confirm tooling works
python3 -c "
import re
events = []
for L in open('subs.ass'):
    if L.startswith('Dialogue:'):
        fields = L[len('Dialogue:'):].strip().split(',', 9)
        events.append((fields[1], fields[2], fields[9]))
def t(x):
    h,m,s = x.split(':'); return int(h)*3600+int(m)*60+float(s)
ct=[0.624,0.998,1.203,1.578,1.982,4.510,6.966,8.731,8.979,10.720,16.497,22.505]
print(''.join([next(text for s,e,text in events if t(s)<=c<t(e)) for c in ct]))
"
# → IAMNOTTHEFLAG.NOTYET!
```

Open questions to resolve:

1. What's the **second decoding mechanism** the author intended?
2. Are the 50 PCM streams a steganographic *channel* (each carrying one bit/char) or a *decoy*?
3. Is there a specific tool (Aegisub, MKVToolNix GUI, etc.) that reveals the flag visually?

---

*Last updated: 2026-05-16 — session paused waiting for hint / writeup access.*
