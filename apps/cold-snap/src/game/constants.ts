import { quadIn } from 'svelte/easing';

import { UI_FONT_FAMILY } from 'constants-shared/fonts';

import type { RawSymbol, SymbolName, SymbolState } from './types';
import { LETTER_GLOW } from './letterGlow';
import { FREE_SPINS_ART } from './freeSpinsArt';
import { FROZEN_SNOWMAN_ART } from './frozenSnowmanArt';

// The board is 5 x 5 cells in the user's ice frame's panel (art-source/board-frame.py): rows of
// SYMBOL_SIZE (a cell's height, which the symbols are sized by) and 5 reels REEL_WIDTH apart (the panel
// is wider than it is tall under the two slots in the top ice, so the reels spread out to its sides).
// In board units; the board is drawn at the scale that fits the screen (see boardLayout in stateGame).
// (Square cells, 112, with the frame drawn ~15% narrower, were tried on 2026-12-02 and reverted.)
export const SYMBOL_SIZE = 112;
export const REEL_WIDTH = 131;

// the gray lines between the reels (ReelLines): their colour, see-through-ness, width and how far short of
// the top and bottom of the cells they stop, in board units
export const REEL_LINES = { color: 0xb4bcc8, alpha: 0.55, width: 4, inset: SYMBOL_SIZE * 0.06 };

// initial board: 5 reels of 5 rows, padded top and bottom
export const INITIAL_BOARD: RawSymbol[][] = [
	[
		{ name: 'L2' },
		{ name: 'L1' },
		{ name: 'L4' },
		{ name: 'H2' },
		{ name: 'L3' },
		{ name: 'H4' },
		{ name: 'L1' },
	],
	[
		{ name: 'H1' },
		{ name: 'L4' },
		{ name: 'L2' },
		{ name: 'H3' },
		{ name: 'L1' },
		{ name: 'L3' },
		{ name: 'L4' },
	],
	[
		{ name: 'L3' },
		{ name: 'L1' },
		{ name: 'L3' },
		{ name: 'H4' },
		{ name: 'H2' },
		{ name: 'L2' },
		{ name: 'L4' },
	],
	[
		{ name: 'H4' },
		{ name: 'H3' },
		{ name: 'L4' },
		{ name: 'L2' },
		{ name: 'L3' },
		{ name: 'H1' },
		{ name: 'L1' },
	],
	[
		{ name: 'H3' },
		{ name: 'L3' },
		{ name: 'L3' },
		{ name: 'H1' },
		{ name: 'L4' },
		{ name: 'L2' },
		{ name: 'H1' },
	],
];

export const BOARD_DIMENSIONS = { x: INITIAL_BOARD.length, y: INITIAL_BOARD[0].length - 2 };

export const BOARD_SIZES = {
	width: REEL_WIDTH * BOARD_DIMENSIONS.x,
	height: SYMBOL_SIZE * BOARD_DIMENSIONS.y,
};

// The board's nudge as Spin is pressed (boardNudge.svelte.ts, Crystal Hollows'): down `distance` (board
// units: 8% of a cell, as Crystal Hollows' 10) and back in one smooth move of durationMs (at the game's
// speed), the first `down` of it going down; a spin's own start doesn't nudge again within pressWindowMs
// of a press.
export const BOARD_NUDGE = { distance: SYMBOL_SIZE * 0.08, durationMs: 420, down: 0.3, pressWindowMs: 3000 };

// Weight in the motion (the user, 2026-12-10: "make More weight in the motion: A small board shake or
// frost pulse when the frozen snowman lands and when a multiplier lands. The multipliers punch harder as
// they merge into the win"): what lands hard jolts the board and its frame (impact.ts, boardNudge's
// boardImpact: down, springing back with a quick wobble dying away, IMPACT_MS long at the game's speed)
// and sends a pulse of frost light out from where it hit (FrostPulses). For each kind: `shake` how far
// down the board goes at most (board units; 0: it doesn't), and its pulse (in symbols, times in s):
// `ring` how far its ring of frost spreads, `width` how thick the ring starts, `flash` how big its white
// flash is, `life` how long the rings last, `shards` how many shards of ice fly out.
export const IMPACT_MS = 380;
export const IMPACTS = {
	// an ice block (its multiplier in it) landing on its cell
	block: { shake: SYMBOL_SIZE * 0.03, ring: 0.9, width: 0.08, flash: 0.4, life: 0.42, shards: 0 },
	// a multiplier landing in the multiplier slot (no jolt: only its ice lights up)
	slot: { shake: 0, ring: 0.6, width: 0.06, flash: 0.32, life: 0.36, shards: 0 },
	// a red one landing there, after its slow, held flight (ICE_BLOCK.collect.red): a small jolt
	red: { shake: SYMBOL_SIZE * 0.045, ring: 1.05, width: 0.09, flash: 0.55, life: 0.46, shards: 6 },
	// the frozen snowman landing
	snowman: { shake: SYMBOL_SIZE * 0.07, ring: 1.45, width: 0.12, flash: 0.62, life: 0.52, shards: 7 },
	// the win and the multiplier slamming together into the win they make
	merge: { shake: SYMBOL_SIZE * 0.1, ring: 2.7, width: 0.16, flash: 1.25, life: 0.62, shards: 18 },
};

