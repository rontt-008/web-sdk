import { createSound } from 'utils-sound';

// Every name here is in static/assets/audio, made by scripts/generate-sounds.mjs (`pnpm sounds`): the
// effects synthesised (ice, crystals, soft thumps; the spin after the user's reference video; the reels'
// drop and the winners going the user's pop, each win their Pop Win, the frozen snowman landing their
// Hit Pop, getting the bonus their Sparkle Pop) in sounds.*; the music (bgm_main, bgm_freespin: winter
// lo-fi; bgm_bigwin, the big win's) in a sprite of its own, music.*.
export type MusicName = 'bgm_main' | 'bgm_freespin' | 'bgm_bigwin';

// the winners going (sfx_symbols_vanish_k: the k-th win in a row of a spin, a step higher each), a win
// counting up (sfx_win_tick_k, a step higher each), a big win's level slamming in (BIG 1 ... MAX 5)
type Five = 1 | 2 | 3 | 4 | 5;
export type VanishSoundName = `sfx_symbols_vanish_${Five}`;
export type WinTickSoundName = `sfx_win_tick_${Five}`;
export type BigWinTierSoundName = `sfx_bigwin_tier_${Five}`;

export type SoundEffectName =
	| 'jng_intro_fs'
	| 'sfx_btn_general'
	| 'sfx_btn_spin'
	| 'sfx_multiplier_landing'
	| 'sfx_snowman_land'
	| 'sfx_bird_chirp'
	| 'sfx_bird_chirp_2'
	| 'sfx_bird_chirp_3'
	| 'sfx_reel_stop_1'
	| 'sfx_reel_stop_2'
	| 'sfx_reel_stop_3'
	| 'sfx_reel_stop_4'
	| 'sfx_reel_stop_5'
	| 'sfx_scatter_stop_1'
	| 'sfx_scatter_stop_2'
	| 'sfx_scatter_stop_3'
	| 'sfx_scatter_stop_4'
	| 'sfx_scatter_stop_5'
	// an anticipated reel waiting (Anticipation): frost crackling, the 1st, 2nd and 3rd of a spin each a
	// step higher
	| 'sfx_anticipation_1'
	| 'sfx_anticipation_2'
	| 'sfx_anticipation_3'
	| 'sfx_scatter_win_v2'
	| 'sfx_superfreespin'
	| 'sfx_snow_gale_in'
	| 'sfx_snow_gale_out'
	// a big win's (or the bonus total's) count done; a win's banner popping up (WinBanner)
	| 'sfx_winlevel_end'
	| 'sfx_win_banner'
	| 'sfx_winlevel_small'
	| VanishSoundName
	| WinTickSoundName
	| BigWinTierSoundName
	| 'sfx_youwon_panel'
	// the ice multipliers (IceBlocks, IceMultipliers): a block landing on a symbol, the blocks bursting, a
	// blue multiplier adding up in the slot, a red one multiplying it, the win and multiplier made one
	| 'sfx_ice_block_land'
	| 'sfx_ice_crack'
	| 'sfx_multiplier_add'
	| 'sfx_multiplier_times'
	| 'sfx_multiplier_win';

export type SoundName = MusicName | SoundEffectName;

const sound = createSound<SoundName>();

export { sound };
