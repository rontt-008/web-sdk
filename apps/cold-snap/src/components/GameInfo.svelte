<script lang="ts">
	import { stateReplayDerived, stateUrlDerived } from 'state-shared';

	import assets from '../game/assets';
	import config from '../game/config';
	import {
		EXTRA_BOOST_COST,
		SUPER_BOOST_COST,
		SNAP_SPIN_COST,
		BONUS_COST,
		SUPER_COST,
		MYSTERY_COST,
		BONUS_SPINS,
		ICE,
	} from '../game/betModes';
	import { KIND_COLORS, MYSTERY_CHANCES, sharePercent } from '../game/bonusLook';

	// The game rules (the menu's info button; the user, 2026-12-05: "make the game rules and shi in the
	// game rules"), which hold the pay table too (uiTheme's hidePayTable): the symbol wins, tumbles, the
	// shatter symbol's ice multipliers, the three kinds of free spins, the bonus modes, RTP, the controls
	// and the disclaimer. Modern and open (the user, 2026-12-05: "make game rules look better like this
	// game has its modern ... use different colored font to make it easier to read", from another game's
	// rules): no cards, everything centred on the blurred game, headings in the ice's light blue, each
	// symbol big with its wins in a thin outlined box under it, the free spins kinds' names in their
	// colours (bonusLook) and the modes' names in their buttons' colours. The rules as the math has them
	// (math-sdk games/icy_wind game_config.py).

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

	type PayingSymbol = 'H1' | 'H2' | 'H3' | 'H4' | 'L1' | 'L2' | 'L3' | 'L4';

	// best paying first: the premiums, then the ice letters
	const PREMIUMS: PayingSymbol[] = ['H1', 'H2', 'H3', 'H4'];
	const LETTERS: PayingSymbol[] = ['L1', 'L2', 'L3', 'L4'];
	const SYMBOL_IMAGES: Record<PayingSymbol, string> = {
		H1: assets.symbolTree.src,
		H2: assets.symbolAntlers.src,
		H3: assets.symbolBerries.src,
		H4: assets.symbolPinecone.src,
		L1: assets.symbolA.src,
		L2: assets.symbolK.src,
		L3: assets.symbolQ.src,
		L4: assets.symbolJ.src,
	};
	const SYMBOL_NAMES: Record<PayingSymbol, string> = {
		H1: 'Pine tree',
		H2: 'Antlers',
		H3: 'Berries',
		H4: 'Pine cone',
		L1: 'A',
		L2: 'K',
		L3: 'Q',
		L4: 'J',
	};

	// [how many on the board, the win as a multiple of the bet], the most first: the math's counts that
	// win the same put together ("10-11"; the last, to a full board, as "15+")
	const getPays = (symbol: PayingSymbol) => {
		const entries = config.symbols[symbol].paytable.map((entry) => {
			const [count, pay] = Object.entries(entry)[0] as [string, number];
			return { count: Number(count), pay };
		});
		const groups: { from: number; to: number; pay: number }[] = [];
		for (const { count, pay } of entries) {
			const last = groups[groups.length - 1];
			if (last && last.pay === pay && last.to === count - 1) last.to = count;
			else groups.push({ from: count, to: count, pay });
		}
		const most = entries[entries.length - 1].count;
		return groups
			.map(({ from, to, pay }): [string, number] => {
				if (from === to) return [`${from}`, pay];
				return [to === most ? `${from}+` : `${from}-${to}`, pay];
			})
			.reverse();
	};
	const FEWEST = Math.min(
		...PREMIUMS.map((symbol) => Number(Object.keys(config.symbols[symbol].paytable[0])[0])),
	);

	// The spins more FS symbols add during free spins: the math's (game_config.py RETRIGGER_SPINS); the
	// shatter symbol's ice blocks and multipliers are betModes' ICE
	const FREE_SPINS_ADDED: Record<number, number> = { 3: 3, 4: 5, 5: 8 };
	// (a reel lands one FS symbol at most, but tumbles can bring more: 5 or more start the MYTHIC BONUS
	// and add the most spins, game_executables.py kind_for and fs_count)
	const KINDS = [
		{ scatters: 3, label: '3', spins: BONUS_SPINS.normal, name: 'BONUS', color: KIND_COLORS.freeSpins },
		{
			scatters: 4,
			label: '4',
			spins: BONUS_SPINS.super,
			name: 'SUPER BONUS',
			color: KIND_COLORS.superFreeSpins,
		},
		{ scatters: 5, label: '5+', spins: BONUS_SPINS.hidden, name: 'MYTHIC BONUS', color: KIND_COLORS.hidden },
	];

	const percent = (value: number) => `${(value * 100).toFixed(2)}%`;
	const times = (value: number) => `${value.toLocaleString('en-US')}x`;
	// "a, b and c"
	const all = (items: string[]) =>
		`${items.slice(0, -1).join(', ')} and ${items[items.length - 1]}`;
	// "3 FS symbols add 3 spins, 4 add 5 and 5 or more add 8"
	const added = Object.entries(FREE_SPINS_ADDED);
	const retriggers = all(
		added.map(([count, spins], index) => {
			if (index === 0) return `${count} FS symbols add ${spins} spins`;
			return `${count}${index === added.length - 1 ? ' or more' : ''} add ${spins}`;
		}),
	);

	// every way to play, as the bonus menu names it, with its cost, RTP and max win
	const MODES = [
		{ name: 'Base game', mode: config.betModes.base },
		{ name: 'EXTRA BOOST', mode: config.betModes.extra_boost },
		{ name: 'SUPER BOOST', mode: config.betModes.super_boost },
		{ name: 'SNAP SPIN', mode: config.betModes.snap_spin },
		{ name: 'BONUS', mode: config.betModes.bonus },
		{ name: 'SUPER BONUS', mode: config.betModes.super_bonus },
		{ name: 'MYSTERY BONUS', mode: config.betModes.mystery_bonus },
	];
	const maxWin = Math.max(...MODES.map(({ mode }) => mode.max_win));
	const switchedOn = all(['EXTRA BOOST', 'SUPER BOOST', 'SNAP SPIN']);
	// the modes of the bonus menu, as cards show them: switched on (gold, as their ACTIVATE) or bought
	// (light blue, as their BUY), with what each does
	const BOOSTS = [
		{
			name: 'EXTRA BOOST',
			cost: EXTRA_BOOST_COST,
			text: 'The BONUS and the SUPER BONUS start 5 times as often.',
		},
		{
			name: 'SUPER BOOST',
			cost: SUPER_BOOST_COST,
			text: 'The only free spins that start are the SUPER BONUS and the MYTHIC BONUS, and far more often.',
		},
		{
			name: 'SNAP SPIN',
			cost: SNAP_SPIN_COST,
			text: "Every spin lands a shatter symbol and a win, so its ice multipliers always drop. Free spins don't start.",
		},
	];
	const BUYS = [
		{
			name: 'BONUS',
			cost: BONUS_COST,
			text: `Straight to the BONUS, ${BONUS_SPINS.normal} free spins: the round starts with a spin that lands ${KINDS[0].scatters} FS symbols.`,
		},
		{
			name: 'SUPER BONUS',
			cost: SUPER_COST,
			text: `Straight to the SUPER BONUS, ${BONUS_SPINS.super} free spins: the round starts with a spin that lands ${KINDS[1].scatters} FS symbols.`,
		},
	];
	const BASE_RTP = config.betModes.base.rtp;
