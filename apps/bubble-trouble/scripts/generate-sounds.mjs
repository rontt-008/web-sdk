// @ts-nocheck (a plain Node script, not part of the game)
// Generates every sound of Bubble Trouble, under the names the game plays them by (src/game/sound.ts): Swamp Fever's, with its
// recipes and takes (the user, 2026-12-24: "same sounds no music"). Its generator (apps/swamp-fever/scripts) and
// Mushroom Maniacs' (apps/new-game/scripts) tell how each came to be. Its frog's three
// sounds go by the WILD's name here, and there is one more: sfx_win_merge, Mushroom Maniacs' own.
// This game's own, made with ElevenLabs (the user, 2026-12-26: "create sounds with elevenlabs for the transition and the mascot
// hook and splash animations also the music could be similar as swampfever adn mushroom maniacs but this ocean" vibe): the
// bubbles over the screen (BUBBLES), the pufferfish's (PUFFERFISH) and the song (SONG).
//
//   node scripts/generate-sounds.mjs                  (run from apps/bubble-trouble; pnpm sounds)
//   node scripts/generate-sounds.mjs --preview <dir>  (also writes each sound as <dir>/<name>.wav)
//   node scripts/generate-sounds.mjs --dry ...        (only renders: no sprite written)
//   node scripts/generate-sounds.mjs --only <text>    (renders only the names holding <text>)
//
// Writes static/assets/audio/sounds.{ogg,m4a} + sounds.json (the effects) and music.{ogg,m4a} + music.json (the music) (Ogg for
// most browsers, M4A for Safari).
// ffmpeg isn't installed, so the encoding is done by Blender's own FFmpeg (scripts/sound-io.py;
// BLENDER=<path to blender.exe> if it isn't the Steam one). Each sound is seeded by its name, so
// changing one recipe leaves the others as they were (and Mushroom Maniacs' render here as they do there).
//
// The user's taste in all the games: everything dry (no reverb or echoes: "hollow"), no hums, drones or
// held notes ("i dont like those at all"), no needless dings, one clean hit a sound (several quick ones are
// "a rattle sound and its bad"), a smooth end, nothing shrill (little above 3 kHz), no sound machine-gunned.

import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const SR = 44100;
const TAU = Math.PI * 2;

// ---------------------------------------------------------------------------------------------
// basics

const len = (sec) => Math.max(1, Math.round(sec * SR));
const clamp = (x, lo, hi) => Math.min(hi, Math.max(lo, x));
const smooth = (e0, e1, x) => {
	const t = clamp((x - e0) / (e1 - e0), 0, 1);
	return t * t * (3 - 2 * t);
};
// exponential envelope that is -60 dB after `d` seconds
const ex = (t, d) => Math.exp((-6.9 * t) / d);
const release = (t, hold, rel) => (t > hold ? Math.max(0, 1 - (t - hold) / rel) : 1);

