// @ts-nocheck (a plain Node script, not part of the game)
// Generates every sound effect and the music of Snow Blind from code (all but the user's own sounds in
// art-source/sounds: the symbols' pop, pitched here, the win's Pop Win, the frozen snowman's Hit Pop and
// the bonus's Sparkle Pop), under the names the game plays (src/game/sound.ts). The music (see "the
// music" below: bgm_main and bgm_freespin, 2026-12-05; bgm_bigwin, 2026-12-10) is a sprite of its
// own.
//
//   node scripts/generate-sounds.mjs                  (run from apps/cold-snap; pnpm sounds)
//   node scripts/generate-sounds.mjs --preview <dir>  (also writes each sound as <dir>/<name>.wav)
//   node scripts/generate-sounds.mjs --dry ...        (only renders: no sprite written)
//   node scripts/generate-sounds.mjs --only <text>    (renders only the names holding <text>)
//
// Writes static/assets/audio/sounds.{ogg,m4a} + sounds.json (the effects) and music.{ogg,m4a} + music.json
// (Ogg for most browsers, M4A for Safari).
// ffmpeg isn't installed, so the encoding is done by Blender's own FFmpeg (scripts/sound-io.py;
// BLENDER=<path to blender.exe> if it isn't the Steam one). Each sound is seeded by its name, so
// changing one recipe leaves the others as they were.
//
// The game is a snowy mountain top in a deep freeze: ice, snow, frost and a snowman. Its effects are ice
// and crystal: blocks of ice set down, chips of it ticking, crystals ringing in A major pentatonic
// (A B C# E F#; the big moments are the A major chord) and soft low thumps; no hums or drones at all
// (the user, 2026-12-04: "remove humming during reel anticipation and before you get the bonus and after
// u get it i dont like those at all"), so the anticipation has no sound. The order follows the user's
// reference video as a model, not a copy (2026-12-04: "first you hear the spin sound then the land
// sound, then they dissapear and new tumbles in. make sounds like that but dont straight copy it"). The
// spin (reworked: "remove the spin sound rework it"; it was packed snow crunching into a thud), the
// symbols landing (and tumbling in) and the winners going are all the user's own pop: brighter and
// bending up with a swish, deeper, and changed slightly; each win is the user's own Pop Win.
// The basics and the mixing below are Crystal Hollows' (apps/crystal-hollows/scripts/generate-sounds.mjs).
// Everything is dry (no reverb, no echoes: the user found them "hollow"), soft (no hard attacks),
// nothing shrill (little above 3 kHz but a faint glitter of powder, no crystal above E6), no fast rattles
// in the frequent sounds, and no wind (the user removed the anticipation's wind, 2026-12-04).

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
const pick = (list) => list[Math.floor(rand() * list.length)];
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

