// @ts-nocheck (a plain Node script, not part of the game)
// Generates every sound effect of Mushroom Maniacs from code, under the names the game plays
// (src/game/sound.ts): some of them Snow Blind's exactly (apps/cold-snap/scripts/generate-sounds.mjs, the
// user, 2026-12-19: "rework the every sound to fit the game, take some sounds from snowblind like the symbols
// tumbling etc"), the rest the autumn forest's own. The music (since 2026-12-21): one ElevenLabs song,
// looped (MUSIC, SONG).
//
//   node scripts/generate-sounds.mjs                  (run from apps/new-game; pnpm sounds)
//   node scripts/generate-sounds.mjs --preview <dir>  (also writes each sound as <dir>/<name>.wav)
//   node scripts/generate-sounds.mjs --dry ...        (only renders: no sprite written)
//   node scripts/generate-sounds.mjs --only <text>    (renders only the names holding <text>)
//
// Writes static/assets/audio/sounds.{ogg,m4a} + sounds.json (the effects) and music.{ogg,m4a} + music.json
// (the music) (Ogg for most browsers, M4A for Safari).
// ffmpeg isn't installed, so the encoding is done by Blender's own FFmpeg (scripts/sound-io.py;
// BLENDER=<path to blender.exe> if it isn't the Steam one). Each sound is seeded by its name, so
// changing one recipe leaves the others as they were (and Snow Blind's recipes, seeded by the same names,
// render here as they do there).
//
// The symbols landing and tumbling in (since 2026-12-21): a mushroom cap's plop made with ElevenLabs
// (art-source/sounds/elevenlabs-mushroom-land.wav), as recorded, each reel's a hair apart. Each win (since
// the same day): an ElevenLabs marimba shimmer in A major. The FS symbols landing (the same day): an
// ElevenLabs magic acorn's bonk and bell, the bell a step higher for each. The WILD's spawn (the same day):
// an ElevenLabs poof of spores with a rising shimmer, dying away; its landing has no sound of its own (for
// a while that day an ElevenLabs mallet on a hollow log, then its reel's plop; then the user: "remove the
// wild drop sound").
// The FS symbols winning the bonus (the same day): an ElevenLabs marimba burst in A major.
// Snow Blind's, as they are: the UI's click and the spin's pop (art-source/sounds/snow-blind-btn-*.wav,
// since 2026-12-18) and the winners going (the user's pop, a step higher each tumble); till 2026-12-21 also
// the bonus won (the user's Sparkle Pop) and the WILD landing (what the frozen snowman's was there, the
// user's Hit Pop).
// The forest's own: an autumn wood, mushrooms and a smoking mushroom. Wood struck with a soft mallet (a
// marimba in A major: A B C# E F#, the big moments the A major chord), knocks on carved wood, dry leaves
// rustling, puffs of spores and soft low thumps.
// The user's taste in all the games (Snow Blind's lessons): everything dry (no reverb or echoes: "hollow"),
// no hums, drones or held notes ("i dont like those at all"), no needless dings, soft attacks, nothing
// shrill (little above 3 kHz), and no sound machine-gunned.

import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const SR = 44100;
const TAU = Math.PI * 2;

