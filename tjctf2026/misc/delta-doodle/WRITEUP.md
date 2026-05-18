# TJCTF 2026 — misc/delta-doodle

**Category:** misc
**Description:** "i was calibrating the new AR airbrush for our maker faire booth by doodling the flag in midair. the headset, unfortunately, only logged the raw data. can you accumulate the motion trail and figure out what message we were trying to spray-paint?"
**File:** `trackpad_deltas.csv` (782 data rows)
**Flag:** `tjctf{sum_the_deltas}`

## Recon

CSV columns: `time_ms, dx, dy, pen_down`.

```
time_ms,dx,dy,pen_down
40,2.500,15.008,0       <- pen up: traveling to next stroke
56,0.000,-2.485,1       <- pen down: drawing
72,2.960,0.000,1
...
```

Each row is a delta in (x, y). `pen_down=0` means hand moved without drawing (between letters). Title is literal — challenge name is `delta-doodle` and the flag itself ends up being `sum_the_deltas`.

## Solver

```python
import csv
import matplotlib.pyplot as plt

x = y = 0.0
strokes, current = [], None

with open("trackpad_deltas.csv") as f:
    for row in csv.DictReader(f):
        x += float(row["dx"]); y += float(row["dy"])
        if int(row["pen_down"]):
            if current is None: current = []
            current.append((x, y))
        elif current:
            strokes.append(current); current = None
    if current: strokes.append(current)

fig, ax = plt.subplots(figsize=(20, 4))
for s in strokes:
    ax.plot([p[0] for p in s], [p[1] for p in s], "k-", linewidth=2)
ax.set_aspect("equal"); ax.axis("off")
plt.savefig("flag.png", dpi=150, bbox_inches="tight")
```

26 strokes total. No axis inversion needed — the data is already in screen-friendly orientation when plotted with matplotlib's default (y-up).

## Gotcha — Orientation

Tried 3 orientations before landing on the right one:

| Setting | Result |
|---|---|
| `invert_yaxis()` only | Upside-down (text flipped vertically) |
| `invert_xaxis()` only | Mirrored (text flipped horizontally) |
| **No inversion** | ✅ Correct |

Lesson: data was logged in a math-style coord system (y grows up), not screen-style (y grows down). Always render raw first before applying transforms.

## Flag

```
tjctf{sum_the_deltas}
```