export const INITIAL_SYMBOL_STATE: SymbolState = 'static';

// The reels drop (utils-slots createReelForCascading, Crystal Hollows' drop and its numbers; the user,
// 2026-12-04: "remove the between spin animation and just have a new set of symbols drop"; they used to
// spin): a spin's symbols fall out of the board, reel after reel (reelFallOutDelay ms apart, bottom row
// first, symbolFallOutInterval ms apart), and the new set drops in, reel after reel (reelFallInDelay x
// its padding), bottom row first (symbolFallInInterval ms apart), falling from rest and speeding up as if
// dropped (quadIn) into their places with no bounce of their own (their lands thump, landLead in
// stateGame). Speeds in px/ms (on average). An anticipated reel waits longer before its symbols drop
// (reelPaddingMultiplierAnticipated, ~1.7 s a reel; turbo's 7). SPIN_PACE: how many times as slow as
// Crystal Hollows' first drop; 1.5 there (its user wanted it slower). Here 2026-12-05 first 1.5 ("why
// does it take long to tumble the new symbols": ~2.3 s from Spin to the last reel down, with the
// server's answer waited for on top, see actor.ts), then 1 (~1.6 s: "the spins are too fast"), now 1.25
// (~1.95 s), between the two. The anticipated reels' wait is kept at ~1.8 s a reel (15 at pace 1.25;
// 12 at 1.5, 18 at 1).
const SPIN_PACE = 1.25;
const SPIN_OPTIONS_SHARED = {
	reelPaddingMultiplierNormal: 1.25,
	reelPaddingMultiplierAnticipated: 15,
	symbolFallInBounceSpeed: 0.15,
	symbolFallInBounceSizeMulti: 0,
	symbolFallInEasing: quadIn,
	symbolFallOutEasing: quadIn,
};

export const SPIN_OPTIONS_DEFAULT = {
	...SPIN_OPTIONS_SHARED,
	reelFallOutDelay: 60 * SPIN_PACE,
	reelFallInDelay: 90 * SPIN_PACE,
	symbolFallOutSpeed: 3.2 / SPIN_PACE,
	symbolFallOutInterval: 20 * SPIN_PACE,
	symbolFallInSpeed: 2.6 / SPIN_PACE,
	symbolFallInInterval: 40 * SPIN_PACE,
};

export const SPIN_OPTIONS_FAST = {
	...SPIN_OPTIONS_SHARED,
	reelPaddingMultiplierAnticipated: 7,
	reelFallOutDelay: 60,
	reelFallInDelay: 90,
	symbolFallOutSpeed: 6,
	symbolFallOutInterval: 0,
	symbolFallInSpeed: 5,
	symbolFallInInterval: 10,
};

// the background picture's size in px (art-source/background.py)
export const BACKGROUND_SIZE = { width: 1674, height: 940 };

// The logo: the user's SNOW BLIND (2026-12-14: "replace the logo with this ... since the name was taken
// already", IDLE/snow_blind_idle.blend; it took COLD SNAP's place) as Spine (art-source/logo-spine.py),
// its letters floating, a 4 s loop. What shows of it over its loop, in its skeleton's px (its middle, the
// 1774 x 887 canvas's, at 0, 0; measured on the .blend's rendered frames): `width` px wide, its middle
// right of the canvas's by shiftX, from `above` px above the middle to `below` below it (it reaches the
// canvas's top and bottom). Drawn at the top left on wide screens (stateGame logoLayout, Logo) and on the
// start screen (LoadingScreen).
export const LOGO_ART = {
	width: 1563,
	shiftX: 1.5,
	above: 443.5,
	below: 443.5,
};


// the band of clouds' picture size in px (art-source/clouds.py)
export const CLOUD_BAND = { width: 1410, height: 426 };

// the wind blows the clouds to the left
export const WIND = -1;

