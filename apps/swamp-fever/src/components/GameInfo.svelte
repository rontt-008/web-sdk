<script lang="ts">
	import { stateMetaDerived, stateReplayDerived } from 'state-shared';

	import config from '../game/config';
	import assets from '../game/assets';
	import { SYMBOL_PICTURES } from '../game/constants';
	import {
		BONUS_COLORS,
		BONUS_RULES,
		BONUSES,
		FEATURE_SPIN_MODE,
		FROG_MULTIPLIERS,
		MYSTERY_MODE,
		RETRIGGER_SPINS,
	} from '../game/betModes';
	import type { BetMode, SymbolName } from '../game/types';

	// The game rules, opened straight from the menu key (uiTheme's hidePayTable): Mushroom Maniacs' rules page, with this game's
	// rules as the math has them (math-sdk games/swamp_fever game_config.py): config.ts, betModes.

	// Only social mode's words, in every mode (context.ts, socialWordsEverywhere): none of Stake Engine's restricted
	// words is in it (bet, buy, cost, pay, pay table and the like, guideline 77).
	// the replay card's names for the round's numbers (Engine's words in social mode)
	const replayWords = stateReplayDerived.words();

	type PayingSymbol = Exclude<SymbolName, 'S' | 'F' | 'G'>;

	// best paying first: the high symbols, then the low ones
	const HIGH: PayingSymbol[] = ['H1', 'H2', 'H3', 'H4'];
	const LOW: PayingSymbol[] = ['L1', 'L2', 'L3', 'L4', 'L5'];

	// [how many reels in a row, the win of a line as a multiple of the bet], the most first
	const getPays = (symbol: PayingSymbol) =>
		(config.symbols[symbol].paytable ?? [])
			.map((entry) => Object.entries(entry)[0] as [string, number])
			.sort(([a], [b]) => Number(b) - Number(a));

	const percent = (value: number) => `${(value * 100).toFixed(2)}%`;
	const times = (value: number) => `${value.toLocaleString('en-US')}x`;
	// "a, b and c"
	const all = (items: string[]) =>
		`${items.slice(0, -1).join(', ')} and ${items[items.length - 1]}`;
	// "3 FS add 3 spins, 4 add 5 and 5 add 8"
	const retriggers = all(
		Object.entries(RETRIGGER_SPINS).map(([count, spins], index) =>
			index === 0 ? `${count} FS add ${spins} spins` : `${count} add ${spins}`,
		),
	);

	// the bonus menu's modes: switched on (ACTIVATE) or started (PLAY)
	const modes = $derived(stateMetaDerived.betModeMetaList());
	const activates = $derived(modes.filter((mode) => mode.type === 'activate'));
	const starts = $derived(modes.filter((mode) => mode.type === 'buy'));
	const switchedOn = $derived(all(activates.map((mode) => mode.text.title)));
	const started = $derived(all(starts.map((mode) => mode.text.title)));
	const titleOf = (key: string) => modes.find((mode) => mode.mode === key)?.text.title;
	const mysteryBonus = $derived(titleOf(MYSTERY_MODE));
	const featureSpin = $derived(titleOf(FEATURE_SPIN_MODE));

	// every way to play with its cost, RTP and max win (config.ts betModes, by the mode's key lowercased)
	const BASE = config.betModes.base;
	const maxWin = Math.max(...Object.values(config.betModes).map((mode) => mode.max_win));
	const table = $derived([
		{ name: 'Base game', ...BASE },
		...[...activates, ...starts].map((mode) => ({
			name: mode.text.title,
			...config.betModes[mode.mode.toLowerCase() as BetMode],
		})),
	]);

	// the lines: the row each one is on, reel by reel
	const ROWS = config.numRows[0];
	const REELS = config.numReels;
	const LINES = Object.entries(config.paylines);
</script>

