# The song as ElevenLabs made it (sounds/elevenlabs-song.mp3) -> the one the game plays (sounds/elevenlabs-song.wav, which
# scripts/generate-sounds.mjs loops):
#
#   blender -b --factory-startup --python art-source/song.py
#
# A semitone higher at the same speed (Rubber Band, in Blender's audio library). It came out in A flat major's notes; in A
# major's it is in the effects' key: the win chime and the scatters' climb (A B C# E F#) are all in it. Nothing else: unlike the
# other games' songs its bass is light where the symbols' landing plop is (33% of it lies under 120 Hz, over half of theirs).

import os
import wave

import aud
import numpy as np

KEY = 1

SOUNDS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sounds')
RATE = 44100

# (the take is at 48 kHz)
song = aud.Sound(os.path.join(SOUNDS, 'elevenlabs-song.mp3')).resample(RATE, False)
higher = song.timeStretchPitchScale(1.0, 2 ** (KEY / 12), aud.STRETCHER_QUALITY_HIGH, False)
samples = np.asarray(higher.data(), np.float64)
samples *= 0.98 / np.abs(samples).max()

with wave.open(os.path.join(SOUNDS, 'elevenlabs-song.wav'), 'wb') as out:
	out.setnchannels(samples.shape[1])
	out.setsampwidth(2)
	out.setframerate(RATE)
	out.writeframes((samples * 32767).round().astype('<i2').tobytes())
print('elevenlabs-song.wav: %.2f s' % (len(samples) / RATE))