// The snowman on the snowy cliff right of the board (Snowman; the user, 2026-12-02: "add this character
// on the right where the golem was", then "make him little smaller and move him on the red lines", then
// "move the snowball back": the size kept, the place back where it first stood). Where it stands, in the
// background picture's px (x then y): its soles' middle on this line at SNOWMAN.spotX, 45 px under the
// cliff's far outline (traced from background-source.png), on its snow well behind the front lip. For
// narrower screens that have to move it left (4:3: the picture's right is cut off there), the line
// goes on towards the cliff's tip. (The red marks' line, a little behind the front lip, was 1361, 612
// to 1533, 628: ~40 px lower.)
export const SNOWMAN_GROUND = [
	[1190, 623],
	[1210, 610],
	[1250, 601],
	[1290, 595],
	[1310, 596],
	[1390, 583],
	[1470, 580],
	[1490, 572],
	[1530, 558],
	[1570, 549],
	[1610, 546],
	[1650, 542],
	[1674, 538],
] as const;
// the cliff's tip in the background picture (px): the snowman's left boot stays right of it, on the snow
export const CLIFF_EDGE = 1215;

// Where the snowman's parts reach over its idle loop (snowman.json's idle_sway, measured with spine-core,
// y down as drawn): its origin is on the ground between its boots
export const SNOWMAN_LOOP_BOUNDS = { x: -456, y: -1125, width: 949, height: 1136 };
// how far it reaches in its nose_fall (played as the bonus ends, Snowman; the user's reworked one,
// 2026-12-10): left, its carrot's tip as it lands in front of its left boot (0.9 s; it lies there, -565
// to -273, till it is flicked up), which has to stay on the cliff too (carrot); right, its right arm as
// its weight goes over onto its right boot (3 s)
export const SNOWMAN_NOSE_FALL = { left: -616, carrot: -616, right: 557 };
// how fast it plays its nose_fall, times the .blend's speed (5 s -> 4 s), always: not sped up by the
// game's speed (the user, 2026-12-08: "dont make the nose drop faster ever make it be always normal
// speed", then "have the nose drop speed be 1.25")
export const SNOWMAN_NOSE_FALL_SPEED = 1.25;
// its hide (the user's snowman_hide.blend, reworked 2026-12-10, 6.5 s: startled, it pulls its arms, legs
// and face into its snowball, drops to the ground as a plain ball and sways to a stop, its eyes peek out
// and back in, then it pops back out, hops and lands; the user, 2026-12-08: "trigger this animation
// when u get a bonus ... stops when u are in the bonus so he pops out in the bonus"), on the bonus
// (SnowmanSpine), at the .blend's speed (times the game's): s into it when it is in, down and thudded
// (frame 31: the free spins go on from there); where it is held, a still ball (frame 158: its eyes back
// in and settled, the last still frame before it gathers itself to pop out), till the free spins start;
// and how long it takes to come to that from a sway cut short. (The snowman itself stays within its
// idle's reach; only the snow puffs as it pops out reach further, to x -630 and 658, where the right
// edge of a narrow screen may cut them for a moment: keeping them on would make it smaller on 4:3
// screens all the time, snowmanLayout.)
export const SNOWMAN_HIDE = { hidden: 30 / 30, hold: 157 / 30, gather: 0.25 };
// its nose_juggle (the user's snowman_nose_juggle.blend, 5.8 s: it takes its carrot nose off, juggles it
// three times and puts it back; the user, 2026-12-03: "trigger it randomly like every 15sec", then "make
// it trigger every 30seconds"), played now and then from its idle (SnowmanSpine): every ms apart, give or
// take up to spread ms; and how far right it reaches as it juggles (its idle loop box ends at 498: kept
// on the screen too, snowmanLayout)
export const SNOWMAN_NOSE_JUGGLE = { every: 30000, spread: 3000, right: 541 };
// how far its boots reach either side of its origin at the ground, and how far below it their soles are
export const SNOWMAN_FEET = { left: -284, right: 281, sole: 9 };

// Its size (main layout units): 2.8 symbols (85% of the first 3.3: "little smaller") for `units` of its
// skeleton (its first idle's loop box's width: its size kept as its idles change); where it stands (SNOWMAN_GROUND); how close it may come to the board frame and the screen's
// right edge (the board moves left on wide screens to keep it clear, even as it leans over in its
// nose_fall, stateGame boardShift, as far as the free spins counter left of the board allows; past that
// it is drawn smaller, as far as its idle needs, and leans in behind the frame); and the smallest it is
// drawn (narrower than that it is left out).
export const SNOWMAN = {
	width: SYMBOL_SIZE * 2.8,
	units: 967,
	spotX: 1447,
	gapToFrame: SYMBOL_SIZE * 0.05,
	screenMargin: SYMBOL_SIZE * 0.1,
	minWidth: SYMBOL_SIZE * 1.5,
};

