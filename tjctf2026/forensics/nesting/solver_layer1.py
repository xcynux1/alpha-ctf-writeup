#!/usr/bin/env python3
"""
TJCTF 2026 - forensics/nesting - LAYER 1 solver (teaser only).
Decodes "I AM NOT THE FLAG. NOT YET!" via chapter timestamps anchoring ASS events.

LAYER 2 (actual flag) UNSOLVED — see PROGRESS.md.
"""
import subprocess, re

CHAPTER_TIMES = [0.624, 0.998, 1.203, 1.578, 1.982,
                 4.510, 6.966, 8.731, 8.979,
                 10.720, 16.497, 22.505]

def t_to_sec(t):
    h, m, s = t.split(':')
    return int(h)*3600 + int(m)*60 + float(s)

def main():
    # Extract subtitle if not already there
    try:
        subs = open('subs.ass').read()
    except FileNotFoundError:
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', 'nesting.mp4',
                        '-map', '0:s:0', '-c', 'copy', 'subs.ass'])
        subs = open('subs.ass').read()

    events = []
    for L in subs.splitlines():
        if not L.startswith('Dialogue:'):
            continue
        fields = L[len('Dialogue:'):].strip().split(',', 9)
        events.append((fields[1], fields[2], fields[9]))

    teaser = ''
    for ct in CHAPTER_TIMES:
        for s, e, text in events:
            if t_to_sec(s) <= ct < t_to_sec(e):
                teaser += text
                break
    print(f"Layer-1 message: {teaser!r}")
    print(f"= 'I AM NOT THE FLAG. NOT YET!'")
    print("\nLayer 2 (actual flag) still unsolved.")

if __name__ == '__main__':
    main()
