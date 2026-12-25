import { createSound } from 'utils-sound';

// the music, in a sprite of its own (music.*): one song (an ElevenLabs lo-fi loop, scripts/generate-sounds.mjs
// SONG), played all the time, through the free spins and the big wins too (2026-12-21: the silent
// placeholders bgm_freespin and bgm_winlevel_* are gone)
export type MusicName = 'bgm_main';

// a win counting up ticks (winSounds' startWinTicks), a step higher each; a big win's name slams in with
// its level's sting (BigWin)
export type WinTickSoundName = `sfx_win_tick_${1 | 2 | 3 | 4 | 5}`;
export type BigWinTierSoundName = `sfx_bigwin_tier_${1 | 2 | 3 | 4 | 5}`;
// each reel's set landing (and its first symbol tumbling in), left to right; the winners going, a step
// higher each hit of a spin (stateGame.tumbleStep); the k-th FS symbol landing (scripts/generate-sounds.mjs)
export type ReelStopSoundName = `sfx_reel_stop_${1 | 2 | 3 | 4 | 5}`;
export type VanishSoundName = `sfx_symbols_vanish_${1 | 2 | 3 | 4 | 5}`;
export type ScatterStopSoundName = `sfx_scatter_stop_${1 | 2 | 3 | 4 | 5}`;

export type SoundEffectName =
	| 'sfx_btn_general'
	| 'sfx_btn_spin'
	| ReelStopSoundName
	| VanishSoundName
	| ScatterStopSoundName
	| 'sfx_winlevel_small'
	| 'sfx_wild_spawn'
	| 'sfx_multiplier_up'
	| 'sfx_multiplier_update'
	| 'sfx_win_merge'
	| 'sfx_scatter_win_v2'
	| 'sfx_superfreespin'
	| 'jng_intro_fs'
	| 'sfx_youwon_panel'
	| 'sfx_winlevel_end'
	| WinTickSoundName
	| BigWinTierSoundName;

export type SoundName = MusicName | SoundEffectName;

const sound = createSound<SoundName>();

export { sound };