// The bird in the bonus (Bird; the user, 2026-12-07: "add this bird landing animation and the idle
// animation every time u are in a bonus at the start he flies here", with a red circle on the snow
// left of the board, under the free spins counter): the user's great tit (bird_land.blend,
// art-source/bird-spine.py). Where it stands, in the background picture's px (x then y): its origin (on
// the ground between its feet) at BIRD.spotX on this line, the user's red line (2026-12-07: "make his
// feet be on the red line": 99, 614 to 152, 626, on the snow in front of the low drift under the
// circle, ~20 px below the drift's dark top edge). (Before that it stood just above that edge, on the
// drift's light snow: "sit on the rock its floating"; then on the edge.) Screens that cut the
// picture's left side off (16:10, 4:3) move it right, so the line goes on along the snow in front of
// the drift and under the rock; the counter can move it left (birdLayout), along the snow there.
export const BIRD_GROUND = [
	[0, 627],
	[30, 622],
	[60, 617],
	[99, 614],
	[125, 619],
	[152, 626],
	[180, 629],
	[210, 628],
	[450, 627],
] as const;
// Where it reaches (y down as drawn; it faces right, towards the board). Standing, what shows of it over
// its idle (the alpha of folders/bird_idle's 180 frames, whose origin is at 760, 1100 px, plus a few
// px for the landing's settle): from its tail to its beak and up to its crown (the top of its head, x
// ~-50 to 200; its beak is lower). Flying (`fly`, hovering up and to the left of its origin), how far
// its wings reach right (bird.json's meshes, measured with spine-core).
export const BIRD_BOUNDS = {
	stand: { left: -675, right: 450, top: -1010 },
	fly: { right: 606 },
};
// its shadow on the snow (the user, 2026-12-07: "make a lil shadow for the bird"), in its skeleton's
// units: a soft oval under its feet (which reach -252 to 247 either side of its origin, their soles
// ~13 below it) and its body's middle, a little wider than its feet; the snow's shade of blue, `alpha`
// at its middle, fading out over its edge in `layers` ovals from `inner` of its size out (Bird). It
// comes in and grows from `from` of its size as the bird comes down to land.
export const BIRD_SHADOW = {
	x: -30,
	y: 6,
	width: 320,
	height: 58,
	colour: 0x27377a,
	alpha: 0.48,
	layers: 7,
	inner: 0.35,
	from: 0.55,
};
// Its size: from the ground to its crown, in the background picture's px (the user's circle is ~124 px
// tall); where it stands (BIRD_GROUND); how close it may come to the screen's left edge, to the free
// spins counter above it and to the board frame, main layout units; the smallest it is drawn, of its
// size (where the counter leaves it less room, or the frame none, it is left out); its flight in: it
// comes in from off the screen's left edge, from higher up by `rise` of the way across, over its `fly`
// loop's last `seconds` (its wings beat twice a second), and lands where it gets to; both played `speed`
// times as fast as made (the user, 2026-12-07: "make him come faster": it was 1.5 s of flight at 1x,
// touching down 2.7 s after it showed; now 0.8 s and 1.6 s; its idle is played as made); `touchdown`:
// how far into its `land` (seconds as made, of 2.47) its feet touch the snow, where it chirps (the
// user, 2026-12-07: "add a chirp sound when he lands"); its visits: it comes at a random time, between
// `from` and `to` ms after the game is entered or after it left, in the base game, spinning or not, and
// stays till a bonus is over (the user, 2026-12-07: "have him fly in at a random time and only leave
// after a bonus so he can fly in while spinning", "like he can come randomly while not in a bonus"); a
// bonus it hasn't come for yet still brings it as its free spins start. `blink`: standing, it blinks
// now and then (the user, 2026-12-07: "while the idle animation can u make him blink"; its `blink`,
// 0.16 s, art-source/bird-spine.py): every `from` to `to` ms, at random, and `twice` of the time
// blinks again `again` s after the first one starts. `chirp`: standing, it chirps now and then (the
// user, 2026-12-07: "make him have a chirp randomly"): every `from` to `to` ms, at random, one of
// BIRD_CHIRPS (Bird).
export const BIRD = {
	height: 105,
	spotX: 125,
	screenMargin: SYMBOL_SIZE * 0.1,
	gapToCounter: SYMBOL_SIZE * 0.06,
	gapToFrame: SYMBOL_SIZE * 0.1,
	smallest: 0.6,
	flight: { seconds: 1.2, speed: 1.5, rise: 0.35 },
	touchdown: 1.22,
	visit: { from: 10000, to: 45000 },
	blink: { from: 1500, to: 5000, twice: 0.25, again: 0.3 },
	chirp: { from: 8000, to: 20000 },
};
export const BIRD_CHIRPS = ['sfx_bird_chirp', 'sfx_bird_chirp_2', 'sfx_bird_chirp_3'] as const;

