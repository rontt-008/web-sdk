<script lang="ts">
	import { stateMetaDerived, stateReplayDerived, stateUrlDerived } from 'state-shared';
	import { UI_FONT_FAMILY } from 'constants-shared/fonts';

	import config from '../game/config';
	import { SYMBOL_LOOK } from '../game/constants';
	import { LOW_SYMBOLS, type LowSymbol } from '../game/lowSymbols';
	import assets from '../game/assets';
	import { BONUS_COLORS } from '../game/betModes';
	import type { SymbolName } from '../game/types';

	// The game rules, opened straight from the menu key (uiTheme's hidePayTable, hideSettings and
	// hideSoundSwitch; the user, 2026-12-15: "when pressing this make it open the game rules and use the
	// same setup as in cold snap/snowblind"). Snow Blind's rules (apps/cold-snap GameInfo): the pay table
	// with the placeholder symbol tiles, how a win is got (243 ways, with example boards, as the user's
	// rules picture of 2026-12-16), tumbles, the multiplier, the wild, free spins, the bonus menu's modes,
	// RTP, the controls of the Bet Panel keys and the disclaimer. Open, no cards, in the Bet Panel's
	// colours: green headings and control names, the most of a symbol in the WIN amount's yellow, a mode's
	// name in its card's colour. The rules as the PLACEHOLDER math has them (math-sdk games/new_game
	// game_config.py); the bonus menu's modes are still the SDK's samples (betModes), so what they do here
	// follows their sample texts until the game has its own.

	// the words social mode uses instead of bet, buy, pay and cost (Stake Engine's restricted words; "Pay
	// table" is one too, so the symbol wins' heading changes, guideline 77)
	const words = stateUrlDerived.socialWords()
		? {
				payTable: 'Symbol wins',
				bet: 'play amount',
				buyBonus: 'GET BONUS',
				buyButton: 'PLAY',
				buyIt: 'start it',
				costs: 'is played for',
				cost: 'Played for',
				pays: 'wins',
			}
		: {
				payTable: 'Pay table',
				bet: 'bet',
				buyBonus: 'BUY BONUS',
				buyButton: 'BUY',
				buyIt: 'buy it',
				costs: 'costs',
				cost: 'Cost',
				pays: 'pays',
			};
	// the replay card's names for the round's numbers (Engine's words in social mode)
	const replayWords = stateReplayDerived.words();

	type PayingSymbol = Exclude<SymbolName, 'S'>;

	// best paying first: the high symbols, then the low ones
	const HIGH: PayingSymbol[] = ['H1', 'H2', 'H3', 'H4'];
	const LOW: PayingSymbol[] = ['L1', 'L2', 'L3', 'L4', 'L5'];

	// [how many reels in a row, the win of each way as a multiple of the bet], the most first
	const getPays = (symbol: PayingSymbol) =>
		(config.symbols[symbol].paytable ?? [])
			.map((entry) => Object.entries(entry)[0] as [string, number])
			.sort(([a], [b]) => Number(b) - Number(a));

	// the math's free spins (game_config.py freespin_triggers): by how many scatters start them, and
	// how many more spins scatters add during them
	const FREE_SPINS: Record<number, number> = { 3: 10, 4: 12, 5: 15 };
	const FREE_SPINS_ADDED: Record<number, number> = { 3: 5, 4: 8, 5: 10 };
	// the multiplier's highest (game_config.py MULT_CAP)
	const MULT_CAP = 1024;

	const percent = (value: number) => `${(value * 100).toFixed(2)}%`;
	const times = (value: number) => `${value.toLocaleString('en-US')}x`;
	const css = (color: number) => `#${color.toString(16).padStart(6, '0')}`;
	// "a, b and c"
	const all = (items: string[]) =>
		`${items.slice(0, -1).join(', ')} and ${items[items.length - 1]}`;
	// "3 scatters add 5 spins, 4 add 8 and 5 add 10"
	const retriggers = all(
		Object.entries(FREE_SPINS_ADDED).map(([count, spins], index) =>
			index === 0 ? `${count} scatters add ${spins} spins` : `${count} add ${spins}`,
		),
	);

	// the bonus menu's modes, as its cards show them: switched on (ACTIVATE) or bought (BUY)
	const MODE_TEXT: Record<string, string> = {
		ANTE: 'Free spins start twice as often.',
		SUPERANTE: 'At least one scatter lands on every spin, and free spins start about 1 spin in 20.',
		SUPERSPIN: "All of the game's features are boosted.",
		BONUS: 'Straight to free spins: the round starts with a spin that lands 3 or more scatters.',
		SUPER: 'Straight to free spins, with a better start than the BONUS.',
	};
	const modes = $derived(stateMetaDerived.betModeMetaList());
	const activates = $derived(modes.filter((mode) => mode.type === 'activate'));
	const buys = $derived(modes.filter((mode) => mode.type === 'buy'));
	const switchedOn = $derived(all(activates.map((mode) => mode.text.title)));
	const bought = $derived(all(buys.map((mode) => mode.text.title)));

	// every way to play with its cost; one RTP and max win for the whole game until it has its own
	// math per mode
	const BASE = config.betModes.base;
	const maxWin = Math.max(...Object.values(config.betModes).map((mode) => mode.max_win));
	const table = $derived([
		{ name: 'Base game', cost: BASE.cost },
		...[...activates, ...buys].map((mode) => ({
			name: mode.text.title,
			cost: mode.costMultiplier,
		})),
	]);

	// How a win is got, on example boards (as the user's rules picture): the cells of one symbol that win
	// ([reel, row]), and what they make
	const ROWS = config.numRows[0];
	const REELS = config.numReels;
	const WAYS = config.numRows.reduce((ways, rows) => ways * rows, 1);
	const EXAMPLES = [
		{
			cells: [
				[0, 0],
				[1, 1],
				[2, 0],
			],
			text: '3 reels, 1 way',
		},
		{
			cells: [
				[0, 1],
				[1, 0],
				[1, 2],
				[2, 1],
				[3, 2],
			],
			text: '4 reels, 2 ways',
		},
		{
			cells: [
				[0, 2],
				[0, 0],
				[1, 1],
				[2, 0],
				[2, 2],
				[3, 1],
				[4, 0],
			],
			text: '5 reels, 4 ways',
		},
	];
	const lit = (cells: number[][], reel: number, row: number) =>
		cells.some(([r, y]) => r === reel && y === row);
