// @ts-nocheck (a plain Node script, not part of the game)
// Generates every sound effect of Cold Snap from code (all but the user's own sounds in art-source/sounds:
// the symbols' pop, pitched here, the win's Pop Win, the frozen snowman's Hit Pop and the bonus's
// Sparkle Pop), under the names the game plays (src/game/sound.ts). The music stays silent placeholders (1 s of silence each, so its
// hooks stay in place for real music later; the user, 2026-12-04: "rework all sounds but not music").
//
//   node scripts/generate-sounds.mjs                  (run from apps/icy-wind; pnpm sounds)
//   node scripts/generate-sounds.mjs --preview <dir>  (also writes each sound as <dir>/<name>.wav)
//   node scripts/generate-sounds.mjs --dry ...        (only renders: no sprite written)
//   node scripts/generate-sounds.mjs --only <text>    (renders only the names holding <text>)
//
// Writes static/assets/audio/sounds.{ogg,m4a} + sounds.json (Ogg for most browsers, M4A for Safari).
// ffmpeg isn't installed, so the encoding is done by Blender's own FFmpeg (scripts/sound-io.py;
// BLENDER=<path to blender.exe> if it isn't the Steam one). Each sound is seeded by its name, so
// changing one recipe leaves the others as they were.
//
// The game is a snowy mountain top in a cold snap: ice, snow, frost and a snowman. Its effects are ice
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


// A crystal struck softly. Cold Snap's own (2026-12-04, the user, twice: "the sounds feel too hollow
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

// Powder glittering as it settles: sparse tiny grains of soft high noise around `centre` Hz (a
// sparkle, not a hiss and not a note), rising in and dying away over `dur`
const sparkle = (dur = 0.4, centre = 4800, density = 150) => {
	const out = new Float32Array(len(dur));
	const grain = len(0.006);
	for (let g = Math.round(dur * density); g > 0; g--) {
		const o = Math.floor(rand() * (out.length - grain));
		const a = rr(0.3, 1);
		for (let i = 0; i < grain; i++) out[o + i] += (rand() * 2 - 1) * a * Math.sin((Math.PI * i) / grain);
	}
	filter(out, 'bp', centre, 1.2);
	return norm(env(out, (t) => smooth(0, 0.04, t) * ex(t, dur * 0.75)));
};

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

// playback rates: below 1 slower, so deeper (and a little longer), as a tape slowed down. land: the
// reels' (about 9 semitones down); hit: the winners going, from `from` bending up to `to` within
// `bend` seconds of the pop
const POP = { land: 0.6, hit: { from: 0.5, to: 0.58, bend: 0.03 }, spin: { from: 1.2, to: 1.45, bend: 0.025 } };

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
// to ~1250), a quick soft swish falling under it as the board's symbols drop away (airy noise, its band
// sliding down from ~2.6 kHz to ~800 Hz over a quarter second) and the faintest glint of powder after it.
// Dry, nothing held or humming; gone by ~0.4 s.
const btnSpin = () =>
	dry(
		(mx) => {
			mx.add(popAt(POP.spin.from, POP.spin.to, POP.spin.bend), 0, { gain: 1, send: 0 });
			const swish = filter(noise(0.36), 'bp', (t) => 800 + 1800 * Math.exp(-t / 0.1), 1.1);
			mx.add(norm(env(swish, (t) => smooth(0, 0.015, t) * ex(t, 0.3))), 0.015, { gain: 0.5, send: 0 });
			mx.add(sparkle(0.25, 5200, 90), 0.06, { gain: 0.06, send: 0 });
		},
		{ top: 7500 },
	);

// A reel's symbols landing, and each reel's first symbol tumbling in (TumbleBoard): the user's pop
// (2026-12-04: "i have this pop sound that i want as the symbols land sound but can u make it deeper"),
// played slower so it is deeper (POP.land: ~860 Hz down to ~520), each reel's a hair apart in pitch so
// five in a row don't sound machine-made, from the left to the right of the board. (Was a snow thud
// after the user's reference video, before that Crystal Hollows' stone drop.)
const REEL_PITCH = [1.04, 0.97, 1.02, 0.95, 1.0];
const reelStop = (k) => () =>
	dry(
		(mx) => {
			mx.add(popAt(POP.land * REEL_PITCH[k - 1]), 0, { gain: 1, pan: -0.32 + 0.16 * (k - 1), send: 0 });
		},
		{ top: 7500 },
	);

