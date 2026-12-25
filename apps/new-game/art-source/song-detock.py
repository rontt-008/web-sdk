# Takes the wooden "tock" off every beat of the ElevenLabs song (the user, 2026-12-21: "i dont like the one
# instrument used in this, it would be perfect if the zylophone type of sound or whatever every 750ms or so
# could be removed").
#
# The tock is the same sound on every beat (on 98% of the 125 beats: a click fading in ~0.1 s and two
# wooden tones, ~398 and ~484 Hz, ringing ~0.6 s; 85 BPM, a beat 706 ms), so it is learned from all of them
# and taken off each: in a spectrogram (2048-sample frames, 256 apart), for each beat (its onset found
# within 35 ms of the 85 BPM grid, by the click) how much louder each bin is than just before the beat,
# from 23 ms before to `SPAN` s after; the tock's shape = the PERCENTILE-th percentile of that over the beats
# (what is there on nearly every beat: the chords, the bass line and the snare change from beat to beat, so
# they aren't in it, nor is the hi-hat between the beats, on ~70% of them), widened 2 bins each way (a tone
# spreads over several); then each beat's tock (that shape times the beat's own strength, fitted, times
# STRENGTH) taken off its bins, but never below the bin's level just before the beat (so the music under it
# isn't ducked) nor below FLOOR of what was there, the gains smoothed over 3 frames (no warbling). Only from
# LOW_HZ up: the kick and the bass are left alone. The phase is kept, so the rest sounds as it did.
# Measured (scratchpad bin-course.py / beat-tone2.py / tock-profile.py): its 398 and 484 Hz tones and its
# tones above ~1.6 kHz down to the music's own level all through the beat (the 300-600 Hz band rises only
# 1-3 dB on a beat now, was 19-26), the click left on the beats no stronger than the hi-hat between them;
# the hi-hat, the kick and the bass unchanged. The tock was much of the song: 250-500 Hz -10 dB, the whole
# -2.9 dB on average. (STRENGTH 2.5 / FLOOR 0.08, gentler: its 398 Hz tone stays ~12 dB over the music.)
# A new chord note right on a beat near 398 Hz (the chords' G#, 415 Hz) may come out a little thinner.
#
#   <Blender's python> -I art-source/song-detock.py -- sounds/elevenlabs-song.wav sounds/elevenlabs-song-detocked.wav
#   (Blender's: C:/Program Files (x86)/Steam/steamapps/common/Blender/5.3/python/bin/python.exe; numpy)
import sys
import wave

import numpy as np

SR = 44100
BPM = 85.0
PHASE = 0.684  # s: the first beat of the grid (scratchpad beat-tone.py)
N, HOP = 2048, 256
SPAN = 0.66  # s after the beat the tock is taken off (to just before the next beat)
PERCENTILE = 15
FLOOR = 0.03  # never below 3% (-30 dB) of what was there
LOW_HZ = 250
STRENGTH = 5.0  # times each beat's fitted tock taken off (the never-below-before rule stops it short)
GAIN_RANGE = (0.5, 3.0)  # each beat's fitted strength kept within this
WIDEN = 2  # bins

args = sys.argv[sys.argv.index('--') + 1:]
src, dst = args[:2]
# (--strength x / --floor y try other settings)
if '--strength' in args:
	STRENGTH = float(args[args.index('--strength') + 1])
if '--floor' in args:
	FLOOR = float(args[args.index('--floor') + 1])
with wave.open(src) as w:
	assert w.getframerate() == SR and w.getsampwidth() == 2 and w.getnchannels() == 2
	data = np.frombuffer(w.readframes(w.getnframes()), dtype='<i2').reshape(-1, 2).astype(np.float64) / 32768

win = np.hanning(N + 1)[:N]


def stft(x):
	xp = np.concatenate([np.zeros(N), x, np.zeros(N)])
	frames = np.lib.stride_tricks.sliding_window_view(xp, N)[::HOP] * win
	return np.fft.rfft(frames, axis=1)


def istft(X, length):
	frames = np.fft.irfft(X, n=N, axis=1) * win
	out = np.zeros((len(frames) - 1) * HOP + N)
	norm = np.zeros_like(out)
	for i, fr in enumerate(frames):
		out[i * HOP:i * HOP + N] += fr
		norm[i * HOP:i * HOP + N] += win ** 2
	out /= np.maximum(norm, 1e-8)
	return out[N:N + length]