// additive voice: parts = [[ratio, gain, decaySeconds]]; `tremolo` (0-1) at `tremRate` Hz
function partials(freq, dur, parts, { attack = 0.001, hold = Infinity, rel = 0.05, tremolo = 0, tremRate = 5 } = {}) {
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
		if (tremolo) out[i] *= 1 - tremolo * (0.5 + 0.5 * Math.sin(TAU * tremRate * t));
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
// crystals (Crystal Hollows')


// A crystal struck softly. Snow Blind's own (2026-12-04, the user, twice: "the sounds feel too hollow
// like they have an echo", "the sounds still sounds hollow"): Crystal Hollows' was a near-pure sine
// with a twin beating against it, which sounds hollow out of its cave; this one is a bell-like note
// with body, its harmonics fading faster than it, and the soft tick of the strike. dur: how long it
// rings (times RING); bright (0-1): its harmonics.
const RING = 0.55;
const CRYSTAL = [
	[1, 1, 1],
	[2, 0.35, 0.45],
	[3, 0.12, 0.25],
	[4.2, 0.05, 0.14],
];
function crystal(m, { dur = 1.6, soft = 0.003, bright = 1 } = {}) {
	const parts = CRYSTAL.map(([r, g, d]) => [r, r < 1.1 ? g : g * bright, d * dur * RING]);
	const out = partials(mtof(m), dur * RING * 1.1, parts, { attack: soft });
	mixIn(out, norm(filter(env(noise(0.006), (t) => ex(t, 0.002)), 'lp', 2500)), 0, 0.12);
	return norm(filter(out, 'lp', 4200));
}

// ---------------------------------------------------------------------------------------------
// mixing (Crystal Hollows')

// stereo Freeverb (Schroeder/Moorer: 8 combs + 4 all-passes per side)
function freeverb(inL, inR, { size = 0.8, damp = 0.4, wet = 3 } = {}) {
	const feedback = size * 0.28 + 0.7;
	const d1 = damp * 0.4;
	const d2 = 1 - d1;
	const side = (spread) => ({
		combs: [1116, 1188, 1277, 1356, 1422, 1491, 1557, 1617].map((s) => ({
			buf: new Float32Array(s + spread),
			i: 0,
			store: 0,
		})),
		allpasses: [556, 441, 341, 225].map((s) => ({ buf: new Float32Array(s + spread), i: 0 })),
	});
	const sides = [side(0), side(23)];
	const out = [new Float32Array(inL.length), new Float32Array(inL.length)];
	for (let i = 0; i < inL.length; i++) {
		const input = (inL[i] + inR[i]) * 0.015;
		for (let c = 0; c < 2; c++) {
			let acc = 0;
			for (const cb of sides[c].combs) {
				const y = cb.buf[cb.i];
				cb.store = y * d2 + cb.store * d1;
				cb.buf[cb.i] = input + cb.store * feedback;
				if (++cb.i === cb.buf.length) cb.i = 0;
				acc += y;
			}
			for (const ap of sides[c].allpasses) {
				const b = ap.buf[ap.i];
				ap.buf[ap.i] = acc + b * 0.5;
				if (++ap.i === ap.buf.length) ap.i = 0;
				acc = b - acc;
			}
			out[c][i] = acc * wet;
		}
	}
	return out;
}

const panGains = (p, gain) => {
	const angle = ((clamp(p, -1, 1) + 1) * Math.PI) / 4;
	return [Math.cos(angle) * Math.SQRT2 * gain, Math.sin(angle) * Math.SQRT2 * gain];
};

// stereo mix bus with a reverb send
class Mix {
	constructor(seconds = 1) {
		const size = len(seconds);
		this.L = new Float32Array(size);
		this.R = new Float32Array(size);
		this.sL = new Float32Array(size);
		this.sR = new Float32Array(size);
		this.end = 0;
	}
	ensure(size) {
		if (size <= this.L.length) return;
		const grown = Math.max(size, Math.ceil(this.L.length * 1.5));
		for (const key of ['L', 'R', 'sL', 'sR']) {
			const a = new Float32Array(grown);
			a.set(this[key]);
			this[key] = a;
		}
	}
	// `pan` from -1 (left) to 1 (right), or [from, to] to move across over the sound
	add(src, t = 0, { gain = 1, pan = 0, send = 0.12 } = {}) {
		const o = Math.max(0, Math.round(t * SR));
		this.ensure(o + src.length);
		this.end = Math.max(this.end, o + src.length);
		const [from, to] = Array.isArray(pan) ? pan : [pan, pan];
		let [gl, gr] = panGains(from, gain);
		for (let i = 0; i < src.length; i++) {
			if (from !== to && (i & 63) === 0) [gl, gr] = panGains(from + ((to - from) * i) / src.length, gain);
			const l = src[i] * gl;
			const r = src[i] * gr;
			const j = o + i;
			this.L[j] += l;
			this.R[j] += r;
			if (send) {
				this.sL[j] += l * send;
				this.sR[j] += r * send;
			}
		}
		return this;
	}
	// a stereo pair as it is (a bed: its own two sides)
	addStereo(L, R, t = 0, { gain = 1, send = 0.12 } = {}) {
		const o = Math.max(0, Math.round(t * SR));
		this.ensure(o + L.length);
		this.end = Math.max(this.end, o + L.length);
		for (let i = 0; i < L.length; i++) {
			const j = o + i;
			this.L[j] += L[i] * gain;
			this.R[j] += R[i] * gain;
			this.sL[j] += L[i] * gain * send;
			this.sR[j] += R[i] * gain * send;
		}
		return this;
	}
	// `echoes` ([seconds, gain, pan]): the cave's walls, the first echoes of what is sent to the
	// reverb heard apart, darker, and going on into it. With `loop` (seconds), everything ringing
	// past the loop point is folded back onto its start, so the loop is seamless.
	render({ reverb = {}, loop, echoes = [] } = {}) {
		const tail = reverb ? (reverb.tail ?? (loop ? 3 : 1)) : 0;
		const size = Math.max(this.end, loop ? len(loop) : 0) + len(tail);
		this.ensure(size);
		let L = this.L.slice(0, size);
		let R = this.R.slice(0, size);
		if (reverb) {
			const sL = this.sL.slice(0, size);
			const sR = this.sR.slice(0, size);
			if (echoes.length) {
				const mono = new Float32Array(size);
				for (let i = 0; i < size; i++) mono[i] = (sL[i] + sR[i]) * 0.5;
				filter(mono, 'lp', 2400);
				const eL = new Float32Array(size);
				const eR = new Float32Array(size);
				for (const [d, g, pan] of echoes) {
					const o = len(d);
					const [gl, gr] = panGains(pan, g);
					for (let i = 0; i + o < size; i++) {
						eL[i + o] += mono[i] * gl;
						eR[i + o] += mono[i] * gr;
					}
				}
				for (let i = 0; i < size; i++) {
					L[i] += eL[i];
					R[i] += eR[i];
					sL[i] += eL[i] * 0.6;
					sR[i] += eR[i] * 0.6;
				}
			}
			const [wL, wR] = freeverb(sL, sR, reverb);
			for (let i = 0; i < size; i++) {
				L[i] += wL[i];
				R[i] += wR[i];
			}
		}
		if (loop) {
			const ln = len(loop);
			for (let i = ln; i < size; i++) {
				L[(i - ln) % ln] += L[i];
				R[(i - ln) % ln] += R[i];
			}
			L = L.slice(0, ln);
			R = R.slice(0, ln);
		}
		return { L, R };
	}
}

function peakOf({ L, R }) {
	let peak = 0;
	for (let i = 0; i < L.length; i++) peak = Math.max(peak, Math.abs(L[i]), Math.abs(R[i]));
	return peak;
}

// filters a loop as if it repeated forever, so the seam stays seamless
function circularFilter({ L, R }, type, f, q = 0.707) {
	for (const ch of [L, R]) {
		const bq = new Biquad(type, f, q);
		for (let i = Math.max(0, ch.length - 8192); i < ch.length; i++) bq.tick(ch[i]);
		for (let i = 0; i < ch.length; i++) ch[i] = bq.tick(ch[i]);
	}
}

// ---------------------------------------------------------------------------------------------
// dry: every sound is heard as it is, with no reverb and no echoes at all (2026-12-04, the user: "the
// sounds feel too hollow like they have an echo", then "the sounds still sounds hollow"; there were two
// echoes off the mountains and a reverb, then a short one), its top softened

const dry = (build, { top = 4600, seconds = 3 } = {}) => {
	const mx = new Mix(seconds);
	build(mx);
	const out = mx.render({ reverb: null });
	for (const ch of [out.L, out.R]) {
		filter(ch, 'lp', top);
		filter(ch, 'hp', 30);
	}
	return out;
};

// a loop, `loop` seconds: what rings past its end folded back onto its start, so it repeats seamlessly
const dryLoop = (loop, build, { top = 4400 } = {}) => {
	const mx = new Mix(loop + 1);
	build(mx);
	const out = mx.render({ reverb: null, loop });
	circularFilter(out, 'lp', top, 0.6);
	circularFilter(out, 'hp', 30);
	return out;
};

// ---------------------------------------------------------------------------------------------
// the cold's voices

// A block of ice set down: a quick touch, many short glassy modes close together (it knocks and
// doesn't ring a note: the user hears a ringing knock as "hollow"), the thump of its weight, and a
// faint glassy shimmer of the ice itself (a crystal tone at `note`, `glass` loud). pitch: its size
// (lower is bigger); weight: the thump; ring: how long the body sounds.
function ice({ pitch = 1, weight = 1, ring = 1, glass = 0.2, note = n('E5'), dur = 0.6 } = {}) {
	const N = len(dur);
	const hit = new Float32Array(N);
	mixIn(hit, filter(env(noise(0.008), (t) => ex(t, 0.003 + 0.002 * weight)), 'lp', 3600 * pitch), 0);
	const modes = [];
	for (let k = 0; k < 16; k++) {
		const f = 300 * pitch * Math.pow(1.19, k) * rr(0.94, 1.06);
		modes.push([f, Math.pow(0.88, k) * rr(0.7, 1.15), rr(0.03, 0.07) * ring * (1 - k / 28)]);
	}
	const out = new Float32Array(N);
	mixIn(out, norm(resonate(hit, modes)), 0, 0.75);
	const mass = filter(filter(noise(0.12), 'lp', 700 * pitch), 'hp', 110);
	mixIn(out, norm(env(mass, (t) => smooth(0, 0.002, t) * ex(t, 0.05))), 0, 0.4);
	if (weight) mixIn(out, norm(sweep(0.1 + 0.08 * weight, 160 * pitch, 70 * pitch, 0.018)), 0, 0.45 * weight);
	if (glass) mixIn(out, crystal(note, { dur: 0.5, bright: 0.4 }), 0.002, glass);
	filter(out, 'lp', 4200);
	return fadeEnd(norm(out), 0.02);
}

// a chip of ice: a small, dry, glassy tick
const clink = (pitch = 1) => {
	const hit = new Float32Array(len(0.1));
	mixIn(hit, filter(env(noise(0.003), (t) => ex(t, 0.0015)), 'lp', 3800), 0);
	const modes = [
		[880, 0.7, 0.04],
		[1320, 1, 0.032],
		[1960, 0.55, 0.022],
		[2750, 0.25, 0.014],
	].map(([f, g, d]) => [f * pitch * rr(0.94, 1.06), g, d]);
	return norm(filter(resonate(hit, modes), 'lp', 3800));
};

// a little snow falling off: a soft, muffled puff (dark: no hiss)
const puff = (dur = 0.25) =>
	norm(env(filter(filter(noise(dur), 'lp', 650), 'lp', 650), (t) => smooth(0, 0.012, t) * ex(t, dur * 0.6)));

// a plain, soft, low thump (the user's taste in all the games), falling from f0 to f1
const thump = (decay = 0.3, f0 = 100, f1 = 44) => norm(sweep(decay, f0, f1, 0.035));

// ---------------------------------------------------------------------------------------------
// the user's own sounds (art-source/sounds, 2026-12-04, unzipped from their downloads):
// - pop.wav (pop-2026-11-24-04-46-39-utc.zip): a short round pop at about 860 Hz, gone in a tenth of a
//   second. The symbols' land and the winners' going are made from it.
// - pop-win.wav (pop-win-2026-11-24-06-56-36-utc.zip, "Pop Win.wav"): a pop with a bright sparkly
//   tail, 0.87 s, stereo. The win sound, as it is.
// - hit-pop.wav (hit-pop-2026-11-24-04-18-07-utc.zip, "Hit Pop.wav"): a pop with a low body and a
//   bright airy tail, 0.58 s. The frozen snowman (M) landing, as it is.
// - sparkle-pop.wav (sparkle-pop-2026-11-24-03-15-29-utc.zip, "Sparkle Pop 01.wav", the user's pick of
//   its four): a bright sparkly pop, 1.27 s. Getting the bonus, its first second.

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

// playback rates: below 1 slower, so deeper (and a little longer), as a tape slowed down. hit: the
// winners going, from `from` bending up to `to` within `bend` seconds of the pop; spin: the spin's.
// (The reels' landing was the pop at 0.6 till 2026-12-06: see reelStop.)
const POP = { hit: { from: 0.5, to: 0.58, bend: 0.03 }, spin: { from: 1.2, to: 1.45, bend: 0.025 } };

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

// ---------------------------------------------------------------------------------------------
// the effects

// UI: a chip of ice's soft tick
const btnGeneral = () =>
	dry((mx) => {
		mx.add(clink(1), 0, { gain: 0.7, send: 0.2 });
		mx.add(norm(sweep(0.05, 320, 190, 0.01)), 0, { gain: 0.3 });
	});

// The spin (reworked 2026-12-04, the user: "remove the spin sound rework it"; it was crunching snow
// packed into a thud, after their reference video): one of the pops now, like the land and the hit.
// The user's pop played brighter and bending up as it goes, like a cork let out (POP.spin: ~1030 Hz up
// to ~1250), and nothing else (2026-12-05, the user: "when spinning keep the pop sound but delete the
// other one": a soft swish falling under it and a faint glint of powder after it are gone). Dry.
const btnSpin = () =>
	dry(
		(mx) => {
			mx.add(popAt(POP.spin.from, POP.spin.to, POP.spin.bend), 0, { gain: 1, send: 0 });
		},
		{ top: 7500 },
	);

// A reel's symbols landing, and each reel's first symbol tumbling in (TumbleBoard): a soft, muffled
// landing in snow, a low body and a short pat of packed snow, no pitch to it, each reel's a hair apart
// so five in a row don't sound machine-made, from the left to the right of the board. (2026-12-06,
// feedback: "EVERY time i hit space i just hear popoppopopopopopop over and over for no reason": it was
// the user's pop played deeper (at 0.6), which with the spin's pop made six pops a spin, and five more
// each tumble. Before that a snow thud after the user's reference video, and Crystal Hollows' stone drop.)
const REEL_PITCH = [1.04, 0.97, 1.02, 0.95, 1.0];
const snowPat = (pitch = 1) =>
	norm(
		env(filter(filter(noise(0.08), 'bp', 620 * pitch, 0.7), 'lp', 1500), (t) => smooth(0, 0.003, t) * ex(t, 0.05)),
	);
const reelStop = (k) => () =>
	dry(
		(mx) => {
			const pitch = REEL_PITCH[k - 1];
			const pan = -0.32 + 0.16 * (k - 1);
			mx.add(norm(sweep(0.12, 130 * pitch, 64 * pitch, 0.018)), 0, { gain: 0.55, pan, send: 0 });
			mx.add(snowPat(pitch), 0.002, { gain: 1, pan, send: 0 });
		},
		{ top: 2400 },
	);

// The winners going (their hits flash and they're gone): the same pop changed slightly (the user,
// 2026-12-04: "reuse that sound as the hit sound but change it slightly"): bending up as it goes
// (POP.hit), like a bubble bursting, a little deeper than the land's (then "make the symbol hit pop
// deeper sounding": ~440 Hz bending to ~510, was ~600 to ~700). (Was a burst of powder snow.)
// sfx_symbols_vanish_k: the k-th win in a row of one spin (its tumbles' chain, 5 and on the same), a
// whole tone higher each time, so a chain of tumbles climbs (2026-12-10, after Engine's "bad sound
// design": every tumble's pop was the same)
const VANISH_STEP = 2 ** (2 / 12);
const symbolsVanish = (k) => () =>
	dry(
		(mx) => {
			const up = VANISH_STEP ** (k - 1);
			mx.add(popAt(POP.hit.from * up, POP.hit.to * up), 0, { gain: 1, send: 0 });
		},
		{ top: 7500 },
	);

// The k-th FS badge landing this spin: a block of ice set down and a crystal ringing out a step higher
// each time (A C# E F# A), its octave below it (no hum under the third on any more: "i dont like those").
const SCATTER_NOTES = notes('A4 C#5 E5 F#5 A5');
const scatterStop = (k) => () =>
	dry(
		(mx) => {
			const m = SCATTER_NOTES[k - 1];
			mx.add(ice({ pitch: 0.85, weight: 1, glass: 0 }), 0, { gain: 0.7, send: 0.2 });
			mx.add(crystal(m, { dur: 1.6, bright: 0.6 }), 0.01, { gain: 0.55, send: 0.5 });
			mx.add(crystal(m - 12, { dur: 1.2, bright: 0.3 }), 0.01, { gain: 0.25, send: 0.4 });
		}
	);

// An anticipated reel waiting (Anticipation; 2026-12-06, feedback: "no scatter tease effects or sound?";
// the user had removed its wind, its thump and dings on the beat and its drone): frost spreading, ice
// crackling over the column, a few crackles at first and more and more, nearer and a little higher as
// the wait goes on (~1.8 s a reel), each a tiny chip of ice ringing for a few ms; now and then a bigger
// snap. No tones, no thumps, no wind. The game cuts it (a quick fade) as the reel's symbols drop. The
// n-th anticipated reel of a spin is a step higher (CRACKLE_PITCH).
const CRACKLE_PITCH = [1, 1.12, 1.26];
const CRACKLE = { seconds: 2.1, build: 1.8 };
const crackleChip = (f, decay) => {
	const hit = new Float32Array(len(decay + 0.01));
	mixIn(hit, env(noise(0.0015), (t) => ex(t, 0.001)), 0);
	const modes = [
		[f, 1, decay],
		[f * rr(1.4, 1.6), 0.4, decay * 0.7],
		[f * rr(2.0, 2.3), 0.12, decay * 0.5],
	];
	return norm(resonate(hit, modes));
};
const anticipation = (n) => () =>
	dry(
		(mx) => {
			const pitch = CRACKLE_PITCH[n - 1];
			const grow = (t) => Math.min(1, t / CRACKLE.build);
			// crackles: a few a second at first, ~40 at the end
			for (let t = rr(0.02, 0.08); t < CRACKLE.seconds - 0.03; ) {
				const g = grow(t);
				const f = rr(700, 1700) * pitch * (1 + 0.15 * g);
				mx.add(crackleChip(f, rr(0.008, 0.02)), t, {
					gain: (0.25 + 0.75 * Math.pow(g, 1.3)) * rr(0.4, 1),
					pan: rr(-0.5, 0.5),
					send: 0,
				});
				t += -Math.log(1 - rand()) / (5 + 38 * Math.pow(g, 1.5));
			}
			// the bigger snaps: lower, a little longer, more of them as it goes
			for (let t = rr(0.25, 0.45); t < CRACKLE.seconds - 0.08; t += rr(0.22, 0.5) * (1 - 0.5 * grow(t))) {
				mx.add(crackleChip(rr(480, 820) * pitch, rr(0.025, 0.04)), t, {
					gain: 0.45 + 0.45 * grow(t),
					pan: rr(-0.35, 0.35),
					send: 0,
				});
			}
		},
		{ top: 2800, seconds: CRACKLE.seconds + 0.2 },
	);

// A WILD or the frozen snowman (M) landing (and the M's ice multipliers starting): a big block of ice
// thudding down with a puff of snow (no hum under it any more); no crystal dings (the user, 2026-12-04: "remove unnecesary dings like when u get a bonus").
const bigLanding = () =>
	dry(
		(mx) => {
			mx.add(ice({ pitch: 0.7, weight: 1.3, glass: 0 }), 0, { gain: 0.8, send: 0.25 });
			mx.add(puff(0.3), 0.01, { gain: 0.25, send: 0.2 });
		}
	);

// one of the user's own sounds as it is (only levelled, by main: no filtering or reverb, so its sparkle
// stays), from a millisecond before it starts; cut to its first `seconds` if given (fading out over the
// last tenth of a second)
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

// A win (each win of a spin and of its tumbles, as its symbols start their hits): the user's Pop Win,
// as it is (2026-12-04: "use this pop win as the win sound"; was two soft crystals, E then A)
const winSmall = () => asIs('pop-win.wav');

// The frozen snowman (M) landing, and tumbling in: the user's Hit Pop, as it is (2026-12-04: "add this
// hit pop when the frozen snowman symbol drops"; it had the W's big ice landing, bigLanding)
const snowmanLand = () => asIs('hit-pop.wav');

// One chirp of a small bird: a quick whistle gliding through `path` ([seconds, Hz] points), with a fast
// little warble and a touch of its 2nd and 3rd harmonics, so it isn't a plain sine (the user dislikes
// those), a breath of noise around it, starting and ending softly.
function chirp(path, { warble = 0.03, rate = 55, breath = 0.06 } = {}) {
	const dur = path[path.length - 1][0];
	const out = new Float32Array(len(dur));
	const air = filter(filter(noise(dur), 'bp', path[0][1], 1.4), 'lp', 4000);
	let ph = 0;
	let k = 1;
	for (let i = 0; i < out.length; i++) {
		const t = i / SR;
		while (k < path.length - 1 && path[k][0] < t) k++;
		const [t0, f0] = path[k - 1];
		const [t1, f1] = path[k];
		const f = (f0 + (f1 - f0) * smooth(t0, t1, t)) * (1 + warble * Math.sin(TAU * rate * t));
		ph += f / SR;
		const a = smooth(0, 0.012, t) * (1 - smooth(dur - 0.03, dur, t));
		out[i] = a * (Math.sin(TAU * ph) + 0.16 * Math.sin(2 * TAU * ph) + 0.05 * Math.sin(3 * TAU * ph) + breath * air[i]);
	}
	return norm(out);
}

// The bird touching down on the snow (Bird; the user, 2026-12-07: "add a chirp sound when he lands"): a
// great tit's three quick chirps, a short rising "tsip" and a falling "tee-chu", kept low for a bird
// (about 2-3 kHz, little above it: nothing shrill), panned a little left, where it lands, and dry.
const birdChirp = () =>
	dry(
		(mx) => {
			mx.add(chirp([[0, 2000], [0.035, 2950], [0.065, 2750]]), 0, { gain: 0.55, pan: -0.3, send: 0 });
			mx.add(chirp([[0, 2850], [0.07, 2800], [0.09, 2650]]), 0.12, { gain: 0.8, pan: -0.3, send: 0 });
			mx.add(chirp([[0, 2650], [0.035, 2500], [0.12, 1750]]), 0.23, { gain: 0.7, pan: -0.3, send: 0 });
		},
		{ top: 4800, seconds: 1 },
	);

// The bird chirping now and then as it stands there (Bird; the user, 2026-12-07: "make him have a chirp
// randomly"), one of these or its landing's chirp, picked at random so it doesn't repeat itself: a
// great tit's "tee-chu tee-chu" (its "teacher" song, high then low, twice) and three quick rising "tsit"s;
// as low for a bird as the landing's, dry, panned the same.
const birdTeacher = () =>
	dry(
		(mx) => {
			for (const t of [0, 0.3]) {
				mx.add(chirp([[0, 2750], [0.08, 2800]]), t, { gain: 0.75, pan: -0.3, send: 0 });
				mx.add(chirp([[0, 2350], [0.04, 2250], [0.1, 1900]]), t + 0.11, { gain: 0.65, pan: -0.3, send: 0 });
			}
		},
		{ top: 4800, seconds: 1 },
	);
const birdTsit = () =>
	dry(
		(mx) => {
			[0, 0.1, 0.2].forEach((t, k) =>
				mx.add(chirp([[0, 2100], [0.045, 2850 - 60 * k]]), t, { gain: 0.7 - 0.08 * k, pan: -0.3, send: 0 }),
			);
		},
		{ top: 4800, seconds: 1 },
	);

// A big win's (or the bonus total's) count done, the amount kicking (2026-12-10, after Engine's "bad
// sound design"; it was a soft thump under four crystals): a big block of ice slammed down with a puff
// of snow, the A major chord struck low to high on the music's felted piano, and a kalimba running up
// it; all struck and dying away (no hum, nothing held)
const winEnd = () =>
	dry(
		(mx) => {
			mx.add(thump(0.6, 92, 38), 0, { gain: 0.6 });
			mx.add(ice({ pitch: 0.7, weight: 1.4, glass: 0 }), 0, { gain: 0.45 });
			mx.add(puff(0.45), 0.01, { gain: 0.3 });
			notes('A2 E3 A3 C#4 E4 A4').forEach((m, k) =>
				mx.add(piano(m, 1.1, { velocity: 0.6 }), k * 0.018, { gain: 0.24, pan: -0.3 + 0.12 * k }),
			);
			notes('A4 C#5 E5 A5 C#6 E6').forEach((m, k) =>
				mx.add(kalimba(m, 0.7), 0.06 + k * 0.05, { gain: 0.3, pan: -0.4 + 0.16 * k }),
			);
		},
		{ top: 5200, seconds: 2.5 },
	);

// The FS badges winning the bonus (and a retrigger): the first second of the user's Sparkle Pop 01
// (2026-12-04: "use the first second of this when u get a bonus"; was a big block of ice thudding down
// and the cold's A major chord swelling up under it)
const bonusWon = () => asIs('sparkle-pop.wav', 1);

// Into the free spins (as the screen turns over to them): a soft low thump as it opens, 0.72 s in; no
// crystal dings ("remove unnecesary dings like when u get a bonus") and no hum swelling up to it any
// more ("i dont like those at all")
const superFreeSpin = () =>
	dry(
		(mx) => {
			mx.add(thump(0.5, 80, 38), 0.72, { gain: 0.5, send: 0.25 });
		}
	);

// The snowy gale into and out of the free spins (SnowTransition; the user, 2026-12-04: "create a custom
// snowy wind transition when u get a bonus. like in runefall"): a soft whoosh of driven snow sweeping
// left to right, dark and dry (no roar, nothing shrill), with a faint powdery hiss of snow in it. `rise`:
// seconds to its height (in: as the blizzard covers the screen, 0.75 s; out: quick, as its back edge
// blows on); `fall`: seconds dying away; `band` the whoosh's centre, Hz, rising to its height and
// falling after; `pan` from and to.
const snowGale = ({ rise, fall, band: [from, top, to], pan }) => () =>
	dry(
		(mx) => {
			const dur = rise + fall;
			const shape = (t) => (t < rise ? smooth(0, rise, t) : ex(t - rise, fall));
			const centre = (t) => (t < rise ? from + (top - from) * smooth(0, rise, t) : top + (to - top) * smooth(0, fall, t - rise));
			for (const [side, lean] of [[-0.25, 0], [0.25, 0.04]]) {
				const whoosh = env(noise(dur + 0.1), (t) => shape(t));
				filter(whoosh, 'bp', (t) => centre(t) * (1 + lean), 0.8);
				filter(whoosh, 'lp', 2600);
				mx.add(norm(whoosh), 0, { gain: 0.8, pan: [pan[0] + side, pan[1] + side], send: 0 });
			}
			const powder = env(noise(dur + 0.1), (t) => shape(t));
			filter(powder, 'bp', 2400, 1.2);
			mx.add(norm(powder), 0, { gain: 0.12, pan, send: 0 });
		},
		{ top: 4200 },
	);

// The free spins intro (its panel up): two soft thumps; no crystal dings ("remove unnecesary dings like
// when u get a bonus"; it played a tune on crystals) and no chord humming in ("i dont like those at all")
const jingle = () =>
	dry((mx) => {
		mx.add(thump(0.45, 90, 40), 0, { gain: 0.4 });
		mx.add(thump(0.6, 85, 38), 0.5, { gain: 0.5 });
	});

// The free spins won (the total's panel): a soft thump; no crystal dings ("remove unnecesary dings like
// when u get a bonus") and no chord humming in under it ("i dont like those at all")
const youWon = () =>
	dry((mx) => {
		mx.add(thump(0.5, 90, 40), 0, { gain: 0.45, send: 0.2 });
	});

// An ice block dropping onto a symbol (IceBlocks; one after another): a solid block of ice set down, a
// puff of snow off it.
const iceBlockLand = () =>
	dry((mx) => {
		mx.add(ice({ pitch: 0.95, weight: 1, glass: 0 }), 0, { gain: 0.9, send: 0.2 });
		mx.add(puff(0.22), 0.005, { gain: 0.25, send: 0.15 });
	});

// The ice blocks bursting (once for them all): a crack through the ice and its deep thump, a few chips
// falling and ticking (spaced out, not a rattle); no crystal dings (the user, 2026-12-04: "remove unnecesary dings like when u get a bonus").
const iceCrack = () =>
	dry(
		(mx) => {
			const crack = filter(filter(env(noise(0.09), (t) => smooth(0, 0.002, t) * ex(t, 0.03)), 'bp', 1500, 0.7), 'lp', 3800);
			mx.add(norm(crack), 0, { gain: 0.6, send: 0.3 });
			mx.add(ice({ pitch: 1.2, weight: 0.4, ring: 0.8, glass: 0 }), 0.005, { gain: 0.6, send: 0.3 });
			mx.add(thump(0.45, 120, 45), 0, { gain: 0.5, send: 0.2 });
			[0.09, 0.19, 0.31, 0.46].forEach((t, k) =>
				mx.add(clink(rr(1.3, 1.9)), t + rr(-0.015, 0.015), { gain: 0.32 - 0.05 * k, pan: rr(-0.6, 0.6), send: 0.4 }),
			);
		}
	);

// A blue multiplier reaching the slot (adding up): a crystal's ping and a chip's tick
const multiplierAdd = () =>
	dry(
		(mx) => {
			mx.add(clink(1.1), 0, { gain: 0.35, send: 0.2 });
			mx.add(crystal(n('E5'), { dur: 1.1, bright: 0.55 }), 0.005, { gain: 0.5, send: 0.45 });
			mx.add(crystal(n('B5'), { dur: 0.8, bright: 0.4 }), 0.05, { gain: 0.2, send: 0.45 });
		}
	);

// A red multiplier reaching the slot (multiplying it): deeper and bigger, two crystals a fifth apart and
// a soft thump (no hum)
const multiplierTimes = () =>
	dry(
		(mx) => {
			mx.add(thump(0.35, 95, 45), 0, { gain: 0.45, send: 0.2 });
			mx.add(crystal(n('A4'), { dur: 1.4, bright: 0.5 }), 0.005, { gain: 0.45, pan: -0.15, send: 0.45 });
			mx.add(crystal(n('E5'), { dur: 1.3, bright: 0.5 }), 0.06, { gain: 0.35, pan: 0.15, send: 0.45 });
		}
	);

// The win and the multiplier made one (the merged win popping up in the middle): a soft thump, the
// A major chord struck on crystals (no sparkle above it any more: "remove unnecesary dings")
const multiplierWin = () =>
	dry(
		(mx) => {
			mx.add(thump(0.4, 100, 44), 0, { gain: 0.45, send: 0.2 });
			notes('A4 E5 A5').forEach((m, k) =>
				mx.add(crystal(m, { dur: 1.6, bright: 0.55 }), k * 0.02, { gain: 0.38, pan: -0.25 + 0.25 * k, send: 0.5 }),
			);
		}
	);

// ---------------------------------------------------------------------------------------------
// the wins' presentation (2026-12-10: Engine rejected the game: "missing animations and it's kinda flat
// experience", "The win messages lack clarity and visual polish", "bad sound design"; the big win counted
// up in silence). Short and struck, all of it: no hums, drones or held notes (the user dislikes those).

// A win counting up (the win banner's and the big win's, winTicks.ts): a tiny chip of ice ticking, soft
// and dry, five of them a step apart; a big win's ticks step up as it climbs (BIG the lowest), and two
// by turns, so it is never one sound machine-gunned
const WIN_TICK_PITCH = [1, 1.122, 1.26, 1.335, 1.498];
const winTick = (k) => () =>
	dry(
		(mx) => {
			const pitch = WIN_TICK_PITCH[k - 1];
			mx.add(clink(0.8 * pitch), 0, { gain: 0.8, send: 0 });
			mx.add(norm(sweep(0.035, 420 * pitch, 260 * pitch, 0.008)), 0, { gain: 0.25, send: 0 });
		},
		{ top: 4200, seconds: 0.3 },
	);

// A big win climbing a level (BIG, SUPER, MEGA, EPIC, MAX: its name slamming in, BigWin): a block of ice
// slammed down with a puff of snow, and a quick strum up a chord on the kalimba, doubled an octave down on
// pizzicato over the felted piano, a chord higher each level (A, D, E, F#m, A: the music's key)
const TIER_CHORDS = ['A4 C#5 E5 A5', 'D5 F#5 A5', 'E5 G#5 B5', 'F#5 A5 C#6', 'A5 C#6 E6'];
const tierSting = (k) => () =>
	dry(
		(mx) => {
			mx.add(thump(0.5, 90 + 6 * k, 40), 0, { gain: 0.6 });
			mx.add(ice({ pitch: 0.72 + 0.06 * k, weight: 1.2, glass: 0 }), 0, { gain: 0.5 });
			mx.add(puff(0.35), 0.01, { gain: 0.28 });
			const chord = notes(TIER_CHORDS[k - 1]);
			chord.forEach((m, j) => {
				const t = 0.03 + j * 0.045;
				const pan = -0.3 + (0.6 * j) / (chord.length - 1);
				mx.add(kalimba(m, 0.8), t, { gain: 0.5, pan });
				mx.add(pizz(m - 12, 0.5), t, { gain: 0.26, pan: -pan });
				mx.add(piano(m - 12, 0.55, { velocity: 0.55 }), 0.02 + j * 0.012, { gain: 0.24, pan });
			});
		},
		{ top: 5200, seconds: 2 },
	);

// A win's banner popping up over the board (Win's WinBanner; a spin's win under a big win): the board's
// soft thump, a little puff of snow and the kalimba hopping up a fourth (E, A)
const winBanner = () =>
	dry(
		(mx) => {
			mx.add(thump(0.25, 120, 60), 0, { gain: 0.35 });
			mx.add(puff(0.2), 0, { gain: 0.22 });
			mx.add(kalimba(n('E5'), 0.5), 0.01, { gain: 0.45, pan: -0.15 });
			mx.add(kalimba(n('A5'), 0.6), 0.09, { gain: 0.5, pan: 0.15 });
		},
		{ top: 5000, seconds: 1 },
	);

// ---------------------------------------------------------------------------------------------
// the music (2026-12-05, the user: "make a music for the slot [Snow Blind], something that fits, chill,
// cozy and subtly playful without becoming repetitive or distracting during extended gameplay. Leave
// enough space for game sound effects")
//
// Winter lo-fi from a warm cabin while it snows outside: a felted upright piano, a kalimba and pizzicato
// strings for the playful bits, an upright bass and soft brushed drums, at 80 BPM with a lazy swing, in
// A major (the key of the game's ice crystals, so their chimes sit in it). Long, so it doesn't wear thin:
// 48 bars (2:24) in six parts (A B A C B A), each with its own lead or none, the tunes changing each time
// they come back, the comping, bass and drums varied bar to bar, and every note a touch off the grid and
// in its own strength. Room for the effects: the tunes leave long rests and stay below F#5; the drums
// are a soft kick and brushes (no hats, no snare crack); the master is dark (little above 3 kHz, where
// the Pop Win and Sparkle Pop shine) with a gentle dip around 750 Hz (the pops' land, hit and spin); and
// it is mixed well under the effects. Nothing held: no pads, drones or hums (the user dislikes those,
// 2026-12-04), only notes struck and dying away. Nearly dry: a small, dark room, no echoes (the user
// hears echoes as "hollow"), and a little tape wobble, no vinyl crackle.

// Karplus-Strong plucked string (the chess game's)
function pluck(freq, dur, { decay = 1, bright = 0.5 } = {}) {
	const out = new Float32Array(len(dur));
	const period = SR / freq;
	const delay = period - 0.5; // the two-tap average adds half a sample
	const di = Math.floor(delay);
	const df = delay - di;
	const exciteLen = Math.max(2, Math.round(period));
	const loss = Math.pow(0.001, 1 / (decay * freq));
	const smoothing = 0.1 + 0.9 * bright;
	let lp = 0;
	for (let i = 0; i < out.length; i++) {
		let x = 0;
		if (i < exciteLen) x = lp += (rand() * 2 - 1 - lp) * smoothing;
		const j = i - di;
		if (j >= 2) {
			const a = out[j] * (1 - df) + out[j - 1] * df;
			const b = out[j - 1] * (1 - df) + out[j - 2] * df;
			x += loss * 0.5 * (a + b);
		}
		out[i] = x;
	}
	return fadeEnd(filter(out, 'hp', 30), 0.01);
}

// a felted upright piano: soft hammers, a warm, dark top (the chess game's); `velocity` the harmonics
function piano(m, hold, { velocity = 0.5 } = {}) {
	const f = mtof(m);
	const decay = clamp(4.5 * Math.sqrt(262 / f), 1.2, 8);
	const parts = [];
	for (let k = 1; k <= 7; k++) {
		const ratio = k * Math.sqrt(1 + 0.0004 * k * k);
		parts.push([ratio, Math.pow(k, -1.5) * (k === 1 ? 1 : velocity), decay / (1 + 0.7 * (k - 1))]);
	}
	const dur = hold + 0.4;
	const options = { attack: 0.006, hold, rel: 0.35 };
	const out = partials(f * Math.pow(2, 1.3 / 1200), dur, parts, options);
	mixIn(out, partials(f * Math.pow(2, -1.3 / 1200), dur, parts, options));
	// the felt on the hammer: a soft knock
	mixIn(out, filter(env(noise(0.03), (t) => ex(t, 0.02)), 'bp', 420, 0.8), 0, 0.03);
	return filter(out, 'lp', clamp(f * 4, 1200, 3800), 0.6);
}

// upright bass: a plucked gut string over a round body (so it carries on small speakers), the thumb's
// soft "thup" on the front of it (the chess game's, but dying away as a plucked string does rather
// than holding on: a long low note held steady is a hum, which the user dislikes)
function upright(m, hold) {
	const f = mtof(m);
	const string = norm(filter(pluck(f, hold + 0.25, { decay: 1.6, bright: 0.2 }), 'lp', 1000, 0.7));
	const out = new Float32Array(string.length);
	let ph = 0;
	for (let i = 0; i < out.length; i++) {
		const t = i / SR;
		const body = Math.tanh(1.4 * (Math.sin(TAU * ph) + 0.25 * Math.sin(2 * TAU * ph)));
		const e = smooth(0, 0.008, t) * (0.2 * Math.exp(-t / 2) + 0.8 * Math.exp(-t / 0.45)) * release(t, hold, 0.1);
		out[i] = (0.55 * string[i] + 0.5 * body) * e;
		ph = (ph + f / SR) % 1;
	}
	mixIn(out, filter(env(noise(0.03), (t) => ex(t, 0.02)), 'lp', 600), 0, 0.12);
	return out;
}

// a kalimba: a thumb on a metal tine over a wooden box. Short (it is gone in well under a second, so
// it plinks rather than rings), the tine's own high overtone faint, the box's warmth under it and the
// soft touch of the thumb.
function kalimba(m, dur = 0.9) {
	const f = mtof(m);
	const out = partials(f, dur, [[1, 1, dur * 0.8], [2.01, 0.06, dur * 0.25], [5.93, 0.07, 0.08], [8.9, 0.015, 0.04]], { attack: 0.004 }); // prettier-ignore
	mixIn(out, filter(env(noise(0.006), (t) => 1 - t / 0.006), 'bp', Math.min(f * 2, 2400), 1.2), 0, 0.04);
	mixIn(out, norm(sweep(0.12, f / 2, f / 2, 1)), 0, 0.08);
	return filter(out, 'lp', 3600);
}

// pizzicato strings: a plucked, short note with a little body
const pizz = (m, dur = 0.45) => norm(filter(pluck(mtof(m), dur, { decay: 0.3, bright: 0.5 }), 'lp', 2600));

// drums: a soft kick, a brush on the snare, a shaker (dark, no hats), a stick on the rim in fills

const kickDrum = () => mixIn(sweep(0.38, 100, 46, 0.03), filter(env(noise(0.004), (t) => 1 - t / 0.004), 'lp', 1600), 0, 0.08); // prettier-ignore
const brushSlap = (decay = 0.13) =>
	norm(env(filter(filter(noise(decay + 0.03), 'bp', 1500, 0.6), 'lp', 3200), (t) => smooth(0, 0.005, t) * ex(t, decay)));
const shaker = () => norm(env(filter(filter(noise(0.07), 'bp', 3800, 0.9), 'lp', 5200), (t) => smooth(0, 0.014, t) * ex(t, 0.07)));
const rim = () => norm(filter(mixIn(partials(520, 0.07, [[1, 1, 0.045], [3.6, 0.35, 0.025]]), filter(env(noise(0.003), (t) => 1 - t / 0.003), 'bp', 2400, 1.5), 0, 0.4), 'hp', 300)); // prettier-ignore

// a position in a bar (in beats; 8ths swung, so x.5 sits a little late) to seconds, a touch behind the
// beat now and then, as a lazy player would
const swing = (beat, amount) => (bar, pos) => {
	const whole = Math.floor(pos);
	const frac = pos - whole;
	const s = frac < 0.5 ? frac * 2 * amount : amount + (frac - 0.5) * 2 * (1 - amount);
	return (bar * 4 + whole + s) * beat + rr(0, 0.012);
};

// the band dips a hair under each kick (kept for it), as lo-fi does
function duck({ L, R }, kicks, loop, depth = 0.06, rel = 0.25) {
	const N = L.length;
	const times = kicks.map((t) => Math.round((((t % loop) + loop) % loop) * SR)).sort((a, b) => a - b);
	if (!times.length) return;
	let k = -1;
	for (let i = 0; i < N; i++) {
		while (k + 1 < times.length && times[k + 1] <= i) k++;
		const dt = (i - (k >= 0 ? times[k] : times[times.length - 1] - N)) / SR;
		const g = 1 - depth * (dt < 0.01 ? dt / 0.01 : Math.exp(-(dt - 0.01) / rel));
		L[i] *= g;
		R[i] *= g;
	}
}

// a broad dip of `depth` (0-1 of the level, at its centre) around `f`, as if the loop repeated forever:
// the band-passed signal taken away (a peaking cut), so the effects' pops have a place of their own
function circularDip({ L, R }, f, q, depth) {
	for (const ch of [L, R]) {
		const bq = new Biquad('bp', f, q);
		for (let i = Math.max(0, ch.length - 8192); i < ch.length; i++) bq.tick(ch[i]);
		for (let i = 0; i < ch.length; i++) ch[i] -= depth * bq.tick(ch[i]);
	}
}

// tape wow and flutter, whole cycles per loop so the seam stays seamless (the chess game's)
function tapeWow({ L, R }, loop, amount = 1) {
	const N = L.length;
	const wowRate = Math.max(1, Math.round(0.45 * loop)) / loop;
	const flutterRate = Math.max(1, Math.round(5.5 * loop)) / loop;
	const wow = (0.003 * amount) / (TAU * wowRate);
	const flutter = (0.0006 * amount) / (TAU * flutterRate);
	for (const ch of [L, R]) {
		const src = ch.slice();
		for (let i = 0; i < N; i++) {
			const t = i / SR;
			const d = (wow + flutter + 0.001 + wow * Math.sin(TAU * wowRate * t) + flutter * Math.sin(TAU * flutterRate * t)) * SR;
			const p = (((i - d) % N) + N) % N;
			const j = Math.floor(p);
			const fr = p - j;
			ch[i] = src[j] * (1 - fr) + src[(j + 1) % N] * fr;
		}
	}
}

// gentle tanh saturation to glue a mix together
function glue({ L, R }, drive = 1.15) {
	const peak = peakOf({ L, R });
	const k = drive / peak;
	const d = Math.tanh(drive);
	for (let i = 0; i < L.length; i++) {
		L[i] = Math.tanh(L[i] * k) / d;
		R[i] = Math.tanh(R[i] * k) / d;
	}
	return { L, R };
}

// the cabin's small, dark room: a little air round the band, too short and soft to be heard as an echo
const CABIN = { size: 0.45, damp: 0.75, wet: 2.2, tail: 2 };

function master(music, drums, { loop, kicks }) {
	duck(music, kicks, loop);
	for (let i = 0; i < music.L.length; i++) {
		music.L[i] += drums.L[i];
		music.R[i] += drums.R[i];
	}
	circularFilter(music, 'lp', 4800, 0.6);
	circularFilter(music, 'lp', 7000, 0.7);
	circularFilter(music, 'hp', 35);
	circularDip(music, 750, 0.7, 0.3);
	tapeWow(music, loop, 0.5);
	return glue(music, 1.15);
}

// The chords, [bass, voicing], one a bar. A: never home (it starts on the IV and floats, so it can go
// round and round); B: home, warmer, a dreamy lydian D; C: the relative minor with a playful G (the
// flat seventh) in it.
const PROG = {
	A: [
		['D2', 'F#3 A3 C#4 E4'], // Dmaj9
		['C#2', 'G#3 B3 C#4 E4'], // C#m7
		['B1', 'A3 C#4 D4 F#4'], // Bm9
		['E2', 'A3 B3 D4 F#4'], // E9sus4
		['D2', 'F#3 A3 C#4 E4'], // Dmaj9
		['C#2', 'G#3 B3 C#4 E4'], // C#m7
		['F#2', 'A3 C#4 E4 G#4'], // F#m9
		['E2', 'A3 C#4 D4 F#4'], // E13sus4
	],
	B: [
		['A1', 'G#3 B3 C#4 E4'], // Amaj9
		['F#2', 'A3 C#4 E4 G#4'], // F#m9
		['D2', 'F#3 C#4 E4 G#4'], // D6/9#11
		['E2', 'A3 B3 D4 F#4'], // E9sus4
		['C#2', 'G#3 B3 C#4 E4'], // C#m7
		['D2', 'F#3 A3 C#4 E4'], // Dmaj9
		['B1', 'A3 C#4 D4 F#4'], // Bm9
		['E2', 'G#3 B3 D4 F#4'], // E9
	],
	C: [
		['F#2', 'A3 C#4 E4 G#4'], // F#m9
		['D2', 'F#3 A3 C#4 E4'], // Dmaj9
		['A1', 'G#3 B3 C#4 E4'], // Amaj9
		['G2', 'F#3 A3 B3 D4'], // Gmaj9
		['F#2', 'A3 C#4 E4 G#4'], // F#m9
		['D2', 'F#3 A3 C#4 E4'], // Dmaj9
		['B1', 'A3 C#4 D4 F#4'], // Bm9
		['E2', 'A3 B3 D4 F#4'], // E9sus4
	],
	// the big win's: home, the V, the vi, the IV, then round through C#m to the V again (bright, going
	// round)
	W: [
		['A1', 'G#3 B3 C#4 E4'], // Amaj9
		['E2', 'G#3 B3 D4 F#4'], // E9
		['F#2', 'A3 C#4 E4 G#4'], // F#m9
		['D2', 'F#3 A3 C#4 E4'], // Dmaj9
		['A1', 'G#3 B3 C#4 E4'], // Amaj9
		['C#2', 'G#3 B3 C#4 E4'], // C#m7
		['D2', 'F#3 A3 C#4 E4'], // Dmaj9
		['E2', 'A3 B3 D4 F#4'], // E9sus4
	],
	// the free spins': home first, a bit brighter
	F: [
		['A1', 'G#3 B3 C#4 E4'], // Amaj9
		['F#2', 'A3 C#4 E4 G#4'], // F#m9
		['D2', 'F#3 A3 C#4 E4'], // Dmaj9
		['E2', 'A3 B3 D4 F#4'], // E9sus4
		['A1', 'G#3 B3 C#4 E4'], // Amaj9
		['F#2', 'A3 C#4 E4 G#4'], // F#m9
		['B1', 'A3 C#4 D4 F#4'], // Bm9
		['E2', 'G#3 B3 D4 F#4'], // E9
	],
};

// the tunes, [bar, beat, note, beats]: short phrases with room between them (a question, an answer, a
// breath), kept between E4 and F#5
const TUNES = {
	// over A: little hops up and a fall, like flakes
	A: [
		[0, 1, 'A4', 0.5], [0, 1.5, 'C#5', 0.5], [0, 2, 'E5', 1.5],
		[1, 1, 'B4', 0.5], [1, 1.5, 'G#4', 0.5], [1, 2, 'E4', 1],
		[2, 0.5, 'F#4', 0.5], [2, 1, 'A4', 0.5], [2, 1.5, 'B4', 0.5], [2, 2, 'C#5', 1.5],
		[3, 0, 'B4', 0.5], [3, 0.5, 'A4', 1.5],
		[4, 0, 'F#4', 0.5], [4, 0.5, 'A4', 0.5], [4, 1, 'E5', 1.5], [4, 3, 'C#5', 1],
		[5, 0, 'B4', 1], [5, 1.5, 'C#5', 0.5], [5, 2, 'B4', 0.5], [5, 2.5, 'G#4', 1.5],
		[6, 0.5, 'A4', 0.5], [6, 1, 'C#5', 0.5], [6, 1.5, 'E5', 0.5], [6, 2, 'E5', 1], [6, 3, 'C#5', 1],
		[7, 0, 'B4', 1.5], [7, 2, 'A4', 1.5],
	],
	// A again: the hops later in the bar, a new second half
	A2: [
		[0, 1.5, 'A4', 0.5], [0, 2, 'C#5', 0.5], [0, 2.5, 'E5', 1.5],
		[1, 1.5, 'B4', 0.5], [1, 2, 'G#4', 0.5], [1, 2.5, 'E4', 1],
		[2, 1, 'F#4', 0.5], [2, 1.5, 'A4', 0.5], [2, 2, 'B4', 0.5], [2, 2.5, 'C#5', 1.5],
		[3, 0.5, 'E5', 0.5], [3, 1, 'D5', 0.5], [3, 1.5, 'B4', 1.5],
		[4, 1, 'A4', 0.5], [4, 1.5, 'B4', 0.5], [4, 2, 'C#5', 0.5], [4, 2.5, 'E5', 1.5],
		[5, 0.5, 'G#4', 0.5], [5, 1, 'B4', 1], [5, 2.5, 'C#5', 0.5], [5, 3, 'B4', 1],
		[6, 0, 'A4', 1.5], [6, 2, 'C#5', 0.5], [6, 2.5, 'E5', 1.5],
		[7, 0, 'D5', 0.5], [7, 0.5, 'C#5', 0.5], [7, 1, 'B4', 2],
	],
	// A the last time: what is left of it, thinning out towards the top of the loop
	A3: [
		[0, 1, 'A4', 0.5], [0, 1.5, 'C#5', 0.5], [0, 2, 'E5', 1.5],
		[1, 1, 'B4', 0.5], [1, 1.5, 'G#4', 0.5], [1, 2, 'E4', 1],
		[2, 1, 'F#4', 0.5], [2, 1.5, 'B4', 0.5], [2, 2, 'C#5', 1.5],
		[3, 0.5, 'A4', 1.5],
		[4, 1, 'E5', 2],
		[5, 1, 'B4', 2],
		[6, 0.5, 'C#5', 2],
		[7, 0, 'B4', 1.5],
	],
	// over B: longer, warmer, singing
	B: [
		[0, 0, 'E5', 1.5], [0, 1.5, 'C#5', 0.5], [0, 2, 'B4', 0.5], [0, 2.5, 'C#5', 1.5],
		[1, 0.5, 'A4', 0.5], [1, 1, 'C#5', 1], [1, 2, 'G#4', 2],
		[2, 0, 'F#4', 0.5], [2, 0.5, 'A4', 0.5], [2, 1, 'C#5', 0.5], [2, 1.5, 'E5', 1], [2, 3, 'C#5', 1],
		[3, 0, 'B4', 1.5], [3, 2, 'A4', 0.5], [3, 2.5, 'F#4', 1.5],
		[4, 0, 'G#4', 0.5], [4, 0.5, 'B4', 0.5], [4, 1, 'E5', 1.5], [4, 3, 'C#5', 1],
		[5, 0, 'F#5', 1], [5, 1, 'E5', 0.5], [5, 1.5, 'C#5', 1], [5, 3, 'A4', 1],
		[6, 0.5, 'B4', 0.5], [6, 1, 'D5', 0.5], [6, 1.5, 'C#5', 0.5], [6, 2, 'B4', 0.5], [6, 2.5, 'A4', 1.5],
		[7, 0, 'G#4', 1], [7, 1.5, 'B4', 0.5], [7, 2, 'E5', 2],
	],
	// B again: the same start, another way home
	B2: [
		[0, 0, 'E5', 1.5], [0, 1.5, 'C#5', 0.5], [0, 2, 'B4', 0.5], [0, 2.5, 'C#5', 1.5],
		[1, 0.5, 'A4', 0.5], [1, 1, 'C#5', 1], [1, 2, 'G#4', 2],
		[2, 0.5, 'A4', 0.5], [2, 1, 'C#5', 0.5], [2, 1.5, 'E5', 0.5], [2, 2, 'F#5', 1], [2, 3, 'E5', 1],
		[3, 0, 'D5', 0.5], [3, 0.5, 'B4', 1.5], [3, 2.5, 'A4', 1.5],
		[4, 0, 'E5', 1], [4, 1, 'B4', 0.5], [4, 1.5, 'C#5', 1.5],
		[5, 0, 'F#5', 1.5], [5, 2, 'E5', 0.5], [5, 2.5, 'A4', 1.5],
		[6, 0, 'D5', 0.5], [6, 0.5, 'C#5', 0.5], [6, 1, 'B4', 0.5], [6, 1.5, 'F#4', 1], [6, 3, 'A4', 1],
		[7, 0, 'B4', 1], [7, 1, 'G#4', 2.5],
	],
	// the free spins' over F: bouncier, with pick-ups
	F: [
		[0, 0, 'E4', 0.5], [0, 0.5, 'A4', 0.5], [0, 1, 'C#5', 0.5], [0, 1.5, 'B4', 0.5], [0, 2, 'C#5', 1], [0, 3.5, 'E5', 0.5],
		[1, 0, 'C#5', 1], [1, 1, 'A4', 0.5], [1, 1.5, 'G#4', 1.5],
		[2, 0, 'F#4', 0.5], [2, 0.5, 'A4', 0.5], [2, 1, 'D5', 0.5], [2, 1.5, 'C#5', 0.5], [2, 2, 'D5', 1], [2, 3.5, 'F#5', 0.5],
		[3, 0, 'E5', 1.5], [3, 2, 'B4', 0.5], [3, 2.5, 'D5', 1.5],
		[4, 0, 'C#5', 0.5], [4, 0.5, 'E5', 0.5], [4, 1, 'E5', 0.5], [4, 1.5, 'C#5', 0.5], [4, 2, 'B4', 1], [4, 3, 'A4', 1],
		[5, 0.5, 'G#4', 0.5], [5, 1, 'A4', 0.5], [5, 1.5, 'C#5', 1], [5, 3, 'E5', 1],
		[6, 0, 'D5', 0.5], [6, 0.5, 'C#5', 0.5], [6, 1, 'B4', 0.5], [6, 1.5, 'A4', 0.5], [6, 2, 'F#4', 1.5],
		[7, 0, 'G#4', 1], [7, 1.5, 'B4', 0.5], [7, 2, 'D5', 0.5], [7, 2.5, 'E5', 1.5],
	],
	// the big win's over W: a bouncy hook round C# E F#, twice, the second time home
	W: [
		[0, 0, 'C#5', 0.5], [0, 0.5, 'E5', 0.5], [0, 1, 'F#5', 0.5], [0, 1.5, 'E5', 1], [0, 3, 'C#5', 0.5], [0, 3.5, 'E5', 0.5],
		[1, 0, 'D5', 0.5], [1, 0.5, 'B4', 0.5], [1, 1, 'G#4', 1], [1, 2.5, 'B4', 0.5], [1, 3, 'D5', 1],
		[2, 0, 'C#5', 0.5], [2, 0.5, 'A4', 0.5], [2, 1, 'C#5', 0.5], [2, 1.5, 'E5', 1.5], [2, 3.5, 'F#5', 0.5],
		[3, 0, 'E5', 0.5], [3, 0.5, 'C#5', 0.5], [3, 1, 'A4', 1], [3, 2.5, 'F#4', 0.5], [3, 3, 'A4', 1],
		[4, 0, 'C#5', 0.5], [4, 0.5, 'E5', 0.5], [4, 1, 'F#5', 0.5], [4, 1.5, 'E5', 1], [4, 3, 'C#5', 0.5], [4, 3.5, 'E5', 0.5],
		[5, 0, 'E5', 0.5], [5, 0.5, 'C#5', 0.5], [5, 1, 'B4', 1], [5, 2.5, 'G#4', 0.5], [5, 3, 'B4', 1],
		[6, 0, 'A4', 0.5], [6, 0.5, 'C#5', 0.5], [6, 1, 'F#5', 1], [6, 2, 'E5', 0.5], [6, 2.5, 'C#5', 0.5], [6, 3, 'A4', 1],
		[7, 0, 'B4', 0.5], [7, 0.5, 'C#5', 0.5], [7, 1, 'D5', 0.5], [7, 1.5, 'E5', 1.5], [7, 3.5, 'E4', 0.5],
	],
	// F again: the pick-ups moved, a new end
	F2: [
		[0, 0.5, 'A4', 0.5], [0, 1, 'C#5', 0.5], [0, 1.5, 'E5', 0.5], [0, 2, 'C#5', 1],
		[1, 0, 'E5', 0.5], [1, 0.5, 'C#5', 0.5], [1, 1, 'A4', 1], [1, 2.5, 'G#4', 1.5],
		[2, 0.5, 'F#4', 0.5], [2, 1, 'A4', 0.5], [2, 1.5, 'C#5', 0.5], [2, 2, 'E5', 1], [2, 3, 'D5', 1],
		[3, 0, 'B4', 1], [3, 1, 'A4', 0.5], [3, 1.5, 'B4', 2],
		[4, 0, 'E4', 0.5], [4, 0.5, 'A4', 0.5], [4, 1, 'C#5', 0.5], [4, 1.5, 'B4', 0.5], [4, 2, 'C#5', 1], [4, 3.5, 'E5', 0.5],
		[5, 0, 'C#5', 1], [5, 1, 'A4', 0.5], [5, 1.5, 'G#4', 1.5],
		[6, 0.5, 'F#4', 0.5], [6, 1, 'B4', 0.5], [6, 1.5, 'D5', 0.5], [6, 2, 'C#5', 0.5], [6, 2.5, 'B4', 1.5],
		[7, 0, 'B4', 0.5], [7, 0.5, 'G#4', 0.5], [7, 1, 'E4', 2],
	],
	// over C in the free spins: slower, singing
	C: [
		[0, 0.5, 'C#5', 0.5], [0, 1, 'E5', 1.5], [0, 3, 'C#5', 1],
		[1, 0, 'A4', 0.5], [1, 0.5, 'F#4', 1.5], [1, 2.5, 'A4', 0.5], [1, 3, 'C#5', 1],
		[2, 0, 'B4', 1], [2, 1, 'C#5', 0.5], [2, 1.5, 'E5', 1], [2, 3, 'G#4', 1],
		[3, 0, 'A4', 0.5], [3, 0.5, 'B4', 0.5], [3, 1, 'D5', 1.5], [3, 3, 'F#5', 0.5], [3, 3.5, 'E5', 0.5],
		[4, 0, 'E5', 1], [4, 1, 'C#5', 0.5], [4, 1.5, 'A4', 1], [4, 3, 'G#4', 1],
		[5, 0, 'F#4', 1], [5, 1.5, 'A4', 0.5], [5, 2, 'C#5', 0.5], [5, 2.5, 'E5', 1.5],
		[6, 0, 'D5', 1], [6, 1, 'C#5', 0.5], [6, 1.5, 'B4', 0.5], [6, 2, 'F#4', 2],
		[7, 0, 'A4', 1], [7, 1, 'B4', 2],
	],
}; // prettier-ignore

// the piano's ways of playing a bar, part by part: [beat, strength] of its chords
const COMP = [
	// on one, a lighter one on the and of two
	[[0, 1], [1.5, 0.55]],
	// on one, and a push into three
	[[0, 1], [2.5, 0.6]],
	// once, on one
	[[0, 1]],
	// on the and of one and on three, lazily
	[[0.5, 0.9], [2, 0.65]],
];

// One piece of music: `parts` [chords, tune, how] eight bars each, at `bpm`. how: lead (who plays the
// tune: 'kalimba', 'piano', 'both'), drums ('none', 'light', 'full'), pizz (little plucked hops
// answering the tune), arps (the piano broken up in 8ths instead of its chords) and flakes (kalimba
// notes falling here and there).
function piece({ bpm, swingAmount, parts }) {
	const beat = 60 / bpm;
	const bars = parts.length * 8;
	const loop = bars * 4 * beat;
	const T = swing(beat, swingAmount);
	const music = new Mix(loop + 4);
	const drums = new Mix(loop + 2);
	const kicks = [];
	const chordAt = (bar) => PROG[parts[Math.floor((bar % bars) / 8)][0]][bar % 8];
	const g = () => rr(0.85, 1.05);

	parts.forEach(([progName, tuneName, how], p) => {
		const first = p * 8;
		const comp = COMP[p % COMP.length];
		for (let b = 0; b < 8; b++) {
			const bar = first + b;
			const [bassName, voicing] = chordAt(bar);
			const root = n(bassName);
			const chord = notes(voicing);
			const nextRoot = n(chordAt(bar + 1)[0]);
			const quiet = how.drums === 'none' || (how.intro && b < 2);

			// the piano: its chords rolled up from the bottom, or broken into soft 8ths
			if (how.arps) {
				const pattern = b % 2 ? [3, 2, 1, 2, 0, 1, 2, 1] : [0, 1, 2, 3, 2, 1, 3, 2];
				pattern.forEach((k, e) => {
					if (e === 7 && b % 4 === 3) return;
					music.add(piano(chord[k], 0.9 * beat, { velocity: 0.35 }), T(bar, e * 0.5), { gain: (e % 2 ? 0.06 : 0.075) * g(), pan: -0.3 + 0.2 * k, send: 0.25 }); // prettier-ignore
				});
			} else {
				// each chord left ringing (as with the pedal down) until the next, the last to the bar's end, so
				// nothing stops dead; the piano still dies away by itself
				const pattern = b === 7 && !quiet ? COMP[0] : comp;
				pattern.forEach(([pos, weight], k) => {
					const hold = (pattern[k + 1]?.[0] ?? 4) - pos + 0.1;
					const velocity = 0.3 + 0.12 * rand();
					chord.forEach((m, j) => music.add(piano(m, hold * beat, { velocity }), T(bar, pos) + j * rr(0.012, 0.02), { gain: 0.11 * weight * g(), pan: -0.3 + (0.6 * j) / 3, send: 0.25 })); // prettier-ignore
				});
			}

			// the bass: one note a bar where it's quiet, ringing out, else the root, its fifth (or the octave) and
			// a step into the next
			if (quiet || how.drums === 'light') {
				music.add(upright(root, (b % 2 ? 3.5 : 4) * beat), T(bar, 0), { gain: 0.48 * g(), send: 0.04 });
				if (b % 2) music.add(upright(nextRoot + (nextRoot > root ? -2 : 2), 0.45 * beat), T(bar, 3.5), { gain: 0.26, send: 0.04 });
			} else {
				const second = b % 2 ? (root + 7 > n('E3') ? root - 5 : root + 7) : root + 12;
				const at = b % 4 === 1 ? 2.5 : 2;
				music.add(upright(root, 1.6 * beat), T(bar, 0), { gain: 0.48 * g(), send: 0.04 });
				music.add(upright(second, 1.1 * beat), T(bar, at), { gain: 0.36 * g(), send: 0.04 });
				if (nextRoot !== root) music.add(upright(nextRoot + (nextRoot > root ? -1 : 1), 0.4 * beat), T(bar, 3.5), { gain: 0.26 * g(), send: 0.04 }); // prettier-ignore
			}

			// the drums: a soft kick, brushes on two and four, a shaker on the 8ths; a fill at each part's end
			if (!quiet) {
				const light = how.drums === 'light';
				const fill = b === 7;
				const kick = light ? (b % 2 ? [0] : [0, 2.5]) : b % 4 === 3 ? [0, 1.5, 2.5] : b % 2 ? [0, 2.75] : [0, 2.5];
				for (const pos of kick) {
					const t = T(bar, pos);
					drums.add(kickDrum(), t, { gain: (pos ? 0.3 : 0.38) * g(), send: 0.02 });
					kicks.push(t);
				}
				if (!light) {
					for (const pos of fill ? [1, 3, 3.5] : [1, 3]) drums.add(brushSlap(), T(bar, pos), { gain: (pos % 1 ? 0.06 : 0.12) * g(), pan: 0.05, send: 0.18 }); // prettier-ignore
					if (b % 2) drums.add(brushSlap(0.08), T(bar, 1.75), { gain: 0.035, pan: 0.05, send: 0.15 });
					if (fill) drums.add(rim(), T(bar, 3.75), { gain: 0.06, pan: 0.2, send: 0.15 });
				}
				for (let e = 0; e < 8; e += light ? 2 : 1) drums.add(shaker(), T(bar, e * 0.5), { gain: (e % 2 ? 0.014 : 0.022) * g(), pan: 0.35, send: 0.05 }); // prettier-ignore
			}

			// pizzicato: two little hops up the chord, answering the tune, every other bar
			if (how.pizz && b % 2 === 1) {
				const [a, c] = b % 4 === 1 ? [1, 3] : [2, 0];
				music.add(pizz(chord[a]), T(bar, 2.5), { gain: 0.11 * g(), pan: -0.4, send: 0.2 });
				music.add(pizz(chord[c] + (c === 0 ? 12 : 0)), T(bar, 3), { gain: 0.1 * g(), pan: -0.4, send: 0.2 });
			}

			// flakes: two or three kalimba notes from the chord an octave up, here and there off the beat
			if (how.flakes) {
				const spots = [0.5, 1, 1.5, 2.5, 3, 3.5].filter(() => rand() < 0.4).slice(0, 3);
				for (const pos of spots) music.add(kalimba(pick(chord) + 12, 0.7), T(bar, pos), { gain: 0.1 * g(), pan: rr(-0.5, 0.5), send: 0.3 }); // prettier-ignore
			}
		}

		// the tune
		if (tuneName) {
			for (const [bar, pos, name, beats] of TUNES[tuneName]) {
				const m = n(name);
				const t = T(first + bar, pos);
				const v = g();
				if (how.lead === 'kalimba' || how.lead === 'both')
					music.add(kalimba(m, Math.min(0.9, beats * beat + 0.3)), t, { gain: (how.lead === 'both' ? 0.17 : 0.24) * v, pan: 0.15, send: 0.28 }); // prettier-ignore
				if (how.lead === 'piano' || how.lead === 'both')
					music.add(piano(m, beats * beat * 0.9, { velocity: 0.6 }), t, { gain: (how.lead === 'both' ? 0.16 : 0.22) * v, pan: -0.1, send: 0.25 }); // prettier-ignore
				if (how.echo && beats >= 1.5) music.add(pizz(m - 12), t + beats * beat * 0.5, { gain: 0.06, pan: -0.45, send: 0.2 }); // prettier-ignore
			}
		}
	});

	return master(music.render({ reverb: CABIN, loop }), drums.render({ reverb: { ...CABIN, wet: 1.5, tail: 1 }, loop }), { loop, kicks }); // prettier-ignore
}

// The base game, 80 BPM, 48 bars (2:24): A (the kalimba, coming in after two bars without drums), B (the
// piano singing, the pizzicato hopping), A again (both together, the tune changed), C (no tune: the
// piano broken up, flakes of kalimba, the drums light), B again (the piano, changed), A the last time
// (the kalimba, thinning out, the pizzicato echoing it), round to the top.
const bgmMain = () =>
	piece({
		bpm: 80,
		swingAmount: 0.6,
		parts: [
			['A', 'A', { lead: 'kalimba', drums: 'full', intro: true }],
			['B', 'B', { lead: 'piano', drums: 'full', pizz: true }],
			['A', 'A2', { lead: 'both', drums: 'full' }],
			['C', null, { drums: 'light', arps: true, flakes: true }],
			['B', 'B2', { lead: 'piano', drums: 'full', pizz: true }],
			['A', 'A3', { lead: 'kalimba', drums: 'full', echo: true }],
		],
	});

// The free spins, 88 BPM, 32 bars (1:27): the same cabin a little livelier, home in A first; a bouncier
// tune on the kalimba and the piano together, a singing one on the piano over C, the bouncy one changed,
// then the piano broken up and flakes of kalimba.
const bgmFreespin = () =>
	piece({
		bpm: 88,
		swingAmount: 0.58,
		parts: [
			['F', 'F', { lead: 'both', drums: 'full', pizz: true }],
			['C', 'C', { lead: 'piano', drums: 'full', pizz: true }],
			['F', 'F2', { lead: 'kalimba', drums: 'full', echo: true }],
			['C', null, { drums: 'light', arps: true, flakes: true }],
		],
	});

// The big win's (and a big bonus total's, 2026-12-10: they counted up in silence; Engine: "bad sound
// design"), 104 BPM, 8 bars (18 s, looping): the cabin band celebrating, the kalimba and the piano on a
// bouncy hook together, the pizzicato hopping, kalimba flakes and the drums full from the first beat. The
// game's music fades out under it and back in after (winMusic.ts).
const bgmBigwin = () =>
	piece({
		bpm: 104,
		swingAmount: 0.56,
		parts: [['W', 'W', { lead: 'both', drums: 'full', pizz: true, flakes: true }]],
	});

// ---------------------------------------------------------------------------------------------
// sprite

// the music, in a sprite of its own (music.*), loaded after the effects so they're ready first. A notch
// louder since 2026-12-10 (was -26 / -25), as are the frequent effects: the game was quiet.
const MUSIC = {
	bgm_main: { level: -25, peak: 0.95, loop: true, render: bgmMain },
	bgm_freespin: { level: -24, peak: 0.95, loop: true, render: bgmFreespin },
	bgm_bigwin: { level: -22, peak: 0.95, loop: true, render: bgmBigwin },
};

// level: loudest 400 ms RMS to aim for (dBFS); peak: ceiling. 2026-12-10 the frequent effects went up
// 2-3 dB (the spin, the reels' landing, the wins and the winners going, the buttons): next to the music
// the game was quiet.
const SOUNDS = {
	sfx_btn_general: { level: -29, peak: 0.5, render: btnGeneral },
	sfx_btn_spin: { level: -23, peak: 0.75, render: btnSpin },
	sfx_multiplier_landing: { level: -21, render: bigLanding },
	sfx_snowman_land: { level: -22, peak: 0.85, render: snowmanLand },
	sfx_bird_chirp: { level: -27, peak: 0.5, render: birdChirp },
	sfx_bird_chirp_2: { level: -29, peak: 0.45, render: birdTeacher },
	sfx_bird_chirp_3: { level: -29, peak: 0.45, render: birdTsit },
	sfx_winlevel_small: { level: -21, peak: 0.85, render: winSmall },
	sfx_winlevel_end: { level: -18, peak: 0.85, render: winEnd },
	sfx_win_banner: { level: -22, peak: 0.7, render: winBanner },
	sfx_scatter_win_v2: { level: -21, render: bonusWon },
	// (only thumps since their hums went, so quieter: a thump alone at -20 booms)
	sfx_superfreespin: { level: -25, render: superFreeSpin },
	sfx_snow_gale_in: { level: -25, render: snowGale({ rise: 0.75, fall: 0.6, band: [280, 1100, 500], pan: [-0.7, 0.6] }) },
	sfx_snow_gale_out: { level: -27, render: snowGale({ rise: 0.15, fall: 0.9, band: [700, 950, 320], pan: [0, 0.8] }) },
	jng_intro_fs: { level: -25, render: jingle },
	sfx_youwon_panel: { level: -25, render: youWon },
	sfx_ice_block_land: { level: -24, peak: 0.5, render: iceBlockLand },
	sfx_ice_crack: { level: -19, render: iceCrack },
	sfx_multiplier_add: { level: -23, render: multiplierAdd },
	sfx_multiplier_times: { level: -21, render: multiplierTimes },
	sfx_multiplier_win: { level: -20, render: multiplierWin },
};
for (let k = 1; k <= 5; k++) {
	SOUNDS[`sfx_reel_stop_${k}`] = { level: -27, peak: 0.8, render: reelStop(k) };
	SOUNDS[`sfx_scatter_stop_${k}`] = { level: -21 + 0.5 * (k - 1), render: scatterStop(k) };
	SOUNDS[`sfx_symbols_vanish_${k}`] = { level: -22 + 0.3 * (k - 1), peak: 0.85, render: symbolsVanish(k) };
	// (soft: they come ten a second)
	SOUNDS[`sfx_win_tick_${k}`] = { level: -33, peak: 0.6, render: winTick(k) };
	SOUNDS[`sfx_bigwin_tier_${k}`] = { level: -19 + 0.4 * (k - 1), peak: 0.85, render: tierSting(k) };
}
for (let n = 1; n <= 3; n++) {
	SOUNDS[`sfx_anticipation_${n}`] = { level: -28 + 0.5 * (n - 1), peak: 0.6, render: anticipation(n) };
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

// share of the energy above 3 kHz (the user hears that as shrill), and for loops how even they are:
// the quietest, middle and loudest of their one-second RMS levels
function stats({ L, R }, loop) {
	const mono = new Float32Array(L.length);
	for (let i = 0; i < L.length; i++) mono[i] = (L[i] + R[i]) * 0.5;
	let all = 0;
	for (let i = 0; i < mono.length; i++) all += mono[i] * mono[i];
	const high = filter(filter(mono.slice(), 'hp', 3000), 'hp', 3000);
	let hi = 0;
	for (let i = 0; i < high.length; i++) hi += high[i] * high[i];
	let text = `>3k ${((100 * hi) / Math.max(all, 1e-12)).toFixed(1).padStart(4)}%`;
	if (loop) {
		const secs = [];
		for (let s = 0; s + SR <= mono.length; s += SR) {
			let e = 0;
			for (let i = s; i < s + SR; i++) e += L[i] * L[i] + R[i] * R[i];
			secs.push(10 * Math.log10(Math.max(e / (2 * SR), 1e-12)));
		}
		secs.sort((a, b) => a - b);
		const at = (p) => secs[Math.min(secs.length - 1, Math.floor(p * secs.length))].toFixed(1);
		text += `  1s RMS ${at(0)} / ${at(0.5)} / ${at(1)} dB`;
	}
	return text;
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
const blender = (here, ...args) =>
	execFileSync(BLENDER, ['-b', '--factory-startup', '--python', path.join(here, 'sound-io.py'), '--', ...args], {
		stdio: ['ignore', 'ignore', 'inherit'],
	});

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
	const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'cold-snap-sounds-'));
	const spriteWav = path.join(tmp, 'sprite.wav');
	fs.writeFileSync(spriteWav, wav(L, R));
	for (const ext of FORMATS) fs.rmSync(path.join(outDir, `${base}.${ext}`), { force: true });
	blender(here, 'encode', spriteWav, outDir, base);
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
			const { render, loop = false, level, peak = 0.6, silent } = table[name];
			if (silent) {
				rendered.push({ name, loop, audio: { L: new Float32Array(len(silent)), R: new Float32Array(len(silent)) } });
				console.log(`${name.padEnd(28)} ${silent.toFixed(2).padStart(6)}s  silent (music placeholder)`);
				continue;
			}
			seed(hash(name));
			let audio = render();
			if (!loop) audio = trimTail(audio);
			const g = Math.min(Math.pow(10, (level - loudness(audio)) / 20), peak / peakOf(audio));
			for (const ch of [audio.L, audio.R]) for (let i = 0; i < ch.length; i++) ch[i] *= g;
			rendered.push({ name, loop, audio });
			console.log(
				`${name.padEnd(28)} ${(audio.L.length / SR).toFixed(2).padStart(6)}s  level ${loudness(audio).toFixed(1).padStart(6)} dB  peak ${peakOf(audio).toFixed(2)}  ${stats(audio, loop)}`,
			);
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
	// the sample game's mp3 and ac3 are gone (Ogg and M4A cover every browser)
	for (const ext of ['mp3', 'ac3']) fs.rmSync(path.join(outDir, `sounds.${ext}`), { force: true });
}

main();
