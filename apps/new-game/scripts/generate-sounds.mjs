// @ts-nocheck (a plain Node script, not part of the game)
// Placeholder sounds: every name the game plays (src/game/sound.ts) as a simple synthesised blip, chime,
// thud or tick, so the game has sound until its own is made. The music is silent.
//
//   node scripts/generate-sounds.mjs                  (run from apps/new-game; pnpm sounds)
//   node scripts/generate-sounds.mjs --preview <dir>  (also writes each sound as <dir>/<name>.wav)
//
// Writes static/assets/audio/sounds.{ogg,m4a} + sounds.json (Ogg for most browsers, M4A for Safari).
// ffmpeg isn't installed, so the encoding is done by Blender's own FFmpeg (scripts/sound-io.py, the
// other games' copy; BLENDER=<path to blender.exe> if it isn't the Steam one).

import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const SR = 44100;
const TAU = Math.PI * 2;
const len = (sec) => Math.max(1, Math.round(sec * SR));
const clamp = (x, lo, hi) => Math.min(hi, Math.max(lo, x));
const mtof = (m) => 440 * Math.pow(2, (m - 69) / 12);
const PITCH_CLASS = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };
const n = (name) => {
	const [, letter, sharp, octave] = name.match(/^([A-G])(#?)(\d)$/);
	return mtof(12 * (Number(octave) + 1) + PITCH_CLASS[letter] + (sharp ? 1 : 0));
};
const notes = (names) => names.split(' ').map(n);

// a deterministic noise source, so each run writes the same sounds
let state = 1;
const rand = () => {
	state = (state * 1664525 + 1013904223) >>> 0;
	return state / 2 ** 32;
};

// one soft bell-ish note: a sine and a quieter octave, quick attack, exponential decay
function note(freq, dur, { decay = dur * 0.35, gain = 1, attack = 0.004 } = {}) {
	const out = new Float32Array(len(dur));
	for (let i = 0; i < out.length; i++) {
		const t = i / SR;
		const env = Math.min(1, t / attack) * Math.exp(-t / decay);
		out[i] = gain * env * (Math.sin(TAU * freq * t) + 0.3 * Math.sin(TAU * freq * 2 * t));
	}
	return out;
}

// a pitch sweep (a thud downwards, a whoosh-ish blip upwards)
function sweep(from, to, dur, { decay = dur * 0.4 } = {}) {
	const out = new Float32Array(len(dur));
	let phase = 0;
	for (let i = 0; i < out.length; i++) {
		const t = i / SR;
		const f = from * Math.pow(to / from, t / dur);
		phase += (TAU * f) / SR;
		out[i] = Math.min(1, t / 0.003) * Math.exp(-t / decay) * Math.sin(phase);
	}
	return out;
}

// a short burst of noise, low-passed by a one-pole filter
function burst(dur, { decay = dur * 0.3, smooth = 0.2 } = {}) {
	const out = new Float32Array(len(dur));
	let y = 0;
	for (let i = 0; i < out.length; i++) {
		const t = i / SR;
		y += smooth * (rand() * 2 - 1 - y);
		out[i] = Math.exp(-t / decay) * y * 3;
	}
	return out;
}

const silence = (dur) => new Float32Array(len(dur));

// lays parts out on one track: [startSeconds, buffer]
function mix(total, parts) {
	const out = new Float32Array(len(total));
	for (const [at, buf] of parts) {
		const o = len(at);
		for (let i = 0; i < buf.length && o + i < out.length; i++) out[o + i] += buf[i];
	}
	return out;
}

const arpeggio = (names, step, dur = 0.5) =>
	mix(step * (names.split(' ').length - 1) + dur, notes(names).map((f, k) => [k * step, note(f, dur)]));
const chord = (names, dur = 1.2) => mix(dur, notes(names).map((f) => [0, note(f, dur, { gain: 0.6 })]));
const ticks = (count, every, freq = 2400) =>
	mix(count * every, Array.from({ length: count }, (_, k) => [k * every, note(freq, 0.04, { decay: 0.012 })]));

const SCATTER = 'A4 C#5 E5 F#5 A5'.split(' ');
const TUMBLE = 'E5 F#5 A5 B5'.split(' ');

// name -> { render, loop }
const SOUNDS = {
	// the music: silent until the game has its own
	bgm_main: { render: () => silence(2), loop: true },
	bgm_freespin: { render: () => silence(2), loop: true },
	bgm_winlevel_big: { render: () => silence(2), loop: true },
	bgm_winlevel_superwin: { render: () => silence(2), loop: true },
	bgm_winlevel_mega: { render: () => silence(2), loop: true },
	bgm_winlevel_epic: { render: () => silence(2), loop: true },
	bgm_winlevel_max: { render: () => silence(2), loop: true },

	sfx_btn_general: { render: () => note(1200, 0.08, { decay: 0.02, gain: 0.5 }) },
	sfx_btn_spin: { render: () => sweep(500, 900, 0.12, { decay: 0.05 }) },
	...Object.fromEntries(
		[1, 2, 3, 4, 5].map((k) => [`sfx_reel_stop_${k}`, { render: () => sweep(150 - k * 4, 70, 0.14, { decay: 0.05 }) }]),
	),
	...Object.fromEntries(
		[1, 2, 3, 4, 5].map((k) => [`sfx_scatter_stop_${k}`, { render: () => note(n(SCATTER[k - 1]), 0.6, { decay: 0.18 }) }]),
	),
	sfx_symbols_landing: { render: () => note(700, 0.06, { decay: 0.015, gain: 0.5 }) },
	sfx_royals_landing: { render: () => note(900, 0.06, { decay: 0.015, gain: 0.5 }) },
	sfx_anticipation: { render: () => ticks(8, 0.25, 1800), loop: true },
	sfx_anticipation_start: { render: () => sweep(400, 1200, 0.3, { decay: 0.12 }) },
	sfx_scatter_reveal: { render: () => arpeggio('A4 E5 A5', 0.08) },
	sfx_scatter_win: { render: () => arpeggio('A4 C#5 E5 A5', 0.09) },
	sfx_scatter_win_v2: { render: () => arpeggio('A4 C#5 E5 A5', 0.09) },
	sfx_superfreespin: { render: () => arpeggio('E5 A5 C#6', 0.1, 0.8) },
	jng_intro_fs: { render: () => arpeggio('A4 C#5 E5 A5 C#6 E6', 0.1, 0.9) },
	sfx_fs_respins: { render: () => arpeggio('E5 A5', 0.1) },
	sfx_youwon_panel: { render: () => chord('A4 C#5 E5 A5') },
	sfx_winlevel_small: { render: () => arpeggio('C#5 E5', 0.07, 0.4) },
	sfx_winlevel_standard: { render: () => arpeggio('C#5 E5 A5', 0.07, 0.4) },
	sfx_winlevel_nice: { render: () => arpeggio('A4 C#5 E5 A5', 0.07, 0.5) },
	sfx_winlevel_substantial: { render: () => arpeggio('A4 C#5 E5 A5 C#6', 0.07, 0.6) },
	sfx_winlevel_end: { render: () => chord('A4 E5 A5', 1) },
	sfx_bigwin_coinloop: { render: () => ticks(8, 0.125, 2600), loop: true },
	sfx_wild_explode: { render: () => mix(0.5, [[0, burst(0.5, { decay: 0.12 })], [0, sweep(120, 50, 0.4, { decay: 0.12 })]]) },
	sfx_multiplier_landing: { render: () => note(n('E5'), 0.4, { decay: 0.1 }) },
	sfx_multiplier_update: { render: () => arpeggio('E5 A5', 0.06, 0.35) },
	sfx_multiplier_up: { render: () => sweep(600, 1200, 0.2, { decay: 0.08 }) },
	sfx_multiplier_reset: { render: () => sweep(800, 300, 0.25, { decay: 0.1 }) },
	sfx_multiplier_win: { render: () => arpeggio('A5 C#6 E6', 0.06, 0.4) },
	sfx_multiplier_combine_a: { render: () => note(n('A5'), 0.3, { decay: 0.08 }) },
	sfx_multiplier_combine_b: { render: () => note(n('C#6'), 0.3, { decay: 0.08 }) },
	sfx_multiplier_explosion_a: { render: () => burst(0.35, { decay: 0.08 }) },
	sfx_multiplier_explosion_b: { render: () => burst(0.35, { decay: 0.08, smooth: 0.3 }) },
	sfx_multiplier_explosion_c: { render: () => burst(0.35, { decay: 0.08, smooth: 0.4 }) },
	...Object.fromEntries(
		[1, 2, 3, 4].map((k) => [`tumble_win_${k}`, { render: () => note(n(TUMBLE[k - 1]), 0.35, { decay: 0.09 }) }]),
	),
};

// every sound to the same peak; a short fade at the end of one-shots so they don't click
function finish(buf, loop) {
	let peak = 0;
	for (const x of buf) peak = Math.max(peak, Math.abs(x));
	const g = peak > 0 ? 0.6 / peak : 0;
	const fade = loop ? 0 : Math.min(buf.length, len(0.01));
	for (let i = 0; i < buf.length; i++) {
		const tail = buf.length - i < fade ? (buf.length - i) / fade : 1;
		buf[i] *= g * tail;
	}
	return { L: buf, R: buf };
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

function main() {
	const here = path.dirname(fileURLToPath(import.meta.url));
	const outDir = path.resolve(here, '../static/assets/audio');
	fs.mkdirSync(outDir, { recursive: true });
	const previewIndex = process.argv.indexOf('--preview');
	const previewDir = previewIndex > -1 ? path.resolve(process.argv[previewIndex + 1]) : undefined;
	if (previewDir) fs.mkdirSync(previewDir, { recursive: true });

	// lay sounds out like audiosprite: each starts on a whole second, at least a second after the last
	const sprite = {};
	const rendered = [];
	let cursor = 0;
	for (const name of Object.keys(SOUNDS).sort()) {
		const { render, loop = false } = SOUNDS[name];
		const audio = finish(render(), loop);
		const ms = (audio.L.length / SR) * 1000;
		sprite[name] = loop ? [cursor, ms, true] : [cursor, ms];
		rendered.push({ name, audio });
		cursor = (Math.ceil((cursor + ms) / 1000) + 1) * 1000;
		if (previewDir) fs.writeFileSync(path.join(previewDir, `${name}.wav`), wav(audio.L, audio.R));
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
	for (const ext of FORMATS) fs.rmSync(path.join(outDir, `sounds.${ext}`), { force: true });
	execFileSync(
		BLENDER,
		['-b', '--factory-startup', '--python', path.join(here, 'sound-io.py'), '--', 'encode', spriteWav, outDir, 'sounds'],
		{ stdio: ['ignore', 'ignore', 'inherit'] },
	);
	fs.rmSync(tmp, { recursive: true, force: true });
	for (const ext of FORMATS) {
		if (!fs.existsSync(path.join(outDir, `sounds.${ext}`))) throw new Error(`sounds.${ext} wasn't written`);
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
		FORMATS.map((ext) => `\t\t"./assets/audio/sounds.${ext}"`).join(',\n'),
		'\t],',
		'\t"config": {',
		names.map((name) => `\t\t"${name}": { "volume": 1 }`).join(',\n'),
		'\t}',
		'}',
		'',
	].join('\n');
	fs.writeFileSync(path.join(outDir, 'sounds.json'), json);
	console.log(`${names.length} sounds, ${(cursor / 1000).toFixed(0)} s sprite -> ${FORMATS.map((ext) => `sounds.${ext}`).join(', ')}`);
}

main();
