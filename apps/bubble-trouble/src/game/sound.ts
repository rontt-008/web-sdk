import { createSound } from 'utils-sound';

// The two audio sprites (static/assets/audio) scripts/generate-sounds.mjs makes. Most of the sounds are Swamp Fever's, played at
// its moments (the user, 2026-12-24: "same sounds"). The WILDs' as they swim off (grab) and a symbol's as it pops (grab, bite) are
// its frog's; its gulp isn't played. This game's own, made with ElevenLabs (the user, 2026-12-26: "create sounds with elevenlabs
// for the transition and the mascot hook and splash animations also the music could be similar as swampfever adn mushroom
// maniacs", with an ocean vibe), are the bubbles' over the screen (Transition), the pufferfish's (MascotSpine) and the song.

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
	| 'jng_intro_fs'
	| 'sfx_youwon_panel'
	| 'sfx_winlevel_end'
	| 'sfx_wild_spawn'
	| 'sfx_multiplier_up'
	| 'sfx_win_merge'
	| `sfx_wild_${'grab' | 'bite' | 'gulp'}`
	| 'sfx_transition'
	| `sfx_hook_${'drop' | 'bite' | 'yank'}`
	| 'sfx_splash'
	| WinTickSoundName
	| BigWinSoundName;

export type SoundName = MusicName | SoundEffectName;

const sound = createSound<SoundName>();

export { sound };