// ---------------------------------------------------------------------------------------------
// basics (Snow Blind's, Crystal Hollows' before it)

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
	// `pan` from -1 (left) to 1 (right), or [from, to] to move across over the sound. (`send`, the
	// reverb's, is Snow Blind's recipes' and ignored: everything is dry)
	add(src, t = 0, { gain = 1, pan = 0 } = {}) {
		const o = Math.max(0, Math.round(t * SR));
		this.ensure(o + src.length);
		this.end = Math.max(this.end, o + src.length);
		const [from, to] = Array.isArray(pan) ? pan : [pan, pan];
		let [gl, gr] = panGains(from, gain);
		for (let i = 0; i < src.length; i++) {
			if (from !== to && (i & 63) === 0) [gl, gr] = panGains(from + ((to - from) * i) / src.length, gain);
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
// the user's own sounds (art-source/sounds; copied from Snow Blind's, where they came from the user's
// downloads, 2026-12-04):
// - pop.wav: a short round pop at about 860 Hz, gone in a tenth of a second. The winners' going.
// - pop-win.wav ("Pop Win.wav"): a pop with a bright sparkly tail, 0.87 s, stereo. Each win, as it is.
// - hit-pop.wav ("Hit Pop.wav"): a pop with a low body and a bright airy tail, 0.58 s. The WILD landing.
// - sparkle-pop.wav ("Sparkle Pop 01.wav"): a bright sparkly pop, 1.27 s. The bonus won, its first second.
// - snow-blind-btn-general.wav, snow-blind-btn-spin.wav: Snow Blind's UI click and spin pop as its
//   generator renders them (2026-12-18), taken as they are.
// - elevenlabs-stone-land.wav (2026-12-21): made with ElevenLabs' Sound Effects v3 (eleven_text_to_sound_v3,
//   0.5 s asked, prompt influence 0.7) from "A single small flat stone tile dropping onto soft mossy forest
//   ground, one short muffled thud, no bounce, dry, close-up, no reverb": one clean hit, gone in a tenth of
//   a second (take a1 of 16; the wooden knocks bounced, the mushroom plops were nearly all bass). Its mp3
//   decoded by Blender to a 16-bit WAV. The symbols landing at first; kept to go back to.
// - elevenlabs-mushroom-land.wav (2026-12-21, the user's pick, take c2 of the same 16): "A plump mushroom
//   cap plopping down onto damp moss, one soft rubbery thump, no bounce, dry, close-up, no reverb", the
//   same settings. Nearly all below 120 Hz: a 25 ms boom, a little wobble after. The symbols landing,
//   as recorded (made denser for a while: densify, kept).
// - elevenlabs-win-chime.wav (2026-12-21, take a1 of 16, 0.8 s asked): "A single soft, warm magical shimmer
//   as glowing mushrooms light up, a gentle wooden marimba chime, one clean hit, cheerful, warm not bright,
//   dry, no reverb". A C major chord (C4 E4 G4), one soft swell over 80 ms, gone by 0.55 s. Each win.
// - elevenlabs-fs-bonk.wav (2026-12-21, take d2 of 16, 0.7 s asked): "A deep, warm, rounded bonk of a
//   magic acorn landing, cartoon-like, with a short soft bell tone, single hit, dry, no reverb". One bonk
//   and a bell at 575 Hz ringing out by 0.33 s. The FS symbols landing.
//   (Chosen by measurement: one attack, warm, not shrill. Of the rest the two-note chimes and the wooden
//   tokens had two hits or bounced, the plump mushroom's thumps were all sub-bass.)
// - elevenlabs-wild-spawn.wav (2026-12-21, take spawn-a4 of 16, 1.0 s asked): "A soft magical poof of
//   mushroom spores, then a quick springy sprouting sound as a mushroom grows out of the ground, whimsical,
//   warm, dry, no reverb". One poof, its peak 40 ms in, gone by 0.32 s. The WILD spawning, at its poof.
// - elevenlabs-wild-land.wav (2026-12-21, take wland-c2 of 16, 0.7 s asked): "A single wooden mallet strike
//   on a thick hollow log with a soft warm magical shimmer, one impact, no bounce, dry, no reverb". One
//   strike at once, ringing out at D3 by 0.24 s. The WILD landing.
//   (Chosen by measurement again. The cartoon pop-ups popped 2-4 times; the rising shimmers peaked late
//   and bright; the other logs, c1/c3/c4, were as clean.)
// - elevenlabs-spawn-shimmer.wav (2026-12-21, take spawn-b4 of the same 16): "A whimsical magical
//   appearance, a soft puff of smoke and a short warm rising shimmer, cartoon, gentle, dry, no reverb". A
//   shimmer rising in C major, peaking 165 ms in. Under the spawn's poof (SPAWN_WITH).
// - elevenlabs-fs-hit.wav (2026-12-21, take fsh-a1 of 16, 1.4 s asked): "A magical bonus activation, a warm
//   burst of a wooden marimba chord with a soft sparkle, triumphant but gentle, one hit ringing out, dry, no
//   reverb". At once a C4, blooming up through E4 G4 C5 in 0.2 s, smooth (no roll), gone by 0.9 s. The FS
//   symbols winning the bonus. (The rune bells and most jelly wobbles were bright, 15-49% above 3 kHz.)
// - elevenlabs-spin-pop.wav (2026-12-21, take spin-c1 of 16, 0.6 s asked): "A single soft rubbery mushroom
//   cap pop, a short bouncy cartoon boop rising in pitch, round and warm, dry, no reverb". One boop at B5
//   (976-1004 Hz, it doesn't rise), gone in 40 ms. The spin starting (SPIN_POP). (Chosen by measurement:
//   the wooden taps with a whoosh were all rumble, 94-99% below 250 Hz; the leaf swishes hiss, 14-80% above
//   3 kHz; the marimba flicks rolled, 4-13 hits. The other pops, c2-c4, were as clean, c4 a little sharp.)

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
			format = { tag: raw.readUInt16LE(pos + 8), channels: raw.readUInt16LE(pos + 10), rate: raw.readUInt32LE(pos + 12), bits: raw.readUInt16LE(pos + 22) };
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

// a file taken exactly as it is (not trimmed or levelled again: Snow Blind's UI sounds, already its
// level). (wav() writes x 32767: read back exactly)
const sampleAsIs = (name) => {
	const [L, R = L] = readWav(name);
	const k = 32768 / 32767;
	return { L: L.map((v) => v * k), R: R.map((v) => v * k) };
};

// playback rates: below 1 slower, so deeper (and a little longer), as a tape slowed down. hit: the
// winners going, from `from` bending up to `to` within `bend` seconds of the pop (Snow Blind's)
const POP = { hit: { from: 0.5, to: 0.58, bend: 0.03 } };

let popCache;
// the pop as mono samples, from just before it starts (the file has 0.12 s of near silence first) to
// 0.3 s on (after that it is only the recording's hiss)
const popSample = () => {
	if (popCache) return popCache;
	const channels = readWav('pop.wav');
	const mono = new Float32Array(channels[0].length);
	let peak = 0;
	for (let i = 0; i < mono.length; i++) {
		for (const ch of channels) mono[i] += ch[i] / channels.length;
		peak = Math.max(peak, Math.abs(mono[i]));
	}
	const start = Math.max(0, mono.findIndex((v) => Math.abs(v) > peak * 0.02) - len(0.002));
	const pop = mono.slice(start, start + len(0.3));
	for (let i = 0, k = len(0.002); i < k; i++) pop[i] *= i / k;
	popCache = fadeEnd(norm(pop), 0.05);
	return popCache;
};

// the pop played at `rate`, bending to `to` within `bend` seconds of the pop if given
const popAt = (rate, to = rate, bend = POP.hit.bend) => {
	const src = popSample();
	const out = [];
	for (let p = 0; p < src.length - 1; ) {
		const k = Math.floor(p);
		const f = p - k;
		out.push(src[k] * (1 - f) + src[k + 1] * f);
		p += to + (rate - to) * Math.exp(-p / (bend * SR));
	}
	return Float32Array.from(out);
};

// one of the user's own sounds as it is (only levelled, by main: no filtering, so its sparkle stays),
// from a millisecond before it starts; cut to its first `seconds` if given (fading out over the last
// tenth of a second)
const asIs = (name, seconds) => {
	const [L, R = L] = readWav(name);
	let peak = 0;
	for (let i = 0; i < L.length; i++) peak = Math.max(peak, Math.abs(L[i]), Math.abs(R[i]));
	const onset = L.findIndex((v, i) => Math.max(Math.abs(v), Math.abs(R[i])) > peak * 0.02);
	const start = Math.max(0, onset - len(0.001));
	const end = seconds ? start + len(seconds) : L.length;
	const out = { L: L.slice(start, end), R: R.slice(start, end) };
	if (start > 0) for (const ch of [out.L, out.R]) for (let i = 0, k = len(0.001); i < k; i++) ch[i] *= i / k;
	const fade = seconds ? 0.1 : 0.02;
	return { L: fadeEnd(out.L, fade), R: fadeEnd(out.R, fade) };
};

// ---------------------------------------------------------------------------------------------
// the forest's voices

// a plain, soft, low thump (the user's taste in all the games), falling from f0 to f1
const thump = (decay = 0.3, f0 = 100, f1 = 44) => norm(sweep(decay, f0, f1, 0.035));

// a little puff of spores (or of the forest floor's dust): soft and muffled (dark: no hiss)
const puff = (dur = 0.25) =>
	norm(env(filter(filter(noise(dur), 'lp', 650), 'lp', 650), (t) => smooth(0, 0.012, t) * ex(t, dur * 0.6)));

// a knock on carved wood: a short "tok", the block's two higher modes gone almost at once, and the
// touch of the mallet. pitch 1: about 620 Hz
const woodKnock = (pitch = 1, { decay = 0.07 } = {}) => {
	const hit = new Float32Array(len(decay + 0.02));
	mixIn(hit, filter(env(noise(0.004), (t) => ex(t, 0.002)), 'lp', 3000), 0);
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
	const out = partials(mtof(m), dur, [
		[1, 1, dur * 0.9],
		[3.93, 0.3, dur * 0.18],
		[9.2, 0.06, dur * 0.06],
	], { attack: 0.0015 });
	mixIn(out, norm(filter(env(noise(0.006), (t) => ex(t, 0.002)), 'lp', 2200)), 0, 0.08);
	return norm(filter(out, 'lp', 4200));
};

// one crackle of a dry leaf: a tiny burst of noise round `centre` Hz
const leafCrackle = (centre) =>
	norm(
		filter(
			filter(env(noise(0.03), (t) => smooth(0, 0.0015, t) * ex(t, rr(0.008, 0.02))), 'bp', centre * rr(0.8, 1.25), 1.1),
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
// Snow Blind's, as they are (the same recipes under the same names, so the same sounds)

// A reel's symbols landing, and each reel's first symbol tumbling in (TumbleBoard): a soft, muffled
// landing, a low body and a short pat, no pitch to it, each reel's a hair apart so five in a row don't
// sound machine-made, from the left to the right of the board (the user, 2026-12-20: "bring back the old
// sounds", after a day of a synthesized bubble pop here; since 2026-12-21 not played: LAND below)
const REEL_PITCH = [1.04, 0.97, 1.02, 0.95, 1.0];
const pat = (pitch = 1) =>
	norm(
		env(filter(filter(noise(0.08), 'bp', 620 * pitch, 0.7), 'lp', 1500), (t) => smooth(0, 0.003, t) * ex(t, 0.05)),
	);
const reelStop = (k) => () =>
	dry(
		(mx) => {
			const pitch = REEL_PITCH[k - 1];
			const pan = -0.32 + 0.16 * (k - 1);
			mx.add(norm(sweep(0.12, 130 * pitch, 64 * pitch, 0.018)), 0, { gain: 0.55, pan });
			mx.add(pat(pitch), 0.002, { gain: 1, pan });
		},
		{ top: 2400 },
	);

// Since 2026-12-21 (the user: "make a sound when a symbol hits the board", with ElevenLabs) the landing
// is one of ElevenLabs' takes: in mono, made denser if `dense` is given (densify), each reel's a hair
// higher or lower (REEL_PITCH, played faster or slower) and placed left to right as reelStop's.
// - first the stone tile on moss: { file: 'elevenlabs-stone-land.wav' }
// - then (the user: "use c2 but make it more dense") the mushroom cap's plop, made denser; and then,
//   the same day, as recorded
// LAND = null brings back reelStop, the pat above.
const LAND = {
	file: 'elevenlabs-mushroom-land.wav',
	// as recorded (the user, after hearing it made denser: "use the original c2"). Previewed 2026-12-21:
	// light 2/2/0.2, medium 3/3/0.3, strong 5/5/0.45 (in for a while), extra 8/6/0.6 and 0.08 s, as
	// { drive, squash, body, length: 0.075 }; their 250-1000 Hz share, what small speakers play, 7% as
	// recorded, 16% strong, 20% extra
	dense: null,
};

// a sound made denser, fuller and more solid. The mushroom's plop as recorded is nearly all below 120 Hz:
// one 25 ms boom, then a little wobble. Here:
// - drive: warmed by a soft clip (tanh), which gives it its own overtones (120-500 Hz), so it is fuller
//   and heard on small speakers too
// - squash: its body held up against its hit (a fast compressor, this ratio, above a quarter of its peak)
// - body: its 300 Hz band added once more (a little low-mid body)
// - length: gone by then (seconds), fading over its last half (no wobble after the boom)
const densify = (src, { drive, squash, body, length }) => {
	const x = norm(src.slice());
	const th = Math.tanh(drive);
	for (let i = 0; i < x.length; i++) x[i] = Math.tanh(drive * x[i]) / th;
	const attack = Math.exp(-1 / (0.001 * SR));
	const rel = Math.exp(-1 / (0.03 * SR));
	let e = 0;
	for (let i = 0; i < x.length; i++) {
		const v = Math.abs(x[i]);
		e = v > e ? attack * e + (1 - attack) * v : rel * e + (1 - rel) * v;
		if (e > 0.25) x[i] *= Math.pow(e / 0.25, 1 / squash - 1);
	}
	mixIn(x, norm(filter(x.slice(), 'bp', 300, 0.8)), 0, body);
	const out = x.slice(0, len(length));
	const k0 = len(length * 0.5);
	for (let i = k0; i < out.length; i++) out[i] *= 0.5 + 0.5 * Math.cos((Math.PI * (i - k0)) / (out.length - k0));
	return norm(out);
};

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

const landing = (k) => () =>
	dry((mx) => {
		const { L, R } = asIs(LAND.file);
		let mono = L.map((v, i) => (v + R[i]) / 2);
		if (LAND.dense) mono = densify(mono, LAND.dense);
		mx.add(atRate(mono, REEL_PITCH[k - 1]), 0, { pan: -0.32 + 0.16 * (k - 1) });
	});

// The winners going (as they burst): the user's pop, deeper and bending up as it goes, like a bubble
// bursting (POP.hit: ~440 Hz bending to ~510); sfx_symbols_vanish_k: the k-th hit in a row of one spin
// (its tumbles' chain, 5 and on the same), a whole tone higher each time, so a chain of tumbles climbs
const VANISH_STEP = 2 ** (2 / 12);
const symbolsVanish = (k) => () =>
	dry(
		(mx) => {
			const up = VANISH_STEP ** (k - 1);
			mx.add(popAt(POP.hit.from * up, POP.hit.to * up), 0, { gain: 1 });
		},
		{ top: 7500 },
	);

// A win (each win of a hit, as it's shown): the user's Pop Win, as it is (till 2026-12-21: "a rattle
// sound and its bad", 12-20; WIN_CHIME = null brings it back)
const winSmall = () => asIs('pop-win.wav');

// Since 2026-12-21 (the user: "make a sound for the winning symbols ... with elevenlabs"): ElevenLabs'
// marimba shimmer (elevenlabs-win-chime.wav), one soft swell and a smooth fade; made as a C major chord,
// played `semitones` lower (slower) so it is the game's A major
const WIN_CHIME = { file: 'elevenlabs-win-chime.wav', semitones: -3 };
const winChime = () => stereoAt(asIs(WIN_CHIME.file), 2 ** (WIN_CHIME.semitones / 12));

// The FS symbols winning the bonus (and more free spins): the first second of the user's Sparkle Pop
// (till 2026-12-21: FS_HIT below)
const bonusWon = () => asIs('sparkle-pop.wav', 1);

// Since 2026-12-21 (the user: "make a sound when the fs symbol hit/activate"), as the FS symbols' letters
// burst out: ElevenLabs' marimba burst (elevenlabs-fs-hit.wav), a C major chord blooming upwards (C4, then
// E4 G4 C5) with a soft sparkle, played 3 semitones lower: A major, the key the FS symbols' bells climb in
// as they land (FS_DROP). FS_HIT = null brings back the Sparkle Pop.
const FS_HIT = { file: 'elevenlabs-fs-hit.wav', semitones: -3 };
const fsHit = () => stereoAt(asIs(FS_HIT.file), 2 ** (FS_HIT.semitones / 12));

// The spin starting (Board, as the old set falls out; base game only): Snow Blind's spin pop (the user's pop
// bending up), as it is, till 2026-12-21. Since then (the user: "can u do the spin sound") ElevenLabs'
// rubbery mushroom cap pop (elevenlabs-spin-pop.wav), one round boop at B5, as it is, aimed at Snow
// Blind's loudness (level -24.2) but held by its peak (0.85; it is all attack): ~-26.4 dB. SPIN_POP = null
// brings back Snow Blind's.
const SPIN_POP = 'elevenlabs-spin-pop.wav';

// The WILD landing (on the reels and tumbling in): the user's Hit Pop, as it is (Snow Blind's frozen
// snowman landing; till 2026-12-21, WILD_LAND below)
const wildLand = () => asIs('hit-pop.wav');

// Since 2026-12-21 (the user: "now new sound when a wild spawn and drops"): ElevenLabs' mallet on a hollow
// log with a soft shimmer (elevenlabs-wild-land.wav), one strike ringing out at D3 (in A major as made, so
// as it is). WILD_LAND = null brings back the Hit Pop. Since later on 2026-12-21 neither is played: the
// WILD has no landing sound of its own (the user: "remove the wild drop sound"; sfx_wild_land is left out
// of SOUNDS).
const WILD_LAND = 'elevenlabs-wild-land.wav';
const wildLandLog = () => asIs(WILD_LAND);

// ---------------------------------------------------------------------------------------------
// the forest's own

// The k-th FS symbol landing this spin: it drops onto the forest floor (a soft low thud and a pat, as the
// reels' but heavier) with a knock on wood and a marimba note a step higher each time (A C# E F# A), its
// octave below it; struck and gone, nothing ringing on (since 2026-12-21 not played: FS_DROP below)
const SCATTER_NOTES = notes('A4 C#5 E5 F#5 A5');
const scatterStop = (k) => () =>
	dry(
		(mx) => {
			const m = SCATTER_NOTES[k - 1];
			mx.add(norm(sweep(0.16, 120, 55, 0.02)), 0, { gain: 0.5 });
			mx.add(pat(0.9), 0.002, { gain: 0.55 });
			mx.add(woodKnock(0.85), 0, { gain: 0.3 });
			mx.add(marimba(m, 0.55), 0.008, { gain: 0.75 });
			mx.add(marimba(m - 12, 0.45), 0.008, { gain: 0.3 });
		},
		{ top: 4400, seconds: 1 },
	);

// Since 2026-12-21 (the user: "make a ... fs drop sound with elevenlabs") the k-th FS symbol landing is
// ElevenLabs' magic acorn (elevenlabs-fs-bonk.wav): a warm bonk and a soft bell (its bell at `bell` Hz as
// made), played faster or slower so the bell climbs the A major pentatonic, A B C# E F# (smaller steps than
// scatterStop's, so the take is never far off its own speed: 0.77-1.29). FS_DROP = null brings back
// scatterStop.
const FS_DROP = { file: 'elevenlabs-fs-bonk.wav', bell: 575 };
const FS_DROP_NOTES = notes('A4 B4 C#5 E5 F#5');
const fsDrop = (k) => () => stereoAt(asIs(FS_DROP.file), mtof(FS_DROP_NOTES[k - 1]) / FS_DROP.bell);

// A hit's new WILD sprouting in one of its winners' cells (TumbleBoard, its spawn): a puff of spores, a
// soft low "fwump" and a breath of air rising under it; no pop (the winners' going is one) (since
// 2026-12-21 not played: SPAWN_POOF below)
const wildSpawn = () =>
	dry(
		(mx) => {
			mx.add(puff(0.32), 0, { gain: 0.7 });
			mx.add(norm(sweep(0.14, 150, 80, 0.02)), 0, { gain: 0.35 });
			const breath = env(noise(0.3), (t) => smooth(0, 0.05, t) * ex(t, 0.25));
			filter(breath, 'bp', (t) => 500 + 1000 * smooth(0, 0.25, t), 1.2);
			mx.add(norm(breath), 0.01, { gain: 0.25 });
		},
		{ top: 2600, seconds: 0.6 },
	);

// Since 2026-12-21 (the user: "now new sound when a wild spawn and drops"): ElevenLabs' magical poof of
// mushroom spores (elevenlabs-wild-spawn.wav). SPAWN_POOF = null brings back wildSpawn above.
// Then (the user: "the spawn sound could use something else") something with it, SPAWN_WITH, the WILD
// growing out of the poof:
// - 'shimmer': ElevenLabs' rising magical shimmer (elevenlabs-spawn-shimmer.wav; made in C major, played 3
//   semitones lower: A major), from 30 ms on, carrying on for half a second as the poof fades
// - 'sprout': a soft rising "bwoop" just after the poof, a sine (and its octave, softer) gliding up from A3
//   to E5 in 0.28 s, the WILD springing up
// - 'fwump': the synthesized spore puff and low fwump (wildSpawn, the sound before) under it, for body
// - null: the poof alone
const SPAWN_POOF = 'elevenlabs-wild-spawn.wav';
const SPAWN_WITH = 'shimmer';
// Then (the user: "rework the wild spawn sound so its shorter so cut the end of the sound i dont like it")
// cut short: the shimmer rang on to 0.75 s before. It was cut at 0.3 s (its last 80 ms fading out), but
// that cut the shimmer off as it swelled (the user: "make the wild spawn end smooth it just stops there"),
// so instead it dies away (SPAWN_TAIL): untouched till `from` s (the poof and its fall, the shimmer
// starting), then half as loud every `halfLife` s, smoothly (as a struck thing rings out), gone by `end` s
// (its last 40 ms fading to nothing): the shimmer's swell never comes, it is ~20 dB down by 0.3 s.
// null: not cut
const SPAWN_TAIL = { from: 0.14, halfLife: 0.055, end: 0.45 };

// a stereo sound ({ L, R }) added to a Mix at `t`, each side to its own
const addStereo = (mx, { L, R }, t = 0, gain = 1) => {
	mx.add(L, t, { pan: -1, gain: gain / Math.SQRT2 });
	mx.add(R, t, { pan: 1, gain: gain / Math.SQRT2 });
};

const sprout = (dur = 0.35) => {
	const f0 = mtof(n('A3'));
	const f1 = mtof(n('E5'));
	const out = new Float32Array(len(dur));
	let ph = 0;
	for (let i = 0; i < out.length; i++) {
		const t = i / SR;
		ph += (f0 * Math.pow(f1 / f0, smooth(0, dur * 0.8, t))) / SR;
		const amp = smooth(0, 0.05, t) * (1 - smooth(dur * 0.45, dur, t));
		out[i] = (Math.sin(TAU * ph) + 0.25 * Math.sin(2 * TAU * ph)) * amp;
	}
	return norm(filter(out, 'lp', 2500));
};

const wildSpawnPoof = () => {
	const mx = new Mix(1.5);
	addStereo(mx, asIs(SPAWN_POOF));
	if (SPAWN_WITH === 'shimmer') addStereo(mx, stereoAt(asIs('elevenlabs-spawn-shimmer.wav'), 2 ** (-3 / 12)), 0.03, 1.1);
	if (SPAWN_WITH === 'sprout') mx.add(sprout(), 0.05, { gain: 0.3 });
	if (SPAWN_WITH === 'fwump') {
		const { L, R } = wildSpawn();
		addStereo(mx, { L: norm(L), R: norm(R) }, 0, 0.6);
	}
	const { L, R } = mx.render();
	if (!SPAWN_TAIL) return { L, R };
	const { from, halfLife, end } = SPAWN_TAIL;
	const ringOut = (buf) => {
		const out = buf.slice(0, Math.min(buf.length, len(end)));
		for (let i = len(from); i < out.length; i++) out[i] *= Math.pow(0.5, (i / SR - from) / halfLife);
		return fadeEnd(out, 0.04);
	};
	return { L: ringOut(L), R: ringOut(R) };
};

// The multiplier in the frame's sign doubling (the next one sliding in, GlobalMultiplier): two knocks on
// the carved sign, a fourth apart going up ("tok-TOK"), and a soft low touch under the second
const multiplierUp = () =>
	dry(
		(mx) => {
			mx.add(woodKnock(0.8), 0, { gain: 0.7, pan: -0.1 });
			mx.add(woodKnock(0.8 * 1.335), 0.085, { gain: 0.9, pan: 0.1 });
			mx.add(norm(sweep(0.12, 140, 70, 0.02)), 0.085, { gain: 0.3 });
		},
		{ top: 4000, seconds: 0.6 },
	);

// A FEATURE SPIN's multiplier counting up (the sign's roll, a doubling ~0.1 s apart): one small, quiet
// knock each
const multiplierTick = () =>
	dry(
		(mx) => {
			mx.add(woodKnock(1.1, { decay: 0.04 }), 0, { gain: 1 });
		},
		{ top: 4000, seconds: 0.2 },
	);

// A win and its multiplier merging into what it pays (HitWin): a soft thump with a knock on wood, and A
// and E struck on the marimba a moment apart
const winMerge = () =>
	dry(
		(mx) => {
			mx.add(thump(0.35, 110, 50), 0, { gain: 0.5 });
			mx.add(woodKnock(0.7), 0, { gain: 0.45 });
			notes('A4 E5').forEach((m, k) => mx.add(marimba(m, 0.6), 0.01 + k * 0.03, { gain: 0.5, pan: -0.15 + 0.3 * k }));
		},
		{ top: 4400, seconds: 1 },
	);

// Into the free spins (as the screen dips to them, Transition): a gust through the wood carrying leaves,
// sweeping left to right, dark and dry (no roar, nothing shrill), the leaves crackling in it
const leafGust = () =>
	dry(
		(mx) => {
			const rise = 0.35;
			const fall = 0.55;
			const dur = rise + fall;
			const shape = (t) => (t < rise ? smooth(0, rise, t) : ex(t - rise, fall));
			const centre = (t) => (t < rise ? 320 + 580 * smooth(0, rise, t) : 900 - 450 * smooth(0, fall, t - rise));
			for (const [side, lean] of [[-0.25, 0], [0.25, 0.04]]) {
				const whoosh = env(noise(dur + 0.1), shape);
				filter(whoosh, 'bp', (t) => centre(t) * (1 + lean), 0.8);
				filter(whoosh, 'lp', 2400);
				mx.add(norm(whoosh), 0, { gain: 0.7, pan: [-0.7 + side, 0.6 + side] });
			}
			for (let k = 0; k < 16; k++) {
				const t = rr(0.05, dur * 0.85);
				mx.add(leafCrackle(rr(1000, 1800)), t, { gain: 0.35 * shape(t) * rr(0.5, 1), pan: -0.7 + 1.3 * (t / dur) });
			}
		},
		{ top: 3600, seconds: 1.2 },
	);

// The free spins intro (its sign up): two soft thumps, leaves rustling off the second; no dings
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

// ---------------------------------------------------------------------------------------------
// the wins' presentation (Snow Blind's win screens' timing, the wood's voices; 2026-12-18). Short and
// struck, all of it: no hums, drones or held notes

// A win counting up (winSounds' startWinTicks): a little wooden tick, soft and dry, five of them a step
// apart; a big win's step up as it climbs, two by turns, so it is never one sound machine-gunned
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

// A big win climbing a level (BIG, SUPER, MEGA, EPIC, MAX: its name slamming in, BigWin): a soft thump, a
// rustle of leaves and a quick strum up a chord on the marimba over the same an octave down, a chord higher
// each level (A, D, E, F#m, A)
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

// A big win's (or the bonus total's) count done, the amount kicking: a deeper thump with a rustle of
// leaves, the A major chord struck low to high on the marimba and a run up it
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

// ---------------------------------------------------------------------------------------------
// the music

// The song (2026-12-21, the user: "can you make the song now, something chill catchy nothing too crazy"):
// made with ElevenLabs' music model (eleven_music_v2_5, instrumental, 90 s asked, take 1 of 2:
// art-source/sounds/elevenlabs-song.wav, its mp3 decoded by Blender) from "Chill, catchy lo-fi
// instrumental for a cozy autumn forest game: a playful, memorable marimba melody over warm Rhodes chords,
// a round upright bass and a laid-back brushed drum groove at 85 BPM in A major. Steady, relaxed energy all
// the way through with a gentle variation in the middle, no build-ups, no big ending; clean warm close mix
// with no pads, no drones, no vinyl crackle and no vocals." It came out at 85.00 BPM in E major (A major's
// neighbour: all but one note shared), 57% of it 250 Hz-1 kHz (the tune and chords), 0.1% above 3 kHz,
// fading out over its last 4 s. (Take 2 was 67% below 100 Hz: it would have buried the landing's plop.)
// Looped (scratchpad loop-find.py / loop-make.py): 24 bars (three 8-bar phrases, so the tune comes back
// where it was in its phrase) from `from` to `to` (samples at 44.1 kHz), the pair of beats whose
// surroundings sound most alike (closer than one bar to the next usually is), `to` moved 9 ms to line the
// waveforms up; its last `crossfade` s blended (equal power: the two sides are only half alike) into what
// came before `from`, so the wrap carries on as the song did there (loudness around it within 1-2 dB of
// the song's, no click). 67.77 s.
// Then (the user: "i dont like the one instrument used in this, it would be perfect if the zylophone type
// of sound or whatever every 750ms or so could be removed") the wooden tock on every beat taken off:
// art-source/song-detock.py makes elevenlabs-song-detocked.wav from elevenlabs-song.wav (same timing, so
// the same loop points). 'elevenlabs-song.wav' brings the tock back.
//
// SONGS.dusk, the one played (2026-12-21, the user about the marimba song: "i feel like this is too
// cartoonish and friendly try something else"): ElevenLabs again (eleven_music_v2_5, instrumental, 90 s, one
// take; art-source/sounds/elevenlabs-song-dusk.wav) from "Moody, laid-back lo-fi hip hop instrumental for an
// autumn forest at dusk: dusty boom-bap drums with a soft snare at 85 BPM, a warm round bass line, jazzy
// minor-seventh Rhodes chords and a catchy, understated clean electric guitar melody with a touch of
// tremolo, in F sharp minor. Hazy, smoky, a little mysterious and grown-up, never cute or playful. Starts
// straight into the groove, steady energy the whole way with a gentle variation in the middle, no build-ups
// and no big ending. Clean close mix: no mallet instruments (no marimba, xylophone or glockenspiel), no
// woodblocks, no bells, no pads, no drones, no vinyl crackle, no vocals." It came out at 85.00 BPM in F
// minor (its bass rocking between F and G flat), full from its first beat, fading over its last 4 s, nothing
// ringing on the beats (no tock). Looped as above: 24 bars, 9.85 -> 77.62 s, `to` moved 5 ms (loudness
// across the wrap within 1 dB of the song's). Then played a semitone higher (`semitones`, so ~6% faster:
// ~90 BPM, 63.97 s), F sharp minor: A major's own minor, so the effects' A B C# E F# (the win chime, the FS
// symbols' climb) are all notes of the song. (The other take, a trip-hop one "for a mushroom forest at
// night", came out 90% under 250 Hz: it would have buried the landing; scratchpad only.)
const SONGS = {
	marimba: { file: 'elevenlabs-song-detocked.wav', from: 683682, to: 3672479, crossfade: 0.4, semitones: 0 },
	dusk: { file: 'elevenlabs-song-dusk.wav', from: 434385, to: 3423029, crossfade: 0.4, semitones: 1 },
};
const SONG = SONGS.dusk;
const songLoop = ({ file, from, to, crossfade, semitones }) => {
	const [L, R = L] = readWav(file);
	const n = len(crossfade);
	const loop = (ch) => {
		const out = ch.slice(from, to);
		for (let i = 0; i < n; i++) {
			const k = i / n;
			out[out.length - n + i] = ch[to - n + i] * Math.cos((k * Math.PI) / 2) + ch[from - n + i] * Math.sin((k * Math.PI) / 2);
		}
		return out;
	};
	const looped = { L: loop(L), R: loop(R) };
	return semitones ? stereoAt(looped, 2 ** (semitones / 12)) : looped;
};

// ---------------------------------------------------------------------------------------------
// sprite

// The music, in a sprite of its own (music.*: assets' `music`, loaded after the effects so they're ready
// first; Cold Snap's way). One song (the user, 2026-12-21: "can you make the song now, something chill
// catchy nothing too crazy"), played all the time: the base game, the free spins and under the big wins
// (the silent placeholders bgm_freespin and bgm_winlevel_* are gone, so the music never stops for them).
// level -27 with the tock: its average (-31 dB RMS) as Cold Snap's bgm_main's (it is mastered loud and
// dense: its loudest 400 ms only ~4 dB over its average, Cold Snap's ~6). Without the tock -27.8: the same
// gain as before (the rest of the song, the bass and the kick, as loud as it was; only the tock gone, so
// ~3 dB quieter on average), not made up for (the bass would have come up over the landing's plop).
// The dusk song at -29: more bass and less middle than the marimba one, so at the marimba one's average its
// bass would have been 3.5 dB louder over the landing's plop; at -29 its low end (under 250 Hz) is within
// 1 dB of the marimba song's and its average ~1 dB under it (-32 dB RMS)
const MUSIC = {
	bgm_main: { level: SONG === SONGS.dusk ? -29 : -27.8, peak: 0.95, loop: true, render: () => songLoop(SONG) },
};

// level: loudest 400 ms RMS to aim for (dBFS); peak: ceiling. Snow Blind's levels for its sounds; the
// forest's alike. { sample }: a file as it is
const SOUNDS = {
	sfx_btn_general: { sample: 'snow-blind-btn-general.wav' },
	sfx_btn_spin: SPIN_POP
		? { level: -24.2, peak: 0.85, render: () => asIs(SPIN_POP) }
		: { sample: 'snow-blind-btn-spin.wav' },
	sfx_winlevel_small: { level: -21, peak: 0.85, render: WIN_CHIME ? winChime : winSmall },
	sfx_scatter_win_v2: { level: -21, render: FS_HIT ? fsHit : bonusWon },
	// (sfx_wild_land: not played since 2026-12-21, the WILD has no landing sound of its own: the user,
	// "remove the wild drop sound"; WILD_LAND above)
	// sfx_wild_land: { level: -22, peak: 0.85, render: WILD_LAND ? wildLandLog : wildLand },

	// (-27.3 since it dies away early (SPAWN_TAIL), so its poof is as loud as at -25 before: peak 0.28)
	sfx_wild_spawn: { level: -27.3, render: SPAWN_POOF ? wildSpawnPoof : wildSpawn },
	sfx_multiplier_up: { level: -24, peak: 0.75, render: multiplierUp },
	// (quiet: they come ten a second)
	sfx_multiplier_update: { level: -31, peak: 0.65, render: multiplierTick },
	sfx_win_merge: { level: -21, peak: 0.7, render: winMerge },
	sfx_superfreespin: { level: -26, render: leafGust },
	// (thumps: a thump alone louder than -25 booms)
	jng_intro_fs: { level: -25, render: jingle },
	sfx_youwon_panel: { level: -25, render: youWon },
	sfx_winlevel_end: { level: -18, peak: 0.85, render: winEnd },
};
for (let k = 1; k <= 5; k++) {
	SOUNDS[`sfx_reel_stop_${k}`] = { level: -27, peak: 0.8, render: LAND ? landing(k) : reelStop(k) };
	SOUNDS[`sfx_symbols_vanish_${k}`] = { level: -22 + 0.3 * (k - 1), peak: 0.85, render: symbolsVanish(k) };
	SOUNDS[`sfx_scatter_stop_${k}`] = { level: -21 + 0.5 * (k - 1), peak: 0.85, render: FS_DROP ? fsDrop(k) : scatterStop(k) };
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

// writes one sprite, <base>.{ogg,m4a} + <base>.json (sounds: the effects; music: the music)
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
	const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'new-game-sounds-'));
	const spriteWav = path.join(tmp, 'sprite.wav');
	fs.writeFileSync(spriteWav, wav(L, R));
	for (const ext of FORMATS) fs.rmSync(path.join(outDir, `${base}.${ext}`), { force: true });
	execFileSync(
		BLENDER,
		['-b', '--factory-startup', '--python', path.join(here, 'sound-io.py'), '--', 'encode', spriteWav, outDir, base],
		{ stdio: ['ignore', 'ignore', 'inherit'] },
	);
	fs.rmSync(tmp, { recursive: true, force: true });
	for (const ext of FORMATS) {
		if (!fs.existsSync(path.join(outDir, `${base}.${ext}`))) throw new Error(`${base}.${ext} wasn't written`);
	}

	const names = Object.keys(sprite);
	const json = [
		'{',
		'\t"sprite": {',
		names
			.map((name) => `\t\t"${name}": [${sprite[name].map((v) => (typeof v === 'number' ? +v.toFixed(3) : v)).join(', ')}]`)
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
	console.log(`${names.length} sounds, ${(cursor / 1000).toFixed(0)} s sprite -> ${FORMATS.map((ext) => `${base}.${ext}`).join(', ')}`);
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
				console.log(`${name.padEnd(28)} ${(audio.L.length / SR).toFixed(2).padStart(6)}s  level ${loudness(audio).toFixed(1).padStart(6)} dB  peak ${peakOf(audio).toFixed(2)}  ${stats(audio)}  (as it is)`);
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