// how wide the free spins counter is drawn (symbols; FreeSpinCounter; the user, 2026-12-03: "make the
// spin counter bigger": it was 1.9)
export const FREE_SPIN_COUNTER_ROWS = 2.5;
// its picture (the user's ice panel, art-source/fs-counter.py): its width / height, and its blue inside
// (fractions of it), as fs-counter.py prints them
export const FREE_SPIN_COUNTER_PICTURE = {
	aspect: 1.653,
	inside: { left: 0.0622, top: 0.1182, right: 0.9332, bottom: 0.9039 },
};

// Placeholder colours, flat. Swap these (or Symbol.svelte) for real art later.
export const COLORS = {
	background: 0x0c1824,
	board: 0x13263a,
};

// The placeholder symbols: a flat rounded tile in the symbol's colour with its name on it (in the ice
// font, IceText). Highs are bright, lows muted, the wild white, the scatter purple (M has art: its look
// is only kept for the type).
export const SYMBOL_LOOK: Record<SymbolName, { color: number; label: string }> = {
	H1: { color: 0xe25b5b, label: 'H1' },
	H2: { color: 0xe8954a, label: 'H2' },
	H3: { color: 0xd9bf3f, label: 'H3' },
	H4: { color: 0x5cbf6a, label: 'H4' },
	L1: { color: 0x3f7fb8, label: 'L1' },
	L2: { color: 0x4f63a8, label: 'L2' },
	L3: { color: 0x5f8f9f, label: 'L3' },
	L4: { color: 0x6d6f8f, label: 'L4' },
	W: { color: 0xf2f7fc, label: 'WILD' },
	S: { color: 0x9b5bd6, label: 'SCATTER' },
	M: { color: 0x2ba6d9, label: 'MULTI' },
};

// the tile fills its row but for a thin gap between neighbours
export const SYMBOL_TILE_SIZE = SYMBOL_SIZE * 0.96;

