#!/usr/bin/env python3
"""Analyze enhanced_sum_all.wav for hidden signal content."""
import numpy as np
from scipy.io import wavfile
from scipy import signal
import os, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

os.chdir('/Users/kayz/ai/dns-recon/ctf/tjctf2026/forensics/nesting')
sr, data = wavfile.read('enhanced_sum_all.wav')
print(f"Sample rate: {sr} Hz")
print(f"Duration: {len(data)/sr:.3f} s")
print(f"Samples: {len(data)}")
print(f"Range: [{data.min()}, {data.max()}]  RMS: {np.sqrt(np.mean(data.astype(np.float64)**2)):.1f}")
print(f"Shape: {data.shape}, dtype: {data.dtype}")

# === Variation 1: Speech-band envelope (voice activity detection) ===
print("\n=== V1: Speech-band content (300-3400 Hz) ===")
sos = signal.butter(8, [300, 3400], 'bandpass', fs=sr, output='sos')
speech_band = signal.sosfilt(sos, data.astype(np.float64))
print(f"Speech-band RMS: {np.sqrt(np.mean(speech_band**2)):.1f}")
print(f"Full-band RMS:   {np.sqrt(np.mean(data.astype(np.float64)**2)):.1f}")
ratio = np.sqrt(np.mean(speech_band**2)) / np.sqrt(np.mean(data.astype(np.float64)**2))
print(f"Speech/Full ratio: {ratio:.3f}")

# === Variation 2: Spectrogram with FINE resolution ===
print("\n=== V2: Generating high-detail spectrogram ===")
fig, axes = plt.subplots(3, 1, figsize=(20, 14))

# Full spectrogram
f1, t1, Sxx1 = signal.spectrogram(data.astype(np.float64), sr, nperseg=4096, noverlap=3072)
axes[0].pcolormesh(t1, f1, 10*np.log10(Sxx1 + 1e-9), shading='gouraud', cmap='viridis')
axes[0].set_ylim(0, 4000)
axes[0].set_title('Spectrogram (0-4 kHz) — speech range')
axes[0].set_ylabel('Hz')

# Mid-band 200-2000 Hz
axes[1].pcolormesh(t1, f1, 10*np.log10(Sxx1 + 1e-9), shading='gouraud', cmap='magma')
axes[1].set_ylim(0, 2000)
axes[1].set_title('Spectrogram (0-2 kHz)')
axes[1].set_ylabel('Hz')

# Waveform
t_wave = np.arange(len(data)) / sr
axes[2].plot(t_wave, data, linewidth=0.4)
axes[2].set_title('Waveform')
axes[2].set_xlabel('Time (s)')
axes[2].set_xlim(0, len(data)/sr)

plt.tight_layout()
plt.savefig('enhanced_sum_analysis.png', dpi=110, bbox_inches='tight')
print("Saved enhanced_sum_analysis.png")

# === Variation 3: Detect transient events (potential Morse / chirp boundaries) ===
print("\n=== V3: Transient detection (onsets) ===")
# Use spectral flux
nperseg = 1024
hop = 256
f2, t2, Sxx2 = signal.spectrogram(data.astype(np.float64), sr, nperseg=nperseg, noverlap=nperseg-hop)
log_spec = np.log(Sxx2 + 1e-9)
flux = np.diff(log_spec, axis=1)
flux[flux < 0] = 0
flux_sum = flux.sum(axis=0)
peaks, _ = signal.find_peaks(flux_sum, height=flux_sum.mean()*1.8, distance=10)
print(f"Onset events: {len(peaks)}")
if len(peaks) > 0:
    onset_t = t2[peaks]
    print(f"Onset times (first 25): {[f'{x:.2f}' for x in onset_t[:25]]}")

# === Variation 4: Envelope and pulse pattern (Morse) ===
print("\n=== V4: Morse-style pulse detection ===")
# Hilbert envelope on the whole signal
analytic = signal.hilbert(data.astype(np.float64))
envelope = np.abs(analytic)
# Smooth with 50ms window
smooth_win = int(sr * 0.05)
smoothed = np.convolve(envelope, np.ones(smooth_win)/smooth_win, mode='same')
# Threshold: > 30% of max envelope
threshold = smoothed.max() * 0.3
above = smoothed > threshold
# Find runs of "above"
diffs = np.diff(above.astype(int))
on_starts = np.where(diffs == 1)[0]
on_ends = np.where(diffs == -1)[0]
if len(on_ends) > 0 and on_ends[0] < (on_starts[0] if len(on_starts) > 0 else 0):
    on_ends = on_ends[1:]
runs = []
for i in range(min(len(on_starts), len(on_ends))):
    dur = (on_ends[i] - on_starts[i]) / sr
    gap = (on_starts[i+1] - on_ends[i]) / sr if i+1 < len(on_starts) else 0
    runs.append((on_starts[i]/sr, dur, gap))

print(f"Found {len(runs)} on-events with threshold={threshold:.0f}")
for i, (t, d, g) in enumerate(runs[:30]):
    print(f"  #{i:2}: start={t:.3f}s dur={d:.3f}s gap_to_next={g:.3f}s")

# === Variation 5: Check chapter time samples (was the AXFR project method) ===
print("\n=== V5: Sample values at chapter times ===")
chapter_times = [0.624, 0.998, 1.203, 1.578, 1.982, 4.510, 6.966, 8.731, 8.979, 10.720, 16.497, 22.505]
for ct in chapter_times:
    if ct < len(data)/sr:
        idx = int(ct * sr)
        # Sample value at this time
        v = data[idx]
        # Average over 100ms window
        win = data[max(0,idx-int(sr*0.05)):min(len(data),idx+int(sr*0.05))]
        avg = win.mean()
        envel = np.sqrt(np.mean(win.astype(np.float64)**2))
        print(f"  t={ct:.3f}s  sample={v}  avg={avg:.0f}  RMS={envel:.0f}")

print("\nDone")