<!-- a symbol's picture, as on the board -->
{#snippet tile(name: SymbolName)}
	<img class="picture" src={assets[SYMBOL_PICTURES[name]].src} alt={name === 'S' ? 'FS' : name} />
{/snippet}

{#snippet symbolPays(symbol: PayingSymbol)}
	<div class="tile">
		{@render tile(symbol)}
		<dl class="pays">
			{#each getPays(symbol) as [count, pay], index}
				<div class:top={index === 0}>
					<dt>{count}</dt>
					<span class="bar" aria-hidden="true">|</span>
					<dd>{times(pay)}</dd>
				</div>
			{/each}
		</dl>
	</div>
{/snippet}

{#snippet multiplier(value: number)}
	<span class="multi">x{value.toLocaleString('en-US')}</span>
{/snippet}

<div class="game-info">
	<!-- the game in a few lines -->
	<div class="lead">
		<p>
			SWAMP FEVER is a {REELS}x{ROWS} game with {LINES.length} lines, a frog WILD who eats flies, and
			free spins.
		</p>
		<p>Theoretical RTP {percent(BASE.rtp)}. Max win {times(maxWin)}.</p>
	</div>

	<section>
		<h2>Symbol wins</h2>
		<p class="sub">
			Wins of a line as a multiple of the play amount, by how many reels in a row from the leftmost
			the symbol is on.
		</p>
		<div class="symbols four">
			{#each HIGH as symbol}
				{@render symbolPays(symbol)}
			{/each}
		</div>
		<div class="symbols five">
			{#each LOW as symbol}
				{@render symbolPays(symbol)}
			{/each}
		</div>
	</section>

	<section>
		<h2>Lines</h2>
		<p>
			Three or more of a symbol in a row on a line win, starting from the leftmost reel. Only the
			best win on each line counts, and the wins of all lines are added together. The {LINES.length}
			lines:
		</p>
		<div class="lines">
			{#each LINES as [number, rows]}
				<div class="line">
					<div
						class="cells"
						style:--reels={REELS}
						style:--rows={ROWS}
						style:grid-template-rows="repeat({ROWS}, 1fr)"
					>
						{#each { length: ROWS } as _, row}
							{#each { length: REELS } as _, reel}
								<span class:on={rows[reel] === row}></span>
							{/each}
						{/each}
					</div>
					<span class="number">{number}</span>
				</div>
			{/each}
		</div>
	</section>

	<section>
		<h2>Frog wild</h2>
		<div class="feature">
			<img class="frog" src={assets.frogWildStill.src} alt="Frog WILD" />
		</div>
		<p>
			The frog is the game's WILD, 2x2 symbols big: every place he covers stands in for any symbol
			but the FS. A line's win with him in it is multiplied by his multiplier.
		</p>
		<p>
			In the base game he drops onto the board now and then, for that spin only, with a random
			multiplier: {#each FROG_MULTIPLIERS as value, index}{index === 0
					? ''
					: index === FROG_MULTIPLIERS.length - 1
						? ' or '
						: ', '}{@render multiplier(value)}{/each}. The low ones come far more often than the
			high ones.
		</p>
		<p>
			In free spins he lands on the first spin and stays for all of them, and his multiplier doubles
			with every fly he eats.
		</p>
	</section>

	<section>
		<h2>Free spins</h2>
		<div class="feature">{@render tile('S')}</div>
		<p>
			3 or more FS anywhere on the board start free spins. The more FS, the more spins, and the
			higher the frog's multiplier starts.
		</p>
		<div class="boxes three">
			{#each Object.values(BONUSES) as bonus}
				<div class="box">
					<span class="big">{bonus.fs} FS: {bonus.title}</span>
					<span class="spins">{bonus.spins} spins</span>
					<span>The frog starts at {@render multiplier(bonus.multiplier)}</span>
				</div>
			{/each}
		</div>
		<p>
			The {BONUSES.hidden.title} is very rare, and isn't in the bonus menu by itself: a spin with {BONUSES
				.hidden.fs} FS starts it, or the {mysteryBonus}. FS win nothing themselves. During free
			spins, {retriggers}. The round's win is the win of the spin that started them plus every free
			spin's.
		</p>
	</section>

	<section>
		<h2>One more FS</h2>
		<p>
			Sometimes, once a spin has landed, a frog shoots out his tongue and eats one of its symbols,
			and an FS is behind it. With 2 FS on the board that makes 3, and starts the {BONUSES.normal
				.title}. With 3 it makes 4: the {BONUSES.super.title} instead. With 4 it makes 5: the {BONUSES
				.hidden.title}.
		</p>
	</section>

	<section>
		<h2>Flies</h2>
		<div class="feature">{@render tile('F')}</div>
		<p>
			Flies land in free spins, and win nothing themselves. The frog WILD catches every fly on the
			board with his tongue and is pulled to its place, and eats any other he comes down on, before
			the spin's wins are counted. Each one doubles his multiplier.
		</p>
		<div class="feature">{@render tile('G')}</div>
		<p>
			Now and then a fly is a golden one. It doubles his multiplier like the others, and he grows
			with it: he is 3x3 symbols big for the rest of the free spins. He grows once. In the base game
			one lands only in a {featureSpin}, on every spin.
		</p>
	</section>

	<section>
		<h2>GET BONUS</h2>
		<p class="sub">
			Switched on in the bonus menu, each spin is played for the price below times the play amount,
			until you turn it off: in the bonus menu, or with the X the bonus key shows while one is on.
			Only one can be on at a time.
		</p>
		<div class="boxes three">
			{#each activates as mode}
				<div class="box">
					<span class="mode-head">
						<strong class="mode" style:color={BONUS_COLORS[mode.mode]}>{mode.text.title}</strong>
						<span class="cost">{times(mode.costMultiplier)}</span>
					</span>
					<span>{BONUS_RULES[mode.mode]}</span>
				</div>
			{/each}
		</div>
		<p class="sub">Started from the bonus menu, once, for the price below times the play amount.</p>
		<div class="boxes three">
			{#each starts as mode}
				<div class="box">
					<span class="mode-head">
						<strong class="mode" style:color={BONUS_COLORS[mode.mode]}>{mode.text.title}</strong>
						<span class="cost">{times(mode.costMultiplier)}</span>
					</span>
					<span>{BONUS_RULES[mode.mode]}</span>
				</div>
			{/each}
		</div>
	</section>

	<section>
		<h2>Return to player</h2>
		<div class="table-wrap">
			<table class="modes">
				<thead>
					<tr><th>Mode</th><th>Played for</th><th>RTP</th><th>Max win</th></tr>
				</thead>
				<tbody>
					{#each table as row}
						<tr>
							<td>{row.name}</td>
							<td>{times(row.cost)}</td>
							<td>{percent(row.rtp)}</td>
							<td>{times(row.max_win)}</td>
						</tr>
					{/each}
				</tbody>
			</table>
		</div>
		<p class="sub">
			Wins in a round are capped at {times(maxWin)} the play amount; the round ends once it reaches that.
		</p>
	</section>

	<section>
		<h2>Controls</h2>
		<dl class="controls">
			<div>
				<dt>SPIN</dt>
				<dd>
					The big blue key starts a spin at the current play amount. While a spin plays, press it
					again or press anywhere on the screen to speed up the rest of it, the wins too. When the
					last reels drop slowly, press once more to speed them up. During autoplay this key also
					stops autoplay. The space bar does the same as this key.
				</dd>
			</div>
			<div>
				<dt>PLAY AMOUNT</dt>
				<dd>
					The &minus; and + keys either side of the play amount lower or raise it one level at a
					time, and the slider under it sets it straight away. Press the play amount to open its
					menu: pick a level there (MAX is the highest), or step through them with the menu's
					&minus; and +, then press CONFIRM.
				</dd>
			</div>
			<div>
				<dt>AUTOPLAY</dt>
				<dd>
					The circular arrow key opens the autoplay settings: choose the number of spins (&infin;:
					until you stop it) and, under ADVANCED, a loss limit and a single win limit, then press
					START AUTOPLAY. While autoplay runs, the key shows the spins left; press it again to stop
					autoplay.
				</dd>
			</div>
			<div>
				<dt>TURBO</dt>
				<dd>
					The lightning key turns faster spins and animations on and off; it turns yellow while on.
				</dd>
			</div>
			<div>
				<dt>MENU</dt>
				<dd>
					The key with three lines opens these rules. When watching a replay, it opens the menu
					instead: the i key opens these rules, the speaker key turns all sound on or off, and the X
					key closes the menu. The X at the top right of a window, or the Escape key, closes the
					window.
				</dd>
			</div>
			<div>
				<dt>SOUND</dt>
				<dd>
					The music note and speaker keys next to the menu key turn music and sound effects on or
					off (grey with a slash while off). On desktop, holding the pointer over either key opens a
					slider above it that sets the music or sound effect volume.
				</dd>
			</div>
			<div>
				<dt>GET BONUS</dt>
				<dd>
					The key with the fishing float opens the bonus menu. For {started} press PLAY, check what it
					is played for, then press CONFIRM to start it. {switchedOn} are switched on the same way, with
					ACTIVATE and CONFIRM; while one is on, this key shows an X: press it to switch it off. CANCEL,
					or the X at the top right of the window, goes back without changing anything. Under the cards
					the bonus menu shows the balance and the play amount: the slider and the + and &minus; keys
					beside it change the play amount, and every price with it. The key is greyed out while a round
					plays.
				</dd>
			</div>
			<div>
				<dt>ARROW</dt>
				<dd>
					On tall screens (a phone held upright), the keys slide down out of the way during free
					spins, and the play amount's place shows the spins played and left; the arrow key brings
					the keys back up, or slides them down again.
				</dd>
			</div>
			<div>
				<dt>BALANCE and WIN</dt>
				<dd>Show the balance and the win of the current round.</dd>
			</div>
			<div>
				<dt>PRESS ANYWHERE TO CONTINUE</dt>
				<dd>
					On the start screen and the free spins screens, press anywhere or the space bar to
					continue.
				</dd>
			</div>
			<div>
				<dt>PLAY and REPLAY</dt>
				<dd>
					A replay of a round opens with a card of the round's {replayWords.mode.toLowerCase()},
					{replayWords.baseBet.toLowerCase()}, {replayWords.costMultiplier.toLowerCase()},
					{replayWords.totalCost.toLowerCase()}, {replayWords.payoutMultiplier.toLowerCase()} and
					{replayWords.totalWin.toLowerCase()}. {replayWords.start.toUpperCase()} on the card, or PLAY
					under the board, starts the round; once it has played, REPLAY plays it again from the start.
				</dd>
			</div>
		</dl>
	</section>

	<section>
		<h2>Disclaimer</h2>
		<p class="sub">
			Malfunction voids all wins and plays. A consistent internet connection is required. In the
			event of a disconnection, reload the game to finish any uncompleted rounds. The expected
			return is calculated over many plays. The game display is not representative of any physical
			device and is for illustrative purposes only. Winnings are settled according to the amount
			received from the Remote Game Server and not from events within the web browser. TM and &copy;
			2026 Engine.
		</p>
	</section>
</div>

<style lang="scss">
	/* Snow Blind's open rules, straight on the blurred game (uiTheme's transparent solid panel; the user,
	   2026-12-15: "make the rules see-through like snow blind"): no cards or fills, thin white outlines
	   round the pays and the boxes, a soft shadow under the words; the Bet Panel's Lilita One headings in
	   its blue, Inter words, the most of a symbol in the WIN amount's yellow, a mode's name in its
	   card's colour. */
	.game-info {
		--text: #ffffff;
		--body: #e2e7ef;
		--muted: #aab3c5;
		--heading: #2d9cff;
		--gold: #ffc93c;
		--outline: rgba(255, 255, 255, 0.7);
		--soft-outline: rgba(255, 255, 255, 0.28);
		--cell: rgba(255, 255, 255, 0.12);

		display: flex;
		flex-direction: column;
		align-items: center;
		gap: 3rem;
		box-sizing: border-box;
		width: min(56rem, 100%);
		margin: 0 auto;
		/* (at the sides: clear of a phone's scroll bar, which lies over the page) */
		padding: 0 0.6rem 1rem;
		color: var(--text);
		font-family: var(--ui-font, inherit);
		text-align: center;
		text-shadow: 0 0.06rem 0.2rem rgba(0, 0, 0, 0.6);
	}

	section {
		display: flex;
		flex-direction: column;
		align-items: center;
		gap: 1.1rem;
		width: 100%;
	}

	h2 {
		margin: 0;
		font-family: var(--ui-font-heading, inherit);
		font-weight: var(--ui-heading-weight, 400);
		text-transform: var(--ui-heading-transform, uppercase);
		font-size: 1.9rem;
		letter-spacing: 0.02em;
		line-height: 1.1;
		color: var(--heading);
	}

	p {
		margin: 0;
		max-width: 44rem;
		font-size: 1rem;
		line-height: 1.55;
		color: var(--body);
		text-wrap: pretty;
	}

	.lead {
		display: flex;
		flex-direction: column;
		gap: 0.2rem;

		p {
			font-size: 1.05rem;
			font-weight: 600;
			color: var(--text);
		}
	}

	.sub {
		color: var(--muted);
		font-size: 0.95rem;
	}

	/* each symbol's tile, its wins in a thin box under it */
	.symbols {
		display: grid;
		gap: 1.5rem 1.25rem;
		width: 100%;

		&.five {
			grid-template-columns: repeat(5, minmax(0, 1fr));
			max-width: 50rem;
		}

		&.four {
			grid-template-columns: repeat(4, minmax(0, 1fr));
			max-width: 40rem;
		}
	}

	.tile {
		display: flex;
		flex-direction: column;
		align-items: center;
		gap: 0.9rem;
	}

	/* a symbol's picture, its own margin round it, so the letters come out as tall as the tiles */
	.picture {
		display: block;
		width: 5.9rem;
		height: 5.9rem;
		margin: -0.2rem 0;
	}

	.pays {
		display: flex;
		flex-direction: column;
		gap: 0.35rem;
		box-sizing: border-box;
		width: 100%;
		max-width: 9rem;
		margin: 0;
		padding: 0.7rem 0.5rem;
		border: 1px solid var(--outline);
		border-radius: 0.5rem;

		div {
			display: grid;
			grid-template-columns: 1fr auto 1fr;
			gap: 0.45rem;
			align-items: baseline;
			font-size: 0.95rem;
		}

		dt {
			text-align: right;
			color: var(--muted);
		}

		.bar {
			color: var(--soft-outline);
		}

		dd {
			margin: 0;
			text-align: left;
			font-weight: 700;
			color: var(--text);
			white-space: nowrap;
		}

		/* the most in a row, picked out in yellow */
		.top {
			dt,
			dd {
				color: var(--gold);
			}
		}
	}

	/* the frog WILD, 2 x 2 symbols */
	.frog {
		display: block;
		width: 11.6rem;
		height: 11.6rem;
	}

	/* the frog, the scatter and the flies */
	.feature {
		display: flex;
		justify-content: center;
		align-items: center;
		gap: 1.5rem;
		width: 100%;

		/* (the flies as much bigger as on the board: FLY_GROWN) */
		.picture {
			width: 9.4rem;
			height: 9.4rem;
		}
	}

	/* the lines: a small board each, the line's cells lit blue, its number under it */
	.lines {
		display: grid;
		grid-template-columns: repeat(5, minmax(0, 1fr));
		gap: 1rem 0.9rem;
		width: 100%;
		max-width: 38rem;
	}

	.line {
		display: flex;
		flex-direction: column;
		align-items: center;
		gap: 0.3rem;
	}

	.cells {
		display: grid;
		grid-template-columns: repeat(var(--reels), 1fr);
		gap: 0.15rem;
		box-sizing: border-box;
		width: 100%;
		max-width: 6rem;
		aspect-ratio: var(--reels) / var(--rows);
		padding: 0.2rem;
		border: 1px solid var(--soft-outline);
		border-radius: 0.35rem;

		span {
			border-radius: 0.15rem;
			background: var(--cell);

			&.on {
				background: var(--heading);
			}
		}
	}

	.number {
		font-size: 0.8rem;
		font-weight: 700;
		color: var(--muted);
	}

	/* thin boxes side by side */
	.boxes {
		display: grid;
		gap: 1rem;
		width: 100%;

		&.two {
			grid-template-columns: repeat(2, minmax(0, 1fr));
			max-width: 40rem;
		}

		&.three {
			grid-template-columns: repeat(3, minmax(0, 1fr));
		}
	}

	.box {
		display: flex;
		flex-direction: column;
		align-items: center;
		gap: 0.45rem;
		box-sizing: border-box;
		padding: 1rem 0.9rem;
		border: 1px solid var(--soft-outline);
		border-radius: 0.6rem;
		font-size: 0.92rem;
		line-height: 1.45;
		color: var(--body);
	}

	.big {
		font-size: 1.05rem;
		font-weight: 700;
		color: var(--text);
	}

	.spins {
		font-family: var(--ui-font-heading, inherit);
		font-size: 1.35rem;
		color: var(--gold);
	}

	/* a mode's name in its card's colour, and its price */
	.mode-head {
		display: flex;
		flex-wrap: wrap;
		justify-content: center;
		align-items: baseline;
		gap: 0.2rem 0.6rem;
	}

	.mode {
		font-family: var(--ui-font-heading, inherit);
		font-weight: var(--ui-heading-weight, 400);
		font-size: 1.2rem;
		letter-spacing: 0.02em;
	}

	.cost {
		font-weight: 700;
		color: var(--text);
	}

	/* a wild's multiplier */
	.multi {
		display: inline-block;
		padding: 0 0.35rem;
		border: 1px solid currentColor;
		border-radius: 0.3rem;
		color: var(--gold);
		font-weight: 800;
		white-space: nowrap;
	}

	/* its own width doesn't widen the rules (it scrolls sideways instead, if it ever has to) */
	.table-wrap {
		width: 100%;
		max-width: 40rem;
		overflow-x: auto;
		contain: inline-size;
	}

	.modes {
		width: 100%;
		border-collapse: collapse;

		th,
		td {
			padding: 0.6rem 0.9rem;
			text-align: right;
			border-bottom: 1px solid var(--soft-outline);
		}

		th:first-child,
		td:first-child {
			text-align: left;
		}

		th {
			color: var(--muted);
			font-size: 0.85rem;
			font-weight: 700;
			border-bottom-color: var(--outline);
		}

		td {
			color: var(--body);
		}

		td:first-child {
			font-weight: 700;
			color: var(--text);
		}
	}

	/* each control's name in blue over what it does */
	.controls {
		display: flex;
		flex-direction: column;
		gap: 1.1rem;
		max-width: 44rem;
		margin: 0;

		div {
			display: flex;
			flex-direction: column;
			gap: 0.2rem;
		}

		dt {
			font-family: var(--ui-font-heading, inherit);
			font-weight: var(--ui-heading-weight, 400);
			text-transform: var(--ui-heading-transform, uppercase);
			font-size: 1.1rem;
			letter-spacing: 0.03em;
			color: var(--heading);
		}

		dd {
			margin: 0;
			line-height: 1.55;
			color: var(--body);
		}
	}

	/* narrower screens: fewer side by side */
	@media (max-width: 50rem) {
		.boxes.three {
			grid-template-columns: 1fr;
			max-width: 26rem;
		}

		.symbols.five {
			grid-template-columns: repeat(3, minmax(0, 1fr));
			max-width: 32rem;
		}

		.symbols.four {
			grid-template-columns: repeat(2, minmax(0, 1fr));
			max-width: 22rem;
		}
	}

	@media (max-width: 34rem) {
		.symbols.five {
			grid-template-columns: repeat(2, minmax(0, 1fr));
		}

		.lines {
			grid-template-columns: repeat(4, minmax(0, 1fr));
		}

		.modes {
			th,
			td {
				padding: 0.55rem 0.35rem;
				font-size: 0.85rem;
			}
		}

		.boxes.two {
			grid-template-columns: 1fr;
			max-width: 26rem;
		}
	}
</style>