# frame i is centred on sample i * HOP - N / 2 (the padding)
frame_of = lambda t: int(round((t * SR + N / 2) / HOP))
f = np.fft.rfftfreq(N, 1 / SR)
L, R = stft(data[:, 0]), stft(data[:, 1])
mid = np.abs((L + R) / 2)

# each beat's onset: the click (1.2-8 kHz flux), within 35 ms of the grid
band = (f >= 1200) & (f < 8000)
flux = np.concatenate([[0], np.maximum(0, np.diff(np.log1p(mid[:, band] * 10), axis=0)).sum(1)])
beat = 60 / BPM
grid = np.arange(PHASE, len(data) / SR - SPAN - 0.1, beat)
reach = int(round(0.035 * SR / HOP))
onsets = []
for t in grid:
	c = frame_of(t)
	onsets.append(c - reach + int(np.argmax(flux[c - reach:c + reach + 1])))
onsets = np.array(onsets)

pre0, pre1 = -int(0.116 * SR / HOP), -int(0.029 * SR / HOP)  # the level just before the beat
t0, t1 = -int(0.023 * SR / HOP), int(SPAN * SR / HOP)
taus = np.arange(t0, t1 + 1)
use = f >= LOW_HZ
excess = []
for o in onsets:
	before = np.median(mid[o + pre0:o + pre1], 0)
	excess.append(np.maximum(0, mid[o + taus] - before))
excess = np.array(excess)  # beats x taus x bins
shape = np.percentile(excess, PERCENTILE, axis=0)
# widened by WIDEN bins each way: a tone between two bins spreads over ~4 of them (and its pitch wavers a
# little from beat to beat), so it only goes if all of them go down together
shape = np.max([np.roll(shape, d, axis=1) for d in range(-WIDEN, WIDEN + 1)], axis=0)
shape[:, ~use] = 0
# each beat's own strength: its first 120 ms, 300 Hz-8 kHz, fitted to the shape
fit = (taus >= 0) & (taus <= int(0.12 * SR / HOP))
fb = (f >= 300) & (f < 8000)
gains = []
for e in excess:
	a, s = e[fit][:, fb].ravel(), shape[fit][:, fb].ravel()
	gains.append(np.dot(a, s) / max(np.dot(s, s), 1e-12))
gains = np.array(gains)
print('strength percentiles 5/25/50/75/95: ' + ' '.join(f"{v:.2f}" for v in np.percentile(gains, [5, 25, 50, 75, 95])))
# (the shape is a low percentile, so a typical beat's tock is a little stronger: fitted, but within reason)
gains = np.clip(gains, GAIN_RANGE[0], GAIN_RANGE[1])

# the gain mask: 1 everywhere, less where a tock is. Up to STRENGTH times the beat's tock off, but never
# below the bin's level just before the beat (where the tock is all there is, the music sounds as it did a
# moment before; nothing is ducked under it), nor below FLOOR
mask = np.ones(mid.shape)
for o, g in zip(onsets, gains):
	m = np.maximum(mid[o + taus], 1e-12)
	before = np.median(mid[o + pre0:o + pre1], 0)
	keep = np.maximum(1 - STRENGTH * g * shape / m, np.minimum(1, before / m))
	keep = np.clip(keep, FLOOR, 1)
	mask[o + taus] = np.minimum(mask[o + taus], keep)
# smoothed a little over time (3 frames), so it doesn't warble; not over frequency, which would keep the
# narrow ringing tones from going down (averaged with their untouched neighbours)
pad = np.pad(mask, ((1, 1), (0, 0)), mode='edge')
mask = (pad[:-2] + pad[1:-1] + pad[2:]) / 3

out = np.stack([istft(L * mask, len(data)), istft(R * mask, len(data))], 1)
with wave.open(dst, 'wb') as w:
	w.setnchannels(2)
	w.setsampwidth(2)
	w.setframerate(SR)
	w.writeframes((np.clip(out, -1, 1) * 32767).astype('<i2').tobytes())
print(f"{len(onsets)} beats, onset shift from the grid median {np.median(onsets - [frame_of(t) for t in grid]) * HOP / SR * 1000:+.1f} ms, "
      f"strength {gains.min():.2f}-{gains.max():.2f} (median {np.median(gains):.2f}); shape peak {20 * np.log10(shape.max() + 1e-12):.1f} dB")