// The symbols drawn from the user's art instead of a tile: the lows are their snowy ice letters (the user,
// 2026-12-02: "add these 4 non premium symbols"), by the paytable's order (L1 pays most): L1 A, L2 K,
// L3 Q, L4 J. They are all the lows ("thats all the non premiums in my game": the sample's L5 was
// removed). Each still is a square with the letter in its middle, the four evened to look the same size;
// drawn `size` rows tall. `land`: the skeleton whose `land` animation plays as the symbol lands (the
// user's ice_<letter>_drop.blends, 2026-12-02: it falls in, thumps down, bounces twice and settles on the
// still), sized like the still (its bounds are the still's square). `idle`: its idle's glow (the user's
// IDLE/ice_<letter>_idle.blends: a light travelling through the ice), the masks it lights (`mask`) and
// its light's keys (letterGlow.ts LETTER_GLOW.keys[letter]); drawn by LetterGlow, one letter at a time
// (letterIdle). `hit`: the skeleton whose `hit` animation plays as the letter wins and goes (the user's
// ice_<letter>_hit.blends, 2026-12-03, "they also dissapear": the premiums' hit, below). All from
// art-source/letters-spine.py. The highs are the user's snowy premiums (2026-12-02:
// "add these premium symbols theres only 4"), lowest sent first as in Crystal Hollows: H1 tree, H2
// antlers, H3 berries, H4 pine cone, each square drawn PREMIUM_SIZE rows, so each looks 0.88 rows big, a
// little bigger than the letters (the tree 1.06 rows tall, the antlers 1.07 wide). Their `land` is the
// user's <name>_land.blends (2026-12-03, "trigger them before hitting the ground"): the letters' drop,
// the snow squashing and sagging on its own. `hit`: the skeleton whose `hit` animation plays as the
// symbol wins and goes (the user's <name>_hit.blends, 2026-12-03, "they dissapear at the end": it
// springs up, lands, pops away to nothing and bursts into snow; its last frame is empty). Stills and
// skeletons (one per premium, with both) from art-source/premiums-spine.py. A symbol with no hit (S, W:
// neither wins on the board yet) pulses and then shrinks away instead (SYMBOL_VANISH).
// The scatter, S, is the user's icy FS badge (2026-12-03, "add this free spins symbol": the round ice badge
// with a golden F and S, snow on top), drawn so it looks 0.9 rows big (a touch more than the premiums),
// from art-source/free-spins.py (FREE_SPINS_ART). Its ice_fs_drop and ice_fs_trigger .blends glow, flash,
// shine and throw rays and a shockwave in their materials, so they are rendered frames (`landSheet`,
// `winSheet`, played by SymbolSheet at 30 fps), not skeletons: `landSheet` as it lands (it thumps down at
// 0.1 s, LAND_IMPACT_MS, as the others do, bounces twice, its F and S hop up and shine), `winSheet` as it
// wins, which is when the scatters trigger (or retrigger) the free spins: it charges, pops up with a
// flash, a shockwave and rays, floats pulsing and settles (2 s; the trigger waits for it). Its idle
// (IDLE/ice_fs_idle.blend) is the letters' kind, with a shine down its letters and two twinkles (`twinkle`)
// after the light, and takes its turn with theirs (letterIdle).
export const PREMIUM_SIZE = 1.086;
// an idle's glow (LetterGlow): its material's numbers, the picture's px across the still (span) and per
// frame the light's place and power (and the shine's place, if it has `shine`: a band of light down the
// masks' red); `twinkles`: glints, each [u, v, size, turn, alpha] per frame from `from`
export type SymbolGlow = {
	fps: number;
	radius: number;
	whole: number;
	spot: number;
	crack: number;
	tint: number;
	white: number;
	span: number;
	keys: readonly (readonly number[])[];
	shine?: { strength: number; width: number };
	twinkles?: readonly { from: number; keys: readonly (readonly number[])[] }[];
};
// frames played once (SymbolSheet): the sheet's asset, its frames' box (still squares) and speed
export type SymbolSheetArt = {
	key: string;
	width: number;
	height: number;
	frames: number;
	fps: number;
};
export type SymbolArt = {
	key: string;
	size: number;
	land?: string;
	hit?: string;
	landSheet?: SymbolSheetArt;
	winSheet?: SymbolSheetArt;
	idle?: { mask: string; glow: SymbolGlow; twinkle?: string };
	// a skeleton whose `idle`, a seamless loop starting and ending on the still, plays all the time the
	// symbol is at rest (the premiums: IDLE/<name>_idle.blend, the user 2026-12-08: "add these idle
	// animations to the premium symbols")
	idleLoop?: string;
};
// The ice block (the blocks an M drops on symbols) fills its cell's height (the user, 2026-12-03: "ice
// needs to be bigger and take the whole spot", then "make the ice blocks less wide so its a square"):
// its artwork's solid block (alpha >= 0.5 in its 256 px square: 218 x 212 px, its middle 3.5 px below
// the square's; art-source/ice-block.py copies it) is made SYMBOL_SIZE tall, at its own shape (no longer
// stretched to the cell's width), as the M, the frozen snowman, is (frozen-snowman.py). `size`: the
// square's size then; `y`: where its middle goes (board units, from the cell's middle).
const ICE_BLOCK_SOLID = { height: 212 / 256, below: 3.5 / 256 };
export const ICE_BLOCK_FIT = {
	size: SYMBOL_SIZE / ICE_BLOCK_SOLID.height,
	y: (-ICE_BLOCK_SOLID.below * SYMBOL_SIZE) / ICE_BLOCK_SOLID.height,
};
const letterGlow = (letter: keyof typeof LETTER_GLOW.keys): SymbolGlow => {
	const { span, keys, ...numbers } = LETTER_GLOW;
	return { ...numbers, span: span[letter], keys: keys[letter] };
};
export const SYMBOL_ART: Partial<Record<SymbolName, SymbolArt>> = {
	H1: {
		key: 'symbolTree',
		size: PREMIUM_SIZE,
		land: 'premiumTree',
		hit: 'premiumTree',
		idleLoop: 'premiumTreeIdle',
	},
	H2: {
		key: 'symbolAntlers',
		size: PREMIUM_SIZE,
		land: 'premiumAntlers',
		hit: 'premiumAntlers',
		idleLoop: 'premiumAntlersIdle',
	},
	H3: {
		key: 'symbolBerries',
		size: PREMIUM_SIZE,
		land: 'premiumBerries',
		hit: 'premiumBerries',
		idleLoop: 'premiumBerriesIdle',
	},
	H4: {
		key: 'symbolPinecone',
		size: PREMIUM_SIZE,
		land: 'premiumPinecone',
		hit: 'premiumPinecone',
		idleLoop: 'premiumPineconeIdle',
	},
	L1: {
		key: 'symbolA',
		size: 1.04,
		land: 'letterA',
		hit: 'letterA',
		idle: { mask: 'glowA', glow: letterGlow('a') },
	},
	L2: {
		key: 'symbolK',
		size: 1.04,
		land: 'letterK',
		hit: 'letterK',
		idle: { mask: 'glowK', glow: letterGlow('k') },
	},
	L3: {
		key: 'symbolQ',
		size: 1.04,
		land: 'letterQ',
		hit: 'letterQ',
		idle: { mask: 'glowQ', glow: letterGlow('q') },
	},
	L4: {
		key: 'symbolJ',
		size: 1.04,
		land: 'letterJ',
		hit: 'letterJ',
		idle: { mask: 'glowJ', glow: letterGlow('j') },
	},
	S: {
		key: 'symbolFreeSpins',
		size: FREE_SPINS_ART.size,
		landSheet: { key: 'freeSpinsDrop', ...FREE_SPINS_ART.freeSpinsDrop },
		winSheet: { key: 'freeSpinsTrigger', ...FREE_SPINS_ART.freeSpinsTrigger },
		idle: { mask: 'glowFreeSpins', glow: FREE_SPINS_ART.glow, twinkle: 'freeSpinsTwinkle' },
	},
	// M, the ice multiplier symbol: the user's frozen snowman, an angry little snowman frozen in a block
	// of ice (the user, 2026-12-03: "add this as the symbol that triggers the ice blocks but this one
	// doesnt break"; art-source/frozen-snowman.py): it lands with frozen_snowman_land.blend's frames, and
	// as it activates the ice blocks it plays frozen_snowman_trigger.blend's ("add this animation and
	// trigger it when the frozen snowman triggers the ice": it charges, pops up with a flash and an icy
	// shockwave, floats pulsing with rays behind it and drops back with a squash, 2 s), staying whole on
	// its cell, with no multiplier of its own ("not give a multiplier"); its block as tall as a cell, as
	// the ice blocks are ("make the frozen snowman symbol bigger").
	M: {
		key: 'symbolFrozenSnowman',
		size: FROZEN_SNOWMAN_ART.size,
		landSheet: { key: 'frozenSnowmanDrop', ...FROZEN_SNOWMAN_ART.frozenSnowmanDrop },
		winSheet: { key: 'frozenSnowmanTrigger', ...FROZEN_SNOWMAN_ART.frozenSnowmanTrigger },
	},
};

