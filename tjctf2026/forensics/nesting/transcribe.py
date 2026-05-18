#!/usr/bin/env python3
"""Interactive segment-by-segment audio transcription helper."""

import os
import subprocess
import sys

SEGMENTS_DIR = "segments_enhanced"
NUM_SEGMENTS = 20

def play_segment(idx):
    path = os.path.join(SEGMENTS_DIR, f"seg_{idx:02d}.wav")
    if not os.path.exists(path):
        print(f"[!] File not found: {path}")
        return False
    try:
        subprocess.run(["afplay", path], check=True)
        return True
    except subprocess.CalledProcessError as e:
        print(f"[!] afplay failed: {e}")
        return False

def main():
    print("=" * 60)
    print("  TJCTF Nesting - Speech Transcription Helper")
    print("=" * 60)
    print()
    print("Instructions:")
    print("  - Each segment will auto-play")
    print("  - Press ENTER to replay the current segment")
    print("  - Type what you hear and press ENTER to continue")
    print("  - Type 'skip' to skip a segment")
    print("  - Press Ctrl+C to quit early")
    print()

    transcriptions = [""] * NUM_SEGMENTS
    idx = 0

    while idx < NUM_SEGMENTS:
        print(f"\n--- Segment {idx:02d}/{NUM_SEGMENTS - 1} ---")
        if not play_segment(idx):
            idx += 1
            continue

        try:
            user_input = input("What did you hear? [Enter=replay, word=continue] > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n[!] Interrupted.")
            break

        if user_input == "":
            # Replay
            continue
        elif user_input.lower() == "skip":
            transcriptions[idx] = "?"
            idx += 1
        elif user_input.lower() == "back":
            if idx > 0:
                idx -= 1
            else:
                print("[!] Already at first segment.")
        else:
            transcriptions[idx] = user_input
            idx += 1

    print("\n" + "=" * 60)
    print("  TRANSCRIPTION RESULT")
    print("=" * 60)
    words = []
    for i, txt in enumerate(transcriptions):
        display = txt if txt else "?"
        print(f"  seg_{i:02d}: {display}")
        if txt and txt != "?":
            words.append(txt)

    combined = " ".join(words)
    print(f"\n  Combined: {combined}")

    # Also save to file
    with open("transcription.txt", "w") as f:
        for i, txt in enumerate(transcriptions):
            f.write(f"seg_{i:02d}: {txt}\n")
        f.write(f"\ncombined: {combined}\n")
    print("\n  Saved to: transcription.txt")

if __name__ == "__main__":
    main()