const mtof = (m) => 440 * Math.pow(2, (m - 69) / 12);
const PITCH_CLASS = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };
const n = (name) => {
	const [, letter, accidental, octave] = /^([A-G])([#b]?)(-?\d)$/.exec(name);
	return (
		PITCH_CLASS[letter] +
		(accidental === '#' ? 1 : accidental === 'b' ? -1 : 0) +
		(Number(octave) + 1) * 12
	);
};
const notes = (names) => names.split(' ').map(n);

let rand = Math.random;
const seed = (value) => {
	let s = value | 0;
	rand = () => {
		s = (s + 0x6d2b79f5) | 0;
		let t = Math.imul(s ^ (s >>> 15), 1 | s);
		t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
		return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
	};
};
const rr = (a, b) => a + (b - a) * rand();
const hash = (text) =>
	[...text].reduce((h, c) => Math.imul(h ^ c.charCodeAt(0), 16777619), 2166136261);

// ---------------------------------------------------------------------------------------------
// mono buffers (Float32Array)

const noise = (dur) => {
	const out = new Float32Array(len(dur));
	for (let i = 0; i < out.length; i++) out[i] = rand() * 2 - 1;
	return out;
};
const env = (buf, fn) => {
	for (let i = 0; i < buf.length; i++) buf[i] *= fn(i / SR);
	return buf;
};
const norm = (buf, peak = 1) => {
	let max = 0;
	for (let i = 0; i < buf.length; i++) max = Math.max(max, Math.abs(buf[i]));
	if (max > 0) for (let i = 0; i < buf.length; i++) buf[i] *= peak / max;
	return buf;
};
const mixIn = (dst, src, t = 0, g = 1) => {
	const o = Math.round(t * SR);
	for (let i = 0; i < src.length && o + i < dst.length; i++) dst[o + i] += src[i] * g;
	return dst;
};
const fadeEnd = (buf, sec = 0.01) => {
	const k = Math.min(buf.length, len(sec));
	for (let i = 0; i < k; i++) buf[buf.length - 1 - i] *= i / k;
	return buf;
};

class Biquad {
	constructor(type, f, q = 0.707) {
		this.x1 = this.x2 = this.y1 = this.y2 = 0;
		this.set(type, f, q);
	}
	set(type, f, q = 0.707) {
		const w = (TAU * clamp(f, 10, SR * 0.45)) / SR;
		const cs = Math.cos(w);
		const alpha = Math.sin(w) / (2 * q);
		let b0, b1, b2;
		if (type === 'lp') [b0, b1, b2] = [(1 - cs) / 2, 1 - cs, (1 - cs) / 2];
		else if (type === 'hp') [b0, b1, b2] = [(1 + cs) / 2, -(1 + cs), (1 + cs) / 2];
		else [b0, b1, b2] = [alpha, 0, -alpha]; // band-pass, 0 dB peak
		const a0 = 1 + alpha;
		this.b0 = b0 / a0;
		this.b1 = b1 / a0;
		this.b2 = b2 / a0;
		this.a1 = (-2 * cs) / a0;
		this.a2 = (1 - alpha) / a0;
	}
	tick(x) {
		const y =
			this.b0 * x + this.b1 * this.x1 + this.b2 * this.x2 - this.a1 * this.y1 - this.a2 * this.y2;
		this.x2 = this.x1;
		this.x1 = x;
		this.y2 = this.y1;
		this.y1 = y;
		return y;
	}
}

// filters in place; f may be a function of time
const filter = (buf, type, f, q = 0.707) => {
	const moving = typeof f === 'function';
	const bq = new Biquad(type, moving ? f(0) : f, q);
	for (let i = 0; i < buf.length; i++) {
		if (moving && (i & 31) === 0) bq.set(type, f(i / SR), q);
		buf[i] = bq.tick(buf[i]);
	}
	return buf;
};

// sine whose pitch falls from f0 towards f1 (time constant tau), -60 dB after `decay`
const sweep = (decay, f0, f1, tau) => {
	const out = new Float32Array(len(decay));
	let ph = 0;
	for (let i = 0; i < out.length; i++) {
		const t = i / SR;
		out[i] = Math.sin(TAU * ph) * ex(t, decay) * Math.min(1, t / 0.002);
		ph += (f1 + (f0 - f1) * Math.exp(-t / tau)) / SR;
	}
	return out;
};

// additive voice: parts = [[ratio, gain, decaySeconds]]
function partials(freq, dur, parts, { attack = 0.001, hold = Infinity, rel = 0.05 } = {}) {
	const out = new Float32Array(len(dur));
	for (const [ratio, g, d] of parts) {
		const f = freq * ratio;
		if (f > SR * 0.45) continue;
		const w = (TAU * f) / SR;
		const k = Math.exp(-6.9 / (d * SR));
		let a = g;
		for (let i = 0; i < out.length; i++) {
			out[i] += Math.sin(w * i) * a;
			a *= k;
		}
	}
	for (let i = 0; i < out.length; i++) {
		const t = i / SR;
		out[i] *= Math.min(1, t / attack) * release(t, hold, rel);
	}
	return fadeEnd(out, 0.005);
}

// a bank of damped resonators (modes: [[freq, gain, seconds to -60 dB]]) rung by `input`: how a
// struck solid sounds, each mode ringing at its own pitch and dying at its own rate
function resonate(input, modes) {
	const out = new Float32Array(input.length);
	for (const [f, g, d] of modes) {
		if (f > SR * 0.45) continue;
		const w = (TAU * f) / SR;
		const r = Math.exp(-6.9 / (d * SR));
		const c = 2 * r * Math.cos(w);
		const r2 = r * r;
		const s = Math.sin(w) * g;
		let y1 = 0;
		let y2 = 0;
		for (let i = 0; i < input.length; i++) {
			const y = c * y1 - r2 * y2 + input[i] * s;
			y2 = y1;
			y1 = y;
			out[i] += y;
		}
	}
	return out;
}

// ---------------------------------------------------------------------------------------------
// mixing: a stereo bus, dry (no reverb or echoes at all: the user hears them as "hollow")

const panGains = (p, gain) => {
	const angle = ((clamp(p, -1, 1) + 1) * Math.PI) / 4;
	return [Math.cos(angle) * Math.SQRT2 * gain, Math.sin(angle) * Math.SQRT2 * gain];
};

class Mix {
	constructor(seconds = 1) {
		const size = len(seconds);
		this.L = new Float32Array(size);
		this.R = new Float32Array(size);
		this.end = 0;
	}
	ensure(size) {
		if (size <= this.L.length) return;
		const grown = Math.max(size, Math.ceil(this.L.length * 1.5));
		for (const key of ['L', 'R']) {
			const a = new Float32Array(grown);
			a.set(this[key]);
			this[key] = a;
		}
	}
	// `pan` from -1 (left) to 1 (right), or [from, to] to move across over the sound
	add(src, t = 0, { gain = 1, pan = 0 } = {}) {
		const o = Math.max(0, Math.round(t * SR));
		this.ensure(o + src.length);
		this.end = Math.max(this.end, o + src.length);
		const [from, to] = Array.isArray(pan) ? pan : [pan, pan];
		let [gl, gr] = panGains(from, gain);
		for (let i = 0; i < src.length; i++) {
			if (from !== to && (i & 63) === 0)
				[gl, gr] = panGains(from + ((to - from) * i) / src.length, gain);
			this.L[o + i] += src[i] * gl;
			this.R[o + i] += src[i] * gr;
		}
		return this;
	}
	render() {
		return { L: this.L.slice(0, this.end), R: this.R.slice(0, this.end) };
	}
}

function peakOf({ L, R }) {
	let peak = 0;
	for (let i = 0; i < L.length; i++) peak = Math.max(peak, Math.abs(L[i]), Math.abs(R[i]));
	return peak;
}

// a sound built on the bus, its top softened (nothing shrill) and its rumble below 30 Hz gone
const dry = (build, { top = 4600, seconds = 3 } = {}) => {
	const mx = new Mix(seconds);
	build(mx);
	const out = mx.render();
	for (const ch of [out.L, out.R]) {
		filter(ch, 'lp', top);
		filter(ch, 'hp', 30);
	}
	return out;
};

// ---------------------------------------------------------------------------------------------
// the takes (art-source/sounds)
// - the ones not named here: Mushroom Maniacs' (its generator has their prompts)
// - the WILDs' (elevenlabs-wild-grab, -bite and -gulp): the ones of Swamp Fever's frog (its generator has theirs)
// - the bubbles' and the pufferfish's (elevenlabs-bubbles-rise, -hook-drop, -hook-bite, -hook-yank and -splash): BUBBLES and
//   PUFFERFISH have theirs
// - the song: elevenlabs-song.mp3 as made, elevenlabs-song.wav as played (SONG)

const SOURCE_DIR = path.join(path.dirname(fileURLToPath(import.meta.url)), '../art-source/sounds');

// a plain 16-bit PCM WAV at SR: its channels, as samples from -1 to 1
const readWav = (name) => {
	const file = path.join(SOURCE_DIR, name);
	const raw = fs.readFileSync(file);
	let pos = 12;
	let format;
	let data;
	while (pos + 8 <= raw.length) {
		const id = raw.toString('ascii', pos, pos + 4);
		const size = raw.readUInt32LE(pos + 4);
		if (id === 'fmt ')
			format = {
				tag: raw.readUInt16LE(pos + 8),
				channels: raw.readUInt16LE(pos + 10),
				rate: raw.readUInt32LE(pos + 12),
				bits: raw.readUInt16LE(pos + 22),
			};
		if (id === 'data') data = raw.subarray(pos + 8, pos + 8 + size);
		pos += 8 + size + (size & 1);
	}
	if (!format || !data || format.tag !== 1 || format.bits !== 16 || format.rate !== SR)
		throw new Error(`${file}: expected a 16-bit PCM WAV at ${SR} Hz`);
	const { channels } = format;
	const frames = Math.floor(data.length / (2 * channels));
	return Array.from({ length: channels }, (_, c) => {
		const out = new Float32Array(frames);
		for (let i = 0; i < frames; i++) out[i] = data.readInt16LE((i * channels + c) * 2) / 32768;
		return out;
	});
};

// a file taken exactly as it is (not trimmed or levelled again: Snow Blind's UI click, already its level).
// (wav() writes x 32767: read back exactly)
const sampleAsIs = (name) => {
	const [L, R = L] = readWav(name);
	const k = 32768 / 32767;
	return { L: L.map((v) => v * k), R: R.map((v) => v * k) };
};

// one of the takes as it is (only levelled, by main), from a millisecond before it starts
const asIs = (name) => {
	const [L, R = L] = readWav(name);
	let peak = 0;
	for (let i = 0; i < L.length; i++) peak = Math.max(peak, Math.abs(L[i]), Math.abs(R[i]));
	const onset = L.findIndex((v, i) => Math.max(Math.abs(v), Math.abs(R[i])) > peak * 0.02);
	const start = Math.max(0, onset - len(0.001));
	const out = { L: L.slice(start), R: R.slice(start) };
	if (start > 0)
		for (const ch of [out.L, out.R]) for (let i = 0, k = len(0.001); i < k; i++) ch[i] *= i / k;
	return { L: fadeEnd(out.L, 0.02), R: fadeEnd(out.R, 0.02) };
};

// ---------------------------------------------------------------------------------------------
// struck wood and dry leaves (Mushroom Maniacs' voices)

// a plain, soft, low thump, falling from f0 to f1
const thump = (decay = 0.3, f0 = 100, f1 = 44) => norm(sweep(decay, f0, f1, 0.035));

// a knock on carved wood: a short "tok", the block's two higher modes gone almost at once, and the
// touch of the mallet. pitch 1: about 620 Hz
const woodKnock = (pitch = 1, { decay = 0.07 } = {}) => {
	const hit = new Float32Array(len(decay + 0.02));
	mixIn(
		hit,
		filter(
			env(noise(0.004), (t) => ex(t, 0.002)),
			'lp',
			3000,
		),
		0,
	);
	const f = 620 * pitch;
	const modes = [
		[f, 1, decay],
		[f * 2.76, 0.35, decay * 0.45],
		[f * 5.4, 0.1, decay * 0.25],
	];
	return fadeEnd(norm(filter(resonate(hit, modes), 'lp', 4000)), 0.005);
};

// a wooden bar struck with a soft mallet (a marimba): the note and its bar's two higher modes (about 3.9
// and 9.2 times up) dying away quicker, and the mallet's tiny knock; struck and gone, nothing held
const marimba = (m, dur = 0.6) => {
	const out = partials(
		mtof(m),
		dur,
		[
			[1, 1, dur * 0.9],
			[3.93, 0.3, dur * 0.18],
			[9.2, 0.06, dur * 0.06],
		],
		{ attack: 0.0015 },
	);
	mixIn(
		out,
		norm(
			filter(
				env(noise(0.006), (t) => ex(t, 0.002)),
				'lp',
				2200,
			),
		),
		0,
		0.08,
	);
	return norm(filter(out, 'lp', 4200));
};

// one crackle of a dry leaf: a tiny burst of noise round `centre` Hz
const leafCrackle = (centre) =>
	norm(
		filter(
			filter(
				env(noise(0.03), (t) => smooth(0, 0.0015, t) * ex(t, rr(0.008, 0.02))),
				'bp',
				centre * rr(0.8, 1.25),
				1.1,
			),
			'lp',
			3000,
		),
	);

// dry leaves rustling: `count` crackles over `dur`, fewer and softer as it goes
const rustle = (dur, { count = 14, centre = 1500 } = {}) => {
	const out = new Float32Array(len(dur + 0.05));
	for (let k = 0; k < count; k++) {
		const at = dur * 0.85 * Math.pow(k / count, 1.4) + rr(0, 0.012);
		mixIn(out, leafCrackle(centre), at, (1 - k / (count + 2)) * rr(0.5, 1));
	}
	return norm(out);
};

// ---------------------------------------------------------------------------------------------
// playing a take faster or slower

// mono samples played at `rate` (above 1 faster, so higher and shorter)
const atRate = (src, rate) => {
	const out = new Float32Array(Math.floor((src.length - 1) / rate));
	for (let i = 0; i < out.length; i++) {
		const p = i * rate;
		const j = Math.floor(p);
		out[i] = src[j] + (src[j + 1] - src[j]) * (p - j);
	}
	return out;
};

// a stereo sound ({ L, R }) played at `rate`
const stereoAt = ({ L, R }, rate) => ({ L: atRate(L, rate), R: atRate(R, rate) });

// a stereo sound ({ L, R }) added to a Mix at `t`, each side to its own
const addStereo = (mx, { L, R }, t = 0, gain = 1) => {
	mx.add(L, t, { pan: -1, gain: gain / Math.SQRT2 });
	mx.add(R, t, { pan: 1, gain: gain / Math.SQRT2 });
};

// ---------------------------------------------------------------------------------------------
// the board's (Mushroom Maniacs')

// A reel's symbols landing: ElevenLabs' mushroom cap plopping down (nearly all below 120 Hz), each reel's a
// hair higher or lower so five in a row don't sound machine-made, from the left to the right of the board
const REEL_PITCH = [1.04, 0.97, 1.02, 0.95, 1.0];
const landing = (k) => () =>
	dry((mx) => {
		const { L, R } = asIs('elevenlabs-mushroom-land.wav');
		const mono = L.map((v, i) => (v + R[i]) / 2);
		mx.add(atRate(mono, REEL_PITCH[k - 1]), 0, { pan: -0.32 + 0.16 * (k - 1) });
	});

// The k-th FS symbol landing this spin: ElevenLabs' magic acorn, a warm bonk and a soft bell (at `bell` Hz as
// made), the bell climbing the A major pentatonic, A B C# E F#
const FS_DROP = { file: 'elevenlabs-fs-bonk.wav', bell: 575 };
const FS_DROP_NOTES = notes('A4 B4 C#5 E5 F#5');
const fsDrop = (k) => () => stereoAt(asIs(FS_DROP.file), mtof(FS_DROP_NOTES[k - 1]) / FS_DROP.bell);

// A win: ElevenLabs' marimba shimmer, one soft swell; a C major chord as made, played lower: A major
const WIN_CHIME = { file: 'elevenlabs-win-chime.wav', semitones: -3 };
const winChime = () => stereoAt(asIs(WIN_CHIME.file), 2 ** (WIN_CHIME.semitones / 12));

// The FS symbols winning the bonus (and more free spins): ElevenLabs' marimba burst, a C major chord blooming
// upwards as made, played lower: A major
const FS_HIT = { file: 'elevenlabs-fs-hit.wav', semitones: -3 };
const fsHit = () => stereoAt(asIs(FS_HIT.file), 2 ** (FS_HIT.semitones / 12));

// The set falling out as a spin starts (Board): ElevenLabs' rubbery boop at B5
const SPIN_POP = 'elevenlabs-spin-pop.wav';

// WILDs merging into a big one: ElevenLabs' poof of spores, its rising shimmer (made in C
// major, played lower: A major) from 30 ms on; all of it dying away (SPAWN_TAIL): untouched till `from` s, then
// half as loud every `halfLife` s, gone by `end` s
const SPAWN_TAIL = { from: 0.14, halfLife: 0.055, end: 0.45 };
const wildSpawnPoof = () => {
	const mx = new Mix(1.5);
	addStereo(mx, asIs('elevenlabs-wild-spawn.wav'));
	addStereo(mx, stereoAt(asIs('elevenlabs-spawn-shimmer.wav'), 2 ** (-3 / 12)), 0.03, 1.1);
	const { L, R } = mx.render();
	const { from, halfLife, end } = SPAWN_TAIL;
	const ringOut = (buf) => {
		const out = buf.slice(0, Math.min(buf.length, len(end)));
		for (let i = len(from); i < out.length; i++)
			out[i] *= Math.pow(0.5, (i / SR - from) / halfLife);
		return fadeEnd(out, 0.04);
	};
	return { L: ringOut(L), R: ringOut(R) };
};

// The WILDs' multipliers doubling: two knocks on wood, a fourth apart going up ("tok-TOK"), and a soft
// low touch under the second
const multiplierUp = () =>
	dry(
		(mx) => {
			mx.add(woodKnock(0.8), 0, { gain: 0.7, pan: -0.1 });
			mx.add(woodKnock(0.8 * 1.335), 0.085, { gain: 0.9, pan: 0.1 });
			mx.add(norm(sweep(0.12, 140, 70, 0.02)), 0.085, { gain: 0.3 });
		},
		{ top: 4000, seconds: 0.6 },
	);

// A line win and its multiplier running together into what it won (WinLine): Mushroom Maniacs' merge, a soft thump with a knock on wood,
// and A and E struck on the marimba a moment apart
const winMerge = () =>
	dry(
		(mx) => {
			mx.add(thump(0.35, 110, 50), 0, { gain: 0.5 });
			mx.add(woodKnock(0.7), 0, { gain: 0.45 });
			notes('A4 E5').forEach((m, k) =>
				mx.add(marimba(m, 0.6), 0.01 + k * 0.03, { gain: 0.5, pan: -0.15 + 0.3 * k }),
			);
		},
		{ top: 4400, seconds: 1 },
	);

// The free spins intro (its sign up): two soft thumps, leaves rustling off the second
const jingle = () =>
	dry((mx) => {
		mx.add(thump(0.45, 90, 40), 0, { gain: 0.4 });
		mx.add(thump(0.6, 85, 38), 0.5, { gain: 0.5 });
		mx.add(rustle(0.4), 0.51, { gain: 0.16, pan: 0.2 });
	});

// The free spins won (the total up): a soft thump, leaves rustling off it
const youWon = () =>
	dry((mx) => {
		mx.add(thump(0.5, 90, 40), 0, { gain: 0.45 });
		mx.add(rustle(0.35), 0.01, { gain: 0.15 });
	});

// A win counting up (winSounds' startWinTicks): a little wooden tick, soft and dry, five of them a step apart; a
// big win's step up as it climbs, two by turns, so it is never one sound machine-gunned
const WIN_TICK_PITCH = [1, 1.122, 1.26, 1.335, 1.498];
const winTick = (k) => () =>
	dry(
		(mx) => {
			const pitch = WIN_TICK_PITCH[k - 1];
			mx.add(woodKnock(1.6 * pitch, { decay: 0.03 }), 0, { gain: 0.8 });
			mx.add(norm(sweep(0.035, 420 * pitch, 260 * pitch, 0.008)), 0, { gain: 0.25 });
		},
		{ top: 4200, seconds: 0.3 },
	);

// A big win climbing a level (its name slamming in, BigWin): a soft thump, a rustle of leaves and a quick strum
// up a chord on the marimba over the same an octave down, a chord higher each level (A, D, E, F#m, A)
const TIER_CHORDS = ['A4 C#5 E5 A5', 'D5 F#5 A5', 'E5 G#5 B5', 'F#5 A5 C#6', 'A5 C#6 E6'];
const tierSting = (k) => () =>
	dry(
		(mx) => {
			mx.add(thump(0.5, 95 + 6 * k, 40), 0, { gain: 0.6 });
			mx.add(rustle(0.35), 0.005, { gain: 0.2 });
			const chord = notes(TIER_CHORDS[k - 1]);
			chord.forEach((m, j) => {
				const pan = -0.3 + (0.6 * j) / (chord.length - 1);
				mx.add(marimba(m, 1), 0.03 + j * 0.045, { gain: 0.55, pan });
				mx.add(marimba(m - 12, 0.9), 0.02 + j * 0.012, { gain: 0.32, pan: -pan });
			});
		},
		{ top: 5000, seconds: 2 },
	);

// A big win's (or the bonus total's) count done, the amount kicking: a deeper thump with a rustle of leaves, the
// A major chord struck low to high on the marimba and a run up it
const winEnd = () =>
	dry(
		(mx) => {
			mx.add(thump(0.6, 92, 38), 0, { gain: 0.6 });
			mx.add(rustle(0.45), 0.01, { gain: 0.22 });
			notes('A2 E3 A3 C#4 E4 A4').forEach((m, k) =>
				mx.add(marimba(m, 1.2), k * 0.018, { gain: 0.3, pan: -0.3 + 0.12 * k }),
			);
			notes('A4 C#5 E5 A5 C#6 E6').forEach((m, k) =>
				mx.add(marimba(m, 0.75), 0.06 + k * 0.05, { gain: 0.4, pan: -0.4 + 0.16 * k }),
			);
		},
		{ top: 5000, seconds: 2.5 },
	);

// A cut of one of ElevenLabs' takes, from `from` s on (right before its hit, so it is heard the moment it is played), dying
// away over the last third of the `lasts` s it plays, `semitones` lower if given, its top softened from `top` Hz up; `swell`:
// how loud it is at each moment, if not as made
const cutTake =
	({ file, from, lasts, semitones = 0, top, swell = () => 1 }) =>
	() => {
		const cut = (ch) => {
			const out = ch.slice(len(from), len(from + lasts));
			for (let i = 0, k = len(0.002); i < k; i++) out[i] *= i / k;
			return env(out, (t) => swell(t) * (1 - smooth((lasts * 2) / 3, lasts, t)));
		};
		const [L, R = L] = readWav(file);
		return dry((mx) => addStereo(mx, stereoAt({ L: cut(L), R: cut(R) }, 2 ** (semitones / 12))), {
			top,
		});
	};

// ---------------------------------------------------------------------------------------------
// the WILDs' as they set off (Wilds) and a symbol's as it pops (SymbolPop): those of Swamp Fever's frog catching a fly (the gulp
// isn't played)

// - grab: as it sets off to the bubble
// - bite: as it comes down on it (one sound with a reel's landing, played with it)
// - gulp: right after that
const WILD = {
	grab: { file: 'elevenlabs-wild-grab.wav', from: 0.029, lasts: 0.16, top: 2500 },
	bite: { file: 'elevenlabs-wild-bite.wav', from: 0.012, lasts: 0.2, semitones: -4, top: 1600 },
	gulp: { file: 'elevenlabs-wild-gulp.wav', from: 0.138, lasts: 0.36, top: 2700 },
};

// ---------------------------------------------------------------------------------------------
// the bubbles over the screen (Transition), into and out of every bonus

// Made with ElevenLabs (eleven_text_to_sound_v3, 3.4 s, prompt influence 0.6, the third of four): "Hundreds of round air bubbles
// rushing up through clear water, close to the listener: lively, crisp, plump blub-blub bubbling that swells quickly, is thickest
// after one second, then thins out to a few last single bubbles. Clear watery mid tones, light and playful, dry, no rumble, no
// splash, no music, no voice." (Asked for a soft, deep, muffled rush it came out nearly all under 300 Hz, lost on a phone's
// speaker; a diver's breath, as an airy, echoing whoosh.)
// It bubbles evenly all along: `swell` has it grow till the bubbles hide the screen (1.13-1.46 s) and thin out as they float off.
const BUBBLES = {
	file: 'elevenlabs-bubbles-rise.wav',
	from: 0.17,
	lasts: 2.6,
	top: 3600,
	swell: (t) => (0.3 + 0.7 * smooth(0, 1.05, t)) * (1 - 0.7 * smooth(1.4, 2.4, t)),
};

// ---------------------------------------------------------------------------------------------
// the pufferfish's (MascotSpine plays each as his animations get to it: MASCOT.sounds in constants)

// Made with ElevenLabs too, four takes each:
// - drop: the hook sinks in before him. "One single cute cartoon water drop: a round, hollow, low "bloop" as something small sinks
//   into water. Smooth, full, mellow, one note, no click, no fizz, dry, nothing else." (the first)
// - bite: he bites on it. "A fat cartoon fish snapping its mouth shut on a fishing hook: one single muffled, plump chomp, low and
//   rounded, very short, dry close-mic, no crunch, no reverb, no voice." (the fourth; without the click before it)
// - yank: it rips him off the top of the screen. "Cartoon fishing line snapping tight and yanking a fish straight up out of the
//   water: a short rubbery twang, then one fast rising whoosh of water shooting upwards with a few bubbles, gone in under a second.
//   Warm, dry, close-mic, not shrill, no reverb, no voice." (the second)
// - splash: he falls back in. "A plump, heavy fish dropping into water from above: one big round cartoon splash with a deep
//   ker-plunk, right at the start, followed by soft fizzing bubbles that quickly die away. Warm, full, dry close-mic, no reverb, no
//   voice." (the second)
const PUFFERFISH = {
	drop: { file: 'elevenlabs-hook-drop.wav', from: 0.03, lasts: 0.24, top: 3000 },
	bite: { file: 'elevenlabs-hook-bite.wav', from: 0.205, lasts: 0.22, top: 2400 },
	yank: { file: 'elevenlabs-hook-yank.wav', from: 0.028, lasts: 0.75, top: 3800 },
	splash: { file: 'elevenlabs-splash.wav', from: 0.066, lasts: 1.3, top: 4600 },
};

// ---------------------------------------------------------------------------------------------
// the music

// The song: made with ElevenLabs' music model (eleven_music_v2_5, instrumental, 90 s asked, the first of four) from "Laid-back
// lo-fi hip hop with a deep underwater feel, instrumental. A clean electric guitar through slow, watery chorus and gentle tremolo
// is the clear star from the first bar, playing a simple, catchy, slightly mysterious minor-pentatonic tune with plenty of space
// between the phrases. Under it short, wobbly Rhodes minor-seventh chords, a round upright bass and dusty boom-bap drums with a
// soft snare and swung hats at 84 BPM. Floating, dreamy, cool and grown-up, never cute, never playful, never tropical. Warm, worn
// tape tone with soft, muffled highs. Key of F sharp minor. Starts straight into the groove, steady the whole way with a gentle
// variation in the middle, no build-ups and no big ending. Clean close mix: no pads, no drones, no organ, no mallet instruments, no
// bells, no woodblocks, no ukulele, no steel drums, no vinyl crackle, no sound effects, no vocals."
// It came out at 84.00 BPM: the electric piano as if from under water, the tune joining in after 12 bars. (The second is close to
// it, its guitar clearer; the other two, asked as a slow surf rock, have a pad humming under them.) art-source/song.py moves it a
// semitone up, into the effects' key.
// Looped: 24 bars of its 30, from its fifth bar on (samples at 44.1 kHz; a bar is 126,000): 8 calm ones, 16 with the tune. Its last
// `crossfade` s are blended (equal power) into what came before `from`, so the wrap carries on as the song did there. 68.57 s.
const SONG = { file: 'elevenlabs-song.wav', from: 504000, to: 3528000, crossfade: 0.4 };
const songLoop = ({ file, from, to, crossfade }) => {
	const [L, R = L] = readWav(file);
	const n = len(crossfade);
	const loop = (ch) => {
		const out = ch.slice(from, to);
		for (let i = 0; i < n; i++) {
			const k = i / n;
			out[out.length - n + i] =
				ch[to - n + i] * Math.cos((k * Math.PI) / 2) +
				ch[from - n + i] * Math.sin((k * Math.PI) / 2);
		}
		return out;
	};
	return { L: loop(L), R: loop(R) };
};

// ---------------------------------------------------------------------------------------------
// sprite

// The music, in a sprite of its own (music.*: assets' `music`, loaded after the effects so they're ready first): one
// song, played all the time, the free spins and the big wins too.
// Its level: as loud to the ear (LUFS) as Mushroom Maniacs' and Swamp Fever's songs in their games
const MUSIC = {
	bgm_main: { level: -28.6, peak: 0.95, loop: true, render: () => songLoop(SONG) },
};

// level: loudest 400 ms RMS to aim for (dBFS); peak: ceiling. { sample }: a file as it is. Mushroom Maniacs' levels
// for its sounds
const SOUNDS = {
	sfx_btn_general: { sample: 'snow-blind-btn-general.wav' },
	sfx_btn_spin: { level: -24.2, peak: 0.85, render: () => asIs(SPIN_POP) },
	sfx_winlevel_small: { level: -21, peak: 0.85, render: winChime },
	sfx_scatter_win_v2: { level: -21, render: fsHit },
	sfx_wild_spawn: { level: -27.3, render: wildSpawnPoof },
	sfx_multiplier_up: { level: -24, peak: 0.75, render: multiplierUp },
	sfx_win_merge: { level: -21, peak: 0.7, render: winMerge },
	// (thumps: a thump alone louder than -25 booms)
	jng_intro_fs: { level: -25, render: jingle },
	sfx_youwon_panel: { level: -25, render: youWon },
	sfx_winlevel_end: { level: -18, peak: 0.85, render: winEnd },
	sfx_wild_grab: { level: -24.5, peak: 0.85, render: cutTake(WILD.grab) },
	sfx_wild_bite: { level: -28, peak: 0.7, render: cutTake(WILD.bite) },
	sfx_wild_gulp: { level: -19.5, peak: 0.7, render: cutTake(WILD.gulp) },
	sfx_transition: { level: -26, peak: 0.6, render: cutTake(BUBBLES) },
	sfx_hook_drop: { level: -28, peak: 0.5, render: cutTake(PUFFERFISH.drop) },
	sfx_hook_bite: { level: -27, peak: 0.6, render: cutTake(PUFFERFISH.bite) },
	sfx_hook_yank: { level: -24, peak: 0.7, render: cutTake(PUFFERFISH.yank) },
	sfx_splash: { level: -22, peak: 0.8, render: cutTake(PUFFERFISH.splash) },
};
for (let k = 1; k <= 5; k++) {
	SOUNDS[`sfx_reel_stop_${k}`] = { level: -27, peak: 0.8, render: landing(k) };
	SOUNDS[`sfx_scatter_stop_${k}`] = { level: -21 + 0.5 * (k - 1), peak: 0.85, render: fsDrop(k) };
	// (soft: they come ten a second)
	SOUNDS[`sfx_win_tick_${k}`] = { level: -33, peak: 0.6, render: winTick(k) };
	SOUNDS[`sfx_bigwin_tier_${k}`] = { level: -19 + 0.4 * (k - 1), peak: 0.85, render: tierSting(k) };
}

function trimTail({ L, R }) {
	const peak = peakOf({ L, R });
	let end = L.length;
	while (end > 1 && Math.abs(L[end - 1]) < peak * 1e-3 && Math.abs(R[end - 1]) < peak * 1e-3) end--;
	return { L: fadeEnd(L.slice(0, end), 0.03), R: fadeEnd(R.slice(0, end), 0.03) };
}

// loudest 400 ms window, RMS over both channels
function loudness({ L, R }) {
	const win = Math.min(L.length, len(0.4));
	let sum = 0;
	for (let i = 0; i < win; i++) sum += L[i] * L[i] + R[i] * R[i];
	let max = sum;
	for (let i = win; i < L.length; i++) {
		sum += L[i] * L[i] + R[i] * R[i] - L[i - win] * L[i - win] - R[i - win] * R[i - win];
		max = Math.max(max, sum);
	}
	return 10 * Math.log10(Math.max(max, 1e-12) / (2 * len(0.4)));
}

// share of the energy above 3 kHz (the user hears that as shrill)
function stats({ L, R }) {
	const mono = new Float32Array(L.length);
	for (let i = 0; i < L.length; i++) mono[i] = (L[i] + R[i]) * 0.5;
	let all = 0;
	for (let i = 0; i < mono.length; i++) all += mono[i] * mono[i];
	const high = filter(filter(mono.slice(), 'hp', 3000), 'hp', 3000);
	let hi = 0;
	for (let i = 0; i < high.length; i++) hi += high[i] * high[i];
	return `>3k ${((100 * hi) / Math.max(all, 1e-12)).toFixed(1).padStart(4)}%`;
}

function wav(L, R) {
	const count = L.length;
	const buf = Buffer.alloc(44 + count * 4);
	buf.write('RIFF', 0);
	buf.writeUInt32LE(36 + count * 4, 4);
	buf.write('WAVEfmt ', 8);
	buf.writeUInt32LE(16, 16);
	buf.writeUInt16LE(1, 20);
	buf.writeUInt16LE(2, 22);
	buf.writeUInt32LE(SR, 24);
	buf.writeUInt32LE(SR * 4, 28);
	buf.writeUInt16LE(4, 32);
	buf.writeUInt16LE(16, 34);
	buf.write('data', 36);
	buf.writeUInt32LE(count * 4, 40);
	for (let i = 0; i < count; i++) {
		buf.writeInt16LE(Math.round(clamp(L[i], -1, 1) * 32767), 44 + i * 4);
		buf.writeInt16LE(Math.round(clamp(R[i], -1, 1) * 32767), 46 + i * 4);
	}
	return buf;
}

const FORMATS = ['ogg', 'm4a'];
const BLENDER =
	process.env.BLENDER || 'C:/Program Files (x86)/Steam/steamapps/common/Blender/blender.exe';

// writes one sprite, <base>.{ogg,m4a} + <base>.json
function writeSprite(here, outDir, base, rendered) {
	// lay sounds out like audiosprite: each starts on a whole second, at least a second after the last
	const sprite = {};
	let cursor = 0;
	for (const { name, loop, audio } of rendered) {
		const ms = (audio.L.length / SR) * 1000;
		sprite[name] = loop ? [cursor, ms, true] : [cursor, ms];
		cursor = (Math.ceil((cursor + ms) / 1000) + 1) * 1000;
	}
	const L = new Float32Array(len(cursor / 1000));
	const R = new Float32Array(L.length);
	for (const { name, audio } of rendered) {
		const o = Math.round((sprite[name][0] / 1000) * SR);
		L.set(audio.L, o);
		R.set(audio.R, o);
	}
	const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'bubble-trouble-sounds-'));
	const spriteWav = path.join(tmp, 'sprite.wav');
	fs.writeFileSync(spriteWav, wav(L, R));
	for (const ext of FORMATS) fs.rmSync(path.join(outDir, `${base}.${ext}`), { force: true });
	execFileSync(
		BLENDER,
		[
			'-b',
			'--factory-startup',
			'--python',
			path.join(here, 'sound-io.py'),
			'--',
			'encode',
			spriteWav,
			outDir,
			base,
		],
		{ stdio: ['ignore', 'ignore', 'inherit'] },
	);
	fs.rmSync(tmp, { recursive: true, force: true });
	for (const ext of FORMATS) {
		if (!fs.existsSync(path.join(outDir, `${base}.${ext}`)))
			throw new Error(`${base}.${ext} wasn't written`);
	}

	const names = Object.keys(sprite);
	const json = [
		'{',
		'\t"sprite": {',
		names
			.map(
				(name) =>
					`\t\t"${name}": [${sprite[name].map((v) => (typeof v === 'number' ? +v.toFixed(3) : v)).join(', ')}]`,
			)
			.join(',\n'),
		'\t},',
		'\t"src": [',
		FORMATS.map((ext) => `\t\t"./assets/audio/${base}.${ext}"`).join(',\n'),
		'\t],',
		'\t"config": {',
		names.map((name) => `\t\t"${name}": { "volume": 1 }`).join(',\n'),
		'\t}',
		'}',
		'',
	].join('\n');
	fs.writeFileSync(path.join(outDir, `${base}.json`), json);
	console.log(
		`${names.length} sounds, ${(cursor / 1000).toFixed(0)} s sprite -> ${FORMATS.map((ext) => `${base}.${ext}`).join(', ')}`,
	);
}