// How often the letters (and S) play their idle (letterIdle): one at a time (every one of it at rest
// glowing together), picked at random among the letters at rest on the board, the next one startMs after
// the last one started (random between min and max; the idle itself is 4 s, its light on for its first
// ~2.8 s). The user, 2026-12-02: "make it trigger randomly about every 5 seconds, 2 different symbols cant
// have the idle animation playing at the same time", then "when A is glowing every single A should be".
// With no letter at rest (spinning, winning), it tries again every retryMs.
export const LETTER_IDLE = { startMs: { min: 4000, max: 6000 }, retryMs: 500 };

// When the letters' and premiums' lands hit the ground (their skeletons' `impact` event, at 0.1 s; the
// exporters check it): the reels start a landing symbol's land that long before they come to a stop
// (stateGame landLead), so the symbol is already falling and thumps down as the reel stops (the user:
// "they should trigger before hitting the ground", for both)
export const LAND_IMPACT_MS = 100;

// how a winning symbol pulses (ms, before turbo)
export const SYMBOL_WIN_PULSE = { times: 2, grow: 1.12, up: 170, down: 230 };

// How a winner with no hit animation goes (S, W): it pulses (SYMBOL_WIN_PULSE), then
// shrinks to nothing and fades out over `ms` (before turbo), about when a premium's hit is gone (1.08 s)
export const SYMBOL_VANISH = { ms: 260 };

// When the winners' sound of going (sfx_symbols_vanish_k, the user's pop bending up, a step higher for
// each win in a row of a spin) plays, ms (before turbo)
// after they start to win: the letters' and premiums' hits flash and are gone at 1.02-1.08 s, and the
// others have shrunk away by then (the user, 2026-12-04, of a reference video: "then they dissapear")
export const SYMBOL_GONE_SOUND_MS = 1000;

// How the board tumbles after a win (TumbleBoard): `pause` ms after the winners have gone, every symbol
// above an empty cell falls into its new place, speeding up all the way (quadIn), taking `cell` ms to
// fall one cell (longer falls take longer, by the root of the distance), the reels from the left
// reelDelay ms apart and in each the lowest first, rowDelay ms apart. Each plays its land as it comes
// down (started LAND_IMPACT_MS before it gets there, as on the reels), and each reel thuds as its first
// symbol lands.
export const TUMBLE_FALL = { pause: 120, cell: 240, reelDelay: 30, rowDelay: 25 };

// the UI's font, for the few characters the game's ice font hasn't got (IceText's FALLBACK, a $ say)
export const FONT_FAMILY = UI_FONT_FAMILY;

