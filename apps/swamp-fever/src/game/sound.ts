import { createSound } from 'utils-sound';

// The two audio sprites (static/assets/audio) scripts/generate-sounds.mjs makes. Most of the sounds are Mushroom Maniacs'
// (the user, 2026-12-22: "use the same sounds as in mushroom maniacs"), played at its moments; the frog WILD (FrogWild)
// comes down and grows with its WILD's spawning and the first reel's landing, and his multiplier goes up with its. This
// game's own, made with ElevenLabs (the user, 2026-12-23: "now with eleven labs make sounds for the frog when he grabs the
// fly and eats it, also make a music thats similar to the mushroom maniac one but more swampy,lofi"), are the frog's as he
// catches a fly (his tongue on it, his mouth shutting on it, the gulp) and the song.

// the song plays all the time, through the free spins and the big wins too
export type MusicName = 'bgm_main';

// a win counting up ticks (winSounds), a step higher each; a big win's name comes with its level's (Win)
export type WinTickSoundName = `sfx_win_tick_${1 | 2 | 3 | 4 | 5}`;
export type BigWinSoundName = `sfx_bigwin_tier_${1 | 2 | 3 | 4 | 5}`;

export type SoundEffectName =
	| 'sfx_btn_general'
	| 'sfx_btn_spin'
	| `sfx_reel_stop_${1 | 2 | 3 | 4 | 5}`
	| `sfx_scatter_stop_${1 | 2 | 3 | 4 | 5}`
	| 'sfx_winlevel_small'
	| 'sfx_scatter_win_v2'
	| 'sfx_superfreespin'
	| 'jng_intro_fs'
	| 'sfx_youwon_panel'
	| 'sfx_winlevel_end'
	| 'sfx_wild_spawn'
	| 'sfx_multiplier_up'
	| `sfx_frog_${'grab' | 'bite' | 'gulp'}`
	| WinTickSoundName
	| BigWinSoundName;

export type SoundName = MusicName | SoundEffectName;

const sound = createSound<SoundName>();

export { sound };