</script>

{#snippet symbolTile(symbol: PayingSymbol)}
	<div class="tile">
		<div class="art"><img src={SYMBOL_IMAGES[symbol]} alt={SYMBOL_NAMES[symbol]} /></div>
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

{#snippet multiplier(value: number, red = false)}
	<span class="ice" class:red>X{value}</span>
{/snippet}

<!-- a free spins kind's name in its colour (bonusLook) -->
{#snippet kind(name: string, color: string)}
	<strong class="kind" style:color>{name}</strong>
{/snippet}

<div class="game-info" style:--free={KIND_COLORS.freeSpins} style:--super={KIND_COLORS.superFreeSpins} style:--hidden={KIND_COLORS.hidden}>
	<!-- the game in a few lines -->
	<div class="lead">
		<p>
			SNOW BLIND is a 5x5 tumbling game: {FEWEST} or more of the same symbol anywhere on the board
			win.
		</p>
		<p>Theoretical RTP {percent(BASE_RTP)}. Max win {times(maxWin)}.</p>
	</div>

	<section>
		<h2>{words.payTable}</h2>
		<p class="sub">
			Wins as a multiple of the {words.bet}, by how many of the symbol are on the board. Symbols often
			land in stacks.
		</p>
		<div class="symbols">
			{#each PREMIUMS as symbol}
				{@render symbolTile(symbol)}
			{/each}
		</div>
		<div class="symbols">
			{#each LETTERS as symbol}
				{@render symbolTile(symbol)}
			{/each}
		</div>
	</section>

	<section>
		<h2>Tumbles</h2>
		<p>
			All the wins on the board count at once. Then the winning symbols break, the symbols above fall
			down into the gaps and new symbols drop in from the top, and the board is checked for wins
			again. This goes on until a tumble brings no new win. A spin's win is everything its tumbles
			won together.
		</p>
	</section>

	<section>
		<h2>Shatter symbol</h2>
		<img class="feature-art" src={assets.symbolFrozenSnowman.src} alt="Shatter symbol" />
		<p>
			At most one shatter symbol lands on a spin. If the spin wins, once its tumbles are done, it
			drops <b>{ICE.blocks[0]} to {ICE.blocks[1]} ice blocks</b> on the board, onto random symbols (never
			on an FS symbol or the shatter symbol). It {words.pays} nothing itself.
		</p>
		<div class="boxes two">
			<div class="box">
				<span class="range">{@render multiplier(ICE.blue[0])} to {@render multiplier(ICE.blue[1])}</span>
				<span>Blue multipliers are added together.</span>
			</div>
			<div class="box">
				<span class="range">
					{@render multiplier(ICE.red[0], true)} to {@render multiplier(ICE.red[1], true)}
				</span>
				<span>Each red one multiplies that total (with no blue ones, the reds multiply each other).</span>
			</div>
		</div>
		<p>
			The spin's win, from all its tumbles, is multiplied by the result. For example
			{@render multiplier(5)}
			{@render multiplier(10)}
			{@render multiplier(2)} make <b>x17</b>, and a red {@render multiplier(3, true)} makes it
			<b>x51</b>. The spin's win shows in the left slot at the top of the board's frame, and the
			multiplier in the right one as the multipliers fly into it.
		</p>
	</section>

	<section>
		<h2>Free spins</h2>
		<img class="feature-art" src={assets.symbolFreeSpins.src} alt="FS" />
		<p>
			3 or more FS symbols anywhere on the board, once the spin's tumbles are done, start one of three
			kinds of free spins. FS symbols win nothing themselves.
		</p>
		<div class="boxes three">
			<div class="box">
				{@render kind(KINDS[0].name, KINDS[0].color)}
				<span class="big">{KINDS[0].scatters} FS &rarr; {KINDS[0].spins} spins</span>
				<span>Tumbles and the shatter symbol as in the base game.</span>
			</div>
			<div class="box">
				{@render kind(KINDS[1].name, KINDS[1].color)}
				<span class="big">{KINDS[1].scatters} FS &rarr; {KINDS[1].spins} spins</span>
				<span>A shatter symbol on most spins.</span>
			</div>
			<div class="box">
				{@render kind(KINDS[2].name, KINDS[2].color)}
				<span class="big">{KINDS[2].label} FS &rarr; {KINDS[2].spins} spins</span>
				<span>
					The rare one: a shatter symbol on every spin, more ice blocks with bigger multipliers and
					the best symbols in taller stacks.
				</span>
			</div>
		</div>
		<p>
			During any free spins, {retriggers}. The round's win is the base game spin's win plus every
			free spin's.
		</p>
	</section>

	<section>
		<h2>{words.buyBonus}</h2>
		<p class="sub">
			Switched on in the bonus menu, each spin {words.costs} the price below times the {words.bet},
			until you turn it off: in the bonus menu, or with the X the bonus button shows while one is on.
			Only one can be on at a time.
		</p>
		<div class="boxes three">
			{#each BOOSTS as mode}
				<div class="box">
					<span class="mode-head">
						<strong class="mode activate">{mode.name}</strong>
						<span class="cost">{times(mode.cost)}</span>
					</span>
					<span>{mode.text}</span>
				</div>
			{/each}
		</div>
		<p class="sub">Started from the bonus menu, once, for the price below times the {words.bet}.</p>
		<div class="boxes three">
			{#each BUYS as mode}
				<div class="box">
					<span class="mode-head">
						<strong class="mode buy">{mode.name}</strong>
						<span class="cost">{times(mode.cost)}</span>
					</span>
					<span>{mode.text}</span>
				</div>
			{/each}
			<div class="box">
				<span class="mode-head">
					<strong class="mode buy">MYSTERY BONUS</strong>
					<span class="cost">{times(MYSTERY_COST)}</span>
				</span>
				<span>One spin that opens:</span>
				<dl class="chances">
					{#each MYSTERY_CHANCES as chance}
						<div>
							<dt style:color={chance.color}>{chance.name}</dt>
							<dd>{sharePercent(chance.share)}</dd>
						</div>
					{/each}
				</dl>
				<span class="small">With no bonus, the round's win is that spin's own.</span>
			</div>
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
					{#each MODES as { name, mode }}
						<tr>
							<td>{name}</td>
							<td>{times(mode.cost)}</td>
							<td>{percent(mode.rtp)}</td>
							<td>{times(mode.max_win)}</td>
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
					The big round button starts a spin at the current {words.bet}. While the symbols drop, press
					it again, or tap the board, to drop them all at once, also while a reel lights up and waits
					to see if more FS symbols land. During autoplay it stops autoplay. The space bar does the
					same as this button.
				</dd>
			</div>
			<div>
				<dt>{words.bet.toUpperCase()} UP and DOWN</dt>
				<dd>
					The &minus; and + buttons either side of the {words.bet} lower or raise it one level at a time.
					On tall screens (a phone held upright), the up and down arrows beside the
					{words.bet} do the same.
				</dd>
			</div>
			<div>
				<dt>{words.bet.toUpperCase()}</dt>
				<dd>
					Shows the {words.bet} of the next spin; press it to pick a {words.bet} from the menu.
				</dd>
			</div>
			<div>
				<dt>AUTOPLAY</dt>
				<dd>
					The circular arrow button opens the autoplay settings: choose the number of spins and,
					under ADVANCED, a loss limit and a single win limit, then start. While autoplay runs, the
					button shows the spins left; press it again to stop autoplay.
				</dd>
			</div>
			<div>
				<dt>TURBO</dt>
				<dd>The lightning button turns faster spins and animations on and off.</dd>
			</div>
			<div>
				<dt>MENU</dt>
				<dd>
					The button with three lines opens these rules. When watching a replay, it opens the menu
					instead: the i button opens these rules, and the close button (X) closes the menu. The X
					at the top right of a window, or the Escape key, closes the window.
				</dd>
			</div>
			<div>
				<dt>SOUND</dt>
				<dd>
					The music note and speaker buttons next to the menu button turn music and sound effects on
					or off. On desktop, holding the pointer over either button opens a slider above it that
					sets the music or sound effect volume. When watching a replay, the sound button in the
					menu turns all sound on or off.
				</dd>
			</div>
			<div>
				<dt>{words.buyBonus}</dt>
				<dd>
					The round button with the red bonus logo opens the bonus menu. For BONUS, SUPER BONUS or
					MYSTERY BONUS press {words.buyButton}, check what it {words.costs}, then press CONFIRM to
					{words.buyIt}. {switchedOn} are switched on the same way, with ACTIVATE and CONFIRM; while
					one is on, this button shows an X: press it to switch it off. The X at the top right of the
					window goes back without changing anything. The button is greyed out while a round plays.
				</dd>
			</div>
			<div>
				<dt>ARROW</dt>
				<dd>
					On tall screens (a phone held upright), the controls slide down out of the way during free
					spins, and the {words.bet}'s place shows the spins played and left; the arrow button brings
					the controls back up, or slides them down again.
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
	/* Straight on the blurred game (no cards): headings in the ice's light blue, white words, thin
	   white outlines round the pays and the boxes; the free spins kinds' names in their colours
	   (bonusLook), the modes' names in their buttons' gold and light blue. */
	.game-info {
		--text: #ffffff;
		--body: #e4ebf1;
		--muted: #aeb9c3;
		--heading: #8fdcff;
		--outline: rgba(255, 255, 255, 0.7);
		--soft-outline: rgba(255, 255, 255, 0.28);
		--blue: #8fdcff;
		--red: #ff8f8f;
		--gold: #ffcf4a;
		--buy: #62d0ff;

		display: flex;
		flex-direction: column;
		align-items: center;
		gap: 3rem;
		width: min(56rem, 100%);
		padding-bottom: 1rem;
		color: var(--text);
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
		font-size: 1.8rem;
		font-weight: 800;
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

	b {
		color: var(--text);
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

	/* each symbol big, its wins in a thin box under it */
	.symbols {
		display: grid;
		grid-template-columns: repeat(4, minmax(0, 1fr));
		gap: 1.5rem 1.25rem;
		width: 100%;
		max-width: 46rem;
	}

	.tile {
		display: flex;
		flex-direction: column;
		align-items: center;
		gap: 0.9rem;
	}

	.art {
		display: flex;
		align-items: center;
		justify-content: center;
		height: 7rem;

		img {
			max-width: 100%;
			max-height: 100%;
			object-fit: contain;
			filter: drop-shadow(0 0.3rem 0.4rem rgba(0, 0, 0, 0.45));
		}
	}

	.pays {
		display: flex;
		flex-direction: column;
		gap: 0.35rem;
		box-sizing: border-box;
		width: 100%;
		max-width: 9.5rem;
		margin: 0;
		padding: 0.7rem 0.5rem;
		border: 1px solid var(--outline);
		border-radius: 0.3rem;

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

		/* the most of a symbol, picked out in the light blue */
		.top {
			dt,
			dd {
				color: var(--blue);
			}
		}
	}

	.feature-art {
		width: 6rem;
		height: 6rem;
		object-fit: contain;
		filter: drop-shadow(0 0.3rem 0.4rem rgba(0, 0, 0, 0.45));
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
		border-radius: 0.4rem;
		font-size: 0.92rem;
		line-height: 1.45;
		color: var(--body);
	}

	.range,
	.big {
		font-size: 1.05rem;
		font-weight: 700;
		color: var(--text);
	}

	.kind {
		font-size: 1.15rem;
		font-weight: 800;
		letter-spacing: 0.01em;
	}

	.small {
		font-size: 0.82rem;
		color: var(--muted);
	}

	/* a mode's name in its button's colour, and its price */
	.mode-head {
		display: flex;
		flex-wrap: wrap;
		justify-content: center;
		align-items: baseline;
		gap: 0.2rem 0.6rem;
	}

	.mode {
		font-size: 1.1rem;
		font-weight: 800;

		&.activate {
			color: var(--gold);
		}

		&.buy {
			color: var(--buy);
		}
	}

	.cost {
		font-weight: 700;
		color: var(--text);
	}

	/* what a mystery bonus opens, the name in its colour, the share white */
	.chances {
		display: flex;
		flex-direction: column;
		gap: 0.15rem;
		width: 100%;
		max-width: 13rem;
		margin: 0;
		font-weight: 800;

		div {
			display: flex;
			justify-content: space-between;
			gap: 0.6rem;
		}

		dd {
			margin: 0;
			color: var(--text);
		}
	}

	/* a multiplier as its ice block shows it: blue, or red */
	.ice {
		display: inline-block;
		padding: 0 0.35rem;
		border: 1px solid currentColor;
		border-radius: 0.3rem;
		color: var(--blue);
		font-weight: 800;
		white-space: nowrap;
		text-shadow: none;

		&.red {
			color: var(--red);
		}
	}

	.table-wrap {
		width: 100%;
		max-width: 40rem;
		overflow-x: auto;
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

	/* each control's name in the light blue over what it does */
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
			font-weight: 800;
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
	}

	@media (max-width: 34rem) {
		.symbols {
			grid-template-columns: repeat(2, minmax(0, 1fr));
		}

		.art {
			height: 5.5rem;
		}

		.boxes.two {
			grid-template-columns: 1fr;
			max-width: 26rem;
		}
	}
</style>