</script>

<!-- a symbol as on the board: a low one's stone letter, the others' placeholder tile -->
{#snippet tile(name: SymbolName)}
	{@const look = SYMBOL_LOOK[name]}
	{@const low = LOW_SYMBOLS[name as LowSymbol]}
	{#if low}
		<div class="symbol letter">
			<img src={assets[low.key].src} alt={name} />
		</div>
	{:else}
		<div
			class="symbol"
			class:long={(look.label ?? name).length > 4}
			style:background={css(look.fill)}
			style:color={css(look.text)}
			style:font-family={UI_FONT_FAMILY}
		>
			<span>{look.label ?? name}</span>
		</div>
	{/if}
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
	<span class="multi">x{value}</span>
{/snippet}

<div class="game-info">
	<!-- the game in a few lines -->
	<div class="lead">
		<p>
			NEW GAME is a {REELS}x{ROWS} game with {WAYS} ways to win, tumbles and a doubling multiplier.
		</p>
		<p>Theoretical RTP {percent(BASE.rtp)}. Max win {times(maxWin)}.</p>
	</div>

	<section>
		<h2>{words.payTable}</h2>
		<p class="sub">
			Wins of each way as a multiple of the {words.bet}, by how many reels in a row from the
			leftmost the symbol is on.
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
		<h2>This is how to get the win</h2>
		<p>
			Wins occur when at least three matching symbols land on consecutive reels starting from the
			leftmost reel, anywhere on each reel. Examples below:
		</p>
		<div class="lines examples">
			{#each EXAMPLES as example}
				<div class="line">
					<div class="cells" style:grid-template-rows="repeat({ROWS}, 1fr)">
						{#each { length: ROWS } as _, row}
							{#each { length: REELS } as _, reel}
								<span class:on={lit(example.cells, reel, row)}></span>
							{/each}
						{/each}
					</div>
					<span class="number">{example.text}</span>
				</div>
			{/each}
		</div>
		<p>
			Each way is one of the symbols on every reel of the win: the symbol twice on a reel makes
			twice the ways. The win is the symbol's win times its ways, and the wins of all symbols are
			added together. There are {WAYS} ways in all.
		</p>
	</section>

	<section>
		<h2>Tumbles</h2>
		<p>
			After a win the winning symbols disappear: the symbols above fall into their places and new
			ones fall in from the top. Then the board {words.pays} again, until a tumble brings no win.
		</p>
	</section>

	<section>
		<h2>Multiplier</h2>
		<p>
			The multiplier in the sign at the top of the board starts at {@render multiplier(1)}. Every
			win is multiplied by it, and then it doubles: {@render multiplier(1)}, {@render multiplier(
				2,
			)},
			{@render multiplier(4)}, {@render multiplier(8)} and on, up to {@render multiplier(MULT_CAP)}.
		</p>
		<p>
			In the base game it goes back to {@render multiplier(1)} at every spin. In free spins it starts
			at {@render multiplier(1)} and keeps growing for the whole bonus.
		</p>
	</section>

	<section>
		<h2>Wild</h2>
		<div class="feature">{@render tile('W')}</div>
		<p>
			The wild lands on reels 2, 3 and 4 only and stands in for every symbol but the scatter. It
			goes with the symbols it wins with.
		</p>
	</section>

	<section>
		<h2>Free spins</h2>
		<div class="feature">{@render tile('S')}</div>
		<p>
			3 or more scatters anywhere on the board start free spins. Scatters win nothing themselves.
		</p>
		<div class="boxes three">
			{#each Object.entries(FREE_SPINS) as [scatters, spins]}
				<div class="box">
					<span class="big">{scatters} scatters</span>
					<span class="spins">{spins} free spins</span>
				</div>
			{/each}
		</div>
		<p>
			During free spins, {retriggers}. The round's win is the base game spin's win plus every free
			spin's.
		</p>
	</section>

	<section>
		<h2>{words.buyBonus}</h2>
		<p class="sub">
			Switched on in the bonus menu, each spin {words.costs} the price below times the {words.bet},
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
					<span>{MODE_TEXT[mode.mode] ?? mode.text.description}</span>
				</div>
			{/each}
		</div>
		<p class="sub">Started from the bonus menu, once, for the price below times the {words.bet}.</p>
		<div class="boxes two">
			{#each buys as mode}
				<div class="box">
					<span class="mode-head">
						<strong class="mode" style:color={BONUS_COLORS[mode.mode]}>{mode.text.title}</strong>
						<span class="cost">{times(mode.costMultiplier)}</span>
					</span>
					<span>{MODE_TEXT[mode.mode] ?? mode.text.description}</span>
				</div>
			{/each}
		</div>
	</section>

	<section>
		<h2>Return to player</h2>
		<div class="table-wrap">
			<table class="modes">
				<thead>
					<tr><th>Mode</th><th>{words.cost}</th><th>RTP</th><th>Max win</th></tr>
				</thead>
				<tbody>
					{#each table as row}
						<tr>
							<td>{row.name}</td>
							<td>{times(row.cost)}</td>
							<td>{percent(BASE.rtp)}</td>
							<td>{times(maxWin)}</td>
						</tr>
					{/each}
				</tbody>
			</table>
		</div>
		<p class="sub">
			Wins in a round are capped at {times(maxWin)} the {words.bet}; the round ends once it reaches
			that.
		</p>
	</section>

	<section>
		<h2>Controls</h2>
		<dl class="controls">
			<div>
				<dt>SPIN</dt>
				<dd>
					The big green key starts a spin at the current {words.bet}. While the reels spin, press it
					again, or tap the board, to stop them at once. During autoplay it stops autoplay. The
					space bar does the same as this key.
				</dd>
			</div>
			<div>
				<dt>{words.bet.toUpperCase()}</dt>
				<dd>
					The &minus; and + keys either side of the {words.bet} lower or raise it one level at a time,
					and the slider under it sets it straight away. Press the {words.bet} to pick one from the menu.
				</dd>
			</div>
			<div>
				<dt>AUTOPLAY</dt>
				<dd>
					The circular arrow key opens the autoplay settings: choose the number of spins and, under
					ADVANCED, a loss limit and a single win limit, then start. While autoplay runs, the key
					shows the spins left; press it again to stop autoplay.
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
					instead: the i key opens these rules, and the X key closes the menu. The X at the top
					right of a window, or the Escape key, closes the window.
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
				<dt>{words.buyBonus}</dt>
				<dd>
					The key with the crown opens the bonus menu. For {bought} press {words.buyButton}, check
					what it {words.costs}, then press CONFIRM to {words.buyIt}. {switchedOn} are switched on the
					same way, with ACTIVATE and CONFIRM; while one is on, this key shows an X: press it to switch
					it off. CANCEL, or the X at the top right of the window, goes back without changing anything.
					The key is greyed out while a round plays.
				</dd>
			</div>
			<div>
				<dt>ARROW</dt>
				<dd>
					On tall screens (a phone held upright), the keys slide down out of the way during free
					spins, and the {words.bet}'s place shows the spins played and left; the arrow key brings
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
	   its green, Inter words, the most of a symbol in the WIN amount's yellow, a mode's name in its
	   card's colour. */
	.game-info {
		--text: #ffffff;
		--body: #e2e7ef;
		--muted: #aab3c5;
		--heading: #4ade80;
		--gold: #ffc93c;
		--outline: rgba(255, 255, 255, 0.7);
		--soft-outline: rgba(255, 255, 255, 0.28);
		--cell: rgba(255, 255, 255, 0.12);

		display: flex;
		flex-direction: column;
		align-items: center;
		gap: 3rem;
		width: min(56rem, 100%);
		margin: 0 auto;
		padding-bottom: 1rem;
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

		&.four {
			grid-template-columns: repeat(4, minmax(0, 1fr));
			max-width: 40rem;
		}

		&.five {
			grid-template-columns: repeat(5, minmax(0, 1fr));
			max-width: 50rem;
		}
	}

	.tile {
		display: flex;
		flex-direction: column;
		align-items: center;
		gap: 0.9rem;
	}

	/* the placeholder tile, as on the board and in BonusArt */
	.symbol {
		box-sizing: border-box;
		display: flex;
		align-items: center;
		justify-content: center;
		width: 5.5rem;
		height: 5.5rem;
		border: 0.2rem solid #0a0a0c;
		border-radius: 1rem;
		box-shadow: 0 0.3rem 0 #05070a;
		font-weight: 800;
		font-size: 1.2rem;
		letter-spacing: 0.02em;
		text-shadow:
			0 0 0.12rem #0a0a0c,
			0 0.06rem 0 #0a0a0c;

		/* WILD and SCATTER smaller, to fit */
		&.long {
			font-size: 0.85rem;
		}

		/* a stone letter: the picture alone */
		&.letter {
			border: none;
			border-radius: 0;
			box-shadow: none;
			background: none;

			img {
				width: 92%;
				height: 92%;
				object-fit: contain;
			}
		}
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

		/* five in a row, picked out in yellow */
		.top {
			dt,
			dd {
				color: var(--gold);
			}
		}
	}

	/* the wild's and the scatter's tile, a little apart */
	.feature {
		display: flex;
		justify-content: center;
		width: 100%;

		.tile {
			width: 9rem;
		}
	}

	/* the example wins: a small 5x3 board each, the winning symbol's cells lit green, what they make
	   under it */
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
		grid-template-columns: repeat(5, 1fr);
		gap: 0.15rem;
		box-sizing: border-box;
		width: 100%;
		max-width: 6rem;
		aspect-ratio: 5 / 3;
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

	/* three, bigger */
	.lines.examples {
		grid-template-columns: repeat(3, minmax(0, 1fr));
		max-width: 30rem;

		.cells {
			max-width: 8.5rem;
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

	/* each control's name in green over what it does */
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
	}

	@media (max-width: 34rem) {
		.symbols.four,
		.symbols.five {
			grid-template-columns: repeat(2, minmax(0, 1fr));
		}

		.symbol {
			width: 4.5rem;
			height: 4.5rem;
			font-size: 1rem;
		}

		.lines.examples {
			grid-template-columns: repeat(3, minmax(0, 1fr));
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
