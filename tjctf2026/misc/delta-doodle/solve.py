#!/usr/bin/env python3
# TJCTF 2026 — misc/delta-doodle solver
# Accumulate (dx,dy) deltas; only draw segments when pen_down==1.

import csv
import matplotlib.pyplot as plt

x, y = 0.0, 0.0
strokes = []   # list of polylines
current = None

with open("trackpad_deltas.csv") as f:
    reader = csv.DictReader(f)
    for row in reader:
        dx = float(row["dx"])
        dy = float(row["dy"])
        pen = int(row["pen_down"])
        x += dx
        y += dy
        if pen:
            if current is None:
                current = [(x, y)]
            else:
                current.append((x, y))
        else:
            if current:
                strokes.append(current)
                current = None
    if current:
        strokes.append(current)

print(f"strokes: {len(strokes)}")

fig, ax = plt.subplots(figsize=(20, 4))
for s in strokes:
    xs = [p[0] for p in s]
    ys = [p[1] for p in s]
    ax.plot(xs, ys, "k-", linewidth=2)

# no inversion — render in data's natural coord system
ax.set_aspect("equal")
ax.axis("off")
plt.tight_layout()
plt.savefig("flag.png", dpi=150, bbox_inches="tight")
print("wrote flag.png")
