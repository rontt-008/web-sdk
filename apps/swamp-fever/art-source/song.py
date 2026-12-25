# The song as ElevenLabs made it (sounds/elevenlabs-song.mp3) -> the one the game plays (sounds/elevenlabs-song.wav, which
# scripts/generate-sounds.mjs loops):
#
#   blender -b --factory-startup --python art-source/song.py
#
# - KEY: two semitones lower at the same speed (Rubber Band, in Blender's audio library). It came out as a C sharp blues;
#   in B its notes are A major's, the effects' key: the win chime and the scatters' climb (A B C# E F#) are all in it
# - BASS: 62% of it lay at 60-100 Hz, right over the symbols' landing plop (nearly all under 120 Hz); turned down there, it is
#   within 1 dB of what it is in the song the game had till then (Mushroom Maniacs'), at the same loudness

import math
import os
import wave

import aud
import numpy as np

KEY = -2
BASS = {'below': 110, 'dB': -6, 'slope': 0.9}

SOUNDS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sounds')
RATE = 44100


def low_shelf(size, below, dB, slope):
	"""an RBJ low shelf's gain at each of rfft's frequencies"""
	A = 10 ** (dB / 40)
	w = 2 * math.pi * below / RATE
	c = math.cos(w)
	s = 2 * math.sqrt(A) * math.sin(w) / 2 * math.sqrt((A + 1 / A) * (1 / slope - 1) + 2)
	b = (A * ((A + 1) - (A - 1) * c + s), 2 * A * ((A - 1) - (A + 1) * c), A * ((A + 1) - (A - 1) * c - s))
	a = ((A + 1) + (A - 1) * c + s, -2 * ((A - 1) + (A + 1) * c), (A + 1) + (A - 1) * c - s)
	z = np.exp(-2j * np.pi * np.fft.rfftfreq(size))
	return (b[0] + b[1] * z + b[2] * z * z) / (a[0] + a[1] * z + a[2] * z * z)


# (the take is at 48 kHz)
song = aud.Sound(os.path.join(SOUNDS, 'elevenlabs-song.mp3')).resample(RATE, False)
lower = song.timeStretchPitchScale(1.0, 2 ** (KEY / 12), aud.STRETCHER_QUALITY_HIGH, False)
samples = np.asarray(lower.data(), np.float64)

# (a second of silence after it: the filter would wrap its end round to its start)
size = len(samples) + RATE
spectrum = np.fft.rfft(samples, size, axis=0) * low_shelf(size, **BASS)[:, None]
samples = np.fft.irfft(spectrum, size, axis=0)[: len(samples)]
samples *= 0.98 / np.abs(samples).max()

with wave.open(os.path.join(SOUNDS, 'elevenlabs-song.wav'), 'wb') as out:
	out.setnchannels(samples.shape[1])
	out.setsampwidth(2)
	out.setframerate(RATE)
	out.writeframes((samples * 32767).round().astype('<i2').tobytes())
print('elevenlabs-song.wav: %.2f s' % (len(samples) / RATE))