function main() {
	const here = path.dirname(fileURLToPath(import.meta.url));
	const outDir = path.resolve(here, '../static/assets/audio');
	const previewIndex = process.argv.indexOf('--preview');
	const previewDir = previewIndex > -1 ? path.resolve(process.argv[previewIndex + 1]) : undefined;
	if (previewDir) fs.mkdirSync(previewDir, { recursive: true });
	// --only <text>: renders just the sounds whose names hold it (to try a recipe), writes no sprite
	const onlyIndex = process.argv.indexOf('--only');
	const only = onlyIndex > -1 ? process.argv[onlyIndex + 1] : undefined;

	const renderAll = (table) => {
		const rendered = [];
		for (const name of Object.keys(table).sort()) {
			if (only && !name.includes(only)) continue;
			const { render, loop = false, level, peak = 0.6, sample } = table[name];
			let audio;
			if (sample) {
				audio = sampleAsIs(sample);
				console.log(
					`${name.padEnd(28)} ${(audio.L.length / SR).toFixed(2).padStart(6)}s  level ${loudness(audio).toFixed(1).padStart(6)} dB  peak ${peakOf(audio).toFixed(2)}  ${stats(audio)}  (as it is)`,
				);
			} else {
				seed(hash(name));
				// (a loop is kept whole: its end runs into its start)
				audio = loop ? render() : trimTail(render());
				const g = Math.min(Math.pow(10, (level - loudness(audio)) / 20), peak / peakOf(audio));
				for (const ch of [audio.L, audio.R]) for (let i = 0; i < ch.length; i++) ch[i] *= g;
				console.log(
					`${name.padEnd(28)} ${(audio.L.length / SR).toFixed(2).padStart(6)}s  level ${loudness(audio).toFixed(1).padStart(6)} dB  peak ${peakOf(audio).toFixed(2)}  ${stats(audio)}`,
				);
			}
			rendered.push({ name, loop, audio });
			if (previewDir) fs.writeFileSync(path.join(previewDir, `${name}.wav`), wav(audio.L, audio.R));
		}
		return rendered;
	};
	const effects = renderAll(SOUNDS);
	const music = renderAll(MUSIC);
	if (process.argv.includes('--dry') || only) return;

	console.log('');
	writeSprite(here, outDir, 'sounds', effects);
	writeSprite(here, outDir, 'music', music);
}

main();