// The winners going (their hits flash and they're gone): the same pop changed slightly (the user,
// 2026-12-04: "reuse that sound as the hit sound but change it slightly"): bending up as it goes
// (POP.hit), like a bubble bursting, a little deeper than the land's (then "make the symbol hit pop
// deeper sounding": ~440 Hz bending to ~510, was ~600 to ~700). (Was a burst of powder snow.)
const symbolsVanish = () =>
	dry(
		(mx) => {
			mx.add(popAt(POP.hit.from, POP.hit.to), 0, { gain: 1, send: 0 });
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

// a big win's count-up done: the A major chord struck on crystals and a soft thump (no hum)
const winEnd = () =>
	dry(
		(mx) => {
			mx.add(thump(0.4, 90, 42), 0, { gain: 0.45, send: 0.2 });
			notes('A4 C#5 E5 A5').forEach((m, k) =>
				mx.add(crystal(m, { dur: 2, bright: 0.5 }), k * 0.035, { gain: 0.35, pan: -0.3 + 0.2 * k, send: 0.55 }),
			);
		}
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
// sprite

// the music: silent placeholders, 1 s each (not reworked: the user, "rework all sounds but not music")
const MUSIC = [
	'bgm_main',
	'bgm_freespin',
	'bgm_winlevel_big',
	'bgm_winlevel_superwin',
	'bgm_winlevel_mega',
	'bgm_winlevel_epic',
	'bgm_winlevel_max',
];

// level: loudest 400 ms RMS to aim for (dBFS); peak: ceiling
const SOUNDS = {
	sfx_btn_general: { level: -31, peak: 0.45, render: btnGeneral },
	sfx_btn_spin: { level: -25, peak: 0.7, render: btnSpin },
	sfx_multiplier_landing: { level: -21, render: bigLanding },
	sfx_snowman_land: { level: -22, peak: 0.85, render: snowmanLand },
	sfx_winlevel_small: { level: -23, render: winSmall },
	sfx_symbols_vanish: { level: -24, peak: 0.8, render: symbolsVanish },
	sfx_winlevel_end: { level: -19, render: winEnd },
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
for (const name of MUSIC) SOUNDS[name] = { silent: 1, loop: true };
for (let k = 1; k <= 5; k++) {
	SOUNDS[`sfx_reel_stop_${k}`] = { level: -28, peak: 0.85, render: reelStop(k) };
	SOUNDS[`sfx_scatter_stop_${k}`] = { level: -21 + 0.5 * (k - 1), render: scatterStop(k) };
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

function main() {
	const here = path.dirname(fileURLToPath(import.meta.url));
	const outDir = path.resolve(here, '../static/assets/audio');
	const previewIndex = process.argv.indexOf('--preview');
	const previewDir = previewIndex > -1 ? path.resolve(process.argv[previewIndex + 1]) : undefined;
	if (previewDir) fs.mkdirSync(previewDir, { recursive: true });
	// --only <text>: renders just the sounds whose names hold it (to try a recipe), writes no sprite
	const onlyIndex = process.argv.indexOf('--only');
	const only = onlyIndex > -1 ? process.argv[onlyIndex + 1] : undefined;

	const rendered = [];
	for (const name of Object.keys(SOUNDS).sort()) {
		if (only && !name.includes(only)) continue;
		const { render, loop = false, level, peak = 0.6, silent } = SOUNDS[name];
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
	if (process.argv.includes('--dry') || only) return;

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
	blender(here, 'encode', spriteWav, outDir);
	fs.rmSync(tmp, { recursive: true, force: true });
	for (const ext of FORMATS) {
		if (!fs.existsSync(path.join(outDir, `sounds.${ext}`))) throw new Error(`sounds.${ext} wasn't written`);
	}
	// the sample game's mp3 and ac3 are gone (Ogg and M4A cover every browser)
	for (const ext of ['mp3', 'ac3']) fs.rmSync(path.join(outDir, `sounds.${ext}`), { force: true });

	const names = Object.keys(sprite);
	const json = [
		'{',
		'\t"sprite": {',
		names
			.map((name) => `\t\t"${name}": [${sprite[name].map((v) => (typeof v === 'number' ? +v.toFixed(3) : v)).join(', ')}]`)
			.join(',\n'),
		'\t},',
		'\t"src": [',
		FORMATS.map((ext) => `\t\t"./assets/audio/sounds.${ext}"`).join(',\n'),
		'\t],',
		'\t"config": {',
		names.map((name) => `\t\t"${name}": { "volume": 1 }`).join(',\n'),
		'\t}',
		'}',
		'',
	].join('\n');
	fs.writeFileSync(path.join(outDir, 'sounds.json'), json);
	console.log(`\n${names.length} sounds, ${(cursor / 1000).toFixed(0)} s sprite -> ${FORMATS.map((ext) => `sounds.${ext}`).join(', ')}`);
}

main();
