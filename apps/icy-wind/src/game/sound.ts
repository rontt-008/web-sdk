import { createSound } from 'utils-sound';

// Every name here is in static/assets/audio, made by scripts/generate-sounds.mjs (`pnpm sounds`): the
// effects synthesised (ice, crystals, soft thumps; the spin after the user's reference video; the reels'
// drop and the winners going the user's pop, each win their Pop Win, the frozen snowman landing their
// Hit Pop, getting the bonus their Sparkle Pop), the music silent placeholders. Replace the sprite with
// real audio under the same names.
export type MusicName =
	| 'bgm_main'
	| 'bgm_freespin'
	| 'bgm_winlevel_big'
	| 'bgm_winlevel_epic'
	| 'bgm_winlevel_max'
	| 'bgm_winlevel_mega'
	| 'bgm_winlevel_superwin';

export type SoundEffectName =
	| 'jng_intro_fs'
	| 'sfx_btn_general'
	| 'sfx_btn_spin'
	| 'sfx_multiplier_landing'
	| 'sfx_snowman_land'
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
	| 'sfx_scatter_win_v2'
	| 'sfx_superfreespin'
	| 'sfx_snow_gale_in'
	| 'sfx_snow_gale_out'
	| 'sfx_winlevel_end'
	| 'sfx_winlevel_small'
	| 'sfx_symbols_vanish'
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