// M, the ice multiplier symbol (the user, 2026-12-03: "it drops randomly but only triggers if theres a
// connection in the round, after theres no more connections in the spin it activates and ice blocks drop on
// random symbols then this crack animation plays and theres a multi under it and it multiplies the tumble,
// normal multi is blue and the red multi is red and it multiplies the multi last"; the math's
// iceMultipliers and multiplyWin). The ice block (the user's ice_block_crack.blend, art-source/ice-block.py:
// its artwork and its Spine `crack`), filling its cell (ICE_BLOCK_FIT): `burst`, when in the crack it
// bursts (frame 22 at 30 fps), which is when its multiplier shows; `length`, the crack's length (s). The
// rest (ms, at the game's speed): `drop` the blocks falling from above the top of the screen onto their
// cells one after another (`release` ms into the M's trigger, at its flash, frame 16 at 60 fps, as it
// pops up; the user: "the ice blocks need to fall from top of the screen"; `fall` long
// for the board's height, longer or shorter as the square root of how far they fall, `apart` ms apart;
// the symbol under each shrinks away just before it lands, `vanish` long, so the cell is empty when it
// cracks; then they all crack at once; the M stays whole, with no multiplier: the user, "this one
// doesnt break", "not give a multiplier"), `collect` the multipliers flying into the right
// slot (the blues `fly` long, `apart` ms apart; then the reds one at a time, slower, to build suspense:
// the user, 2026-12-10, "when the multipliers are collecting make the red ones go slower to build the
// suspence": `red.wait` after the last blue is in, each lifting `lift` symbols off its cell and swelling
// to `grow` times its size over `charge`, shivering more and more (up to `shiver` symbols, a step every
// `step`), then flying in over `fly`, slow at first and speeding into the slot (impact `red`), `after`
// before the next), `merge` the win and the multiplier flying to the middle of the
// board (`fly` long), shown there side by side (`side`), then drawing back from each other (`windUp`
// long, `back` symbols each, growing by `grow`) and slamming together (`together`), the win they make
// punching up out of it from `from` times its size (`pop` long; impact.ts `merge`: the board jolts, a
// frost flash, shards) (`hold` shown, then gone in `fade`; the user, 2026-12-10: "The multipliers punch
// harder as they merge into the win": they slid together, faded, and the win popped up from nothing). The blue multipliers
// are the ice font's own colours, the red ones its red ice (IceText `red`). With many blocks (4 to 12 an M
// since 2026-12-04, the user: "many multies instead of 1 big") the drops and the flights come closer
// together, all of them spread over no more than `most` ms (iceApart).
// ms between one of `count` ice blocks (or their multipliers) and the next: `apart`, closer if there are
// so many they would take more than `most` in all
export const iceApart = ({ apart, most }: { apart: number; most: number }, count: number) =>
	count > 1 ? Math.min(apart, most / (count - 1)) : apart;

export const ICE_BLOCK = {
	burst: 0.7,
	length: 1.367,
	drop: { release: 250, fall: 430, apart: 170, most: 1100, settle: 220, vanish: 260 },
	collect: {
		fly: 430,
		apart: 330,
		most: 1800,
		pause: 250,
		red: { wait: 450, charge: 520, grow: 1.35, lift: 0.15, shiver: 0.03, step: 40, fly: 800, after: 300 },
	},
	merge: { fly: 520, side: 380, windUp: 260, back: 0.22, grow: 1.12, together: 150, from: 1.9, pop: 440, hold: 1100, fade: 260 },
};

// a multiplier's lettering on its cell (IceMultipliers), as is its ghost left there as it flies off
// (iceGhosts, IceGhost: the user, 2026-12-04: "a slight opaque shadow of the number"): `alpha` see-through,
// fading in over `fadeMs` (at the game's speed)
export const ICE_CELL_TEXT = SYMBOL_SIZE * 0.42;
export const ICE_GHOST = { alpha: 0.3, fadeMs: 260 };

// each reel's drop as its symbols land, left to right (the user's pop made deeper, a hair apart per reel: scripts/generate-sounds.mjs)
export const REEL_STOP_SOUNDS = [
	'sfx_reel_stop_1',
	'sfx_reel_stop_2',
	'sfx_reel_stop_3',
	'sfx_reel_stop_4',
	'sfx_reel_stop_5',
] as const;

export const SCATTER_LAND_SOUND_MAP = {
	1: 'sfx_scatter_stop_1',
	2: 'sfx_scatter_stop_2',
	3: 'sfx_scatter_stop_3',
	4: 'sfx_scatter_stop_4',
	5: 'sfx_scatter_stop_5',
} as const;
