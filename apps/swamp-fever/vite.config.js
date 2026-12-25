// @ts-ignore
import config from 'config-vite';
import { mergeConfig } from 'vite';

// This game has Stake Engine's social words in every mode (stateConfig.socialWordsEverywhere, game/context.ts), so the shared
// packages' other ones (bet, buy, pay and the like) never show in it, and nor do the SDK's sample texts. Its build leaves them
// out, so that no text in what is uploaded has a restricted word in it (the user, 2026-12-23: "make sure theres no restricted
// words in the entirely of the game"). Dev and Storybook have them, as the other games do.
const LEFT_OUT = [
	{
		file: /\/packages\/(components-ui-\w+\/src\/i18n\/i18nDerived|state-shared\/src\/stateReplay\.svelte)\.ts$/,
		words: [[/stateUrlDerived\.socialWords\(\)/g, 'true']],
	},
	{
		file: /\/packages\/state-shared\/src\/constants\.ts$/,
		words: [
			[
				/const DEFAULT_GAME_RULE_META = \{[\s\S]*?\n\};/,
				'const DEFAULT_GAME_RULE_META = { payTable: [], gameRules: [] };',
			],
			[/player bet amount/g, 'play amount'],
			[/PLACE YOUR BET/g, 'COME AND PLAY'],
			[/BONUS BUY ACTIVATED/g, 'BONUS ACTIVATED'],
			[/'BUY'/g, "'PLAY'"],
		],
	},
	{
		file: /\/packages\/components-ui-html\/src\/components\/ModalPayTable\.svelte$/,
		words: [[/ADD YOUR PAY TABLE/g, 'ADD YOUR SYMBOL WINS']],
	},
	{
		// (what stops autoplay or a round inside, as errors nobody sees)
		file: /\/packages\/utils-xstate\/src\/create\w+\.ts$/,
		words: [
			[/'End auto bet with/g, "'End autoplay with"],
			[/'end bet'/g, "'end round'"],
			[/'inactive Bet'/g, "'inactive round'"],
		],
	},
];

const socialWordsOnly = () => ({
	name: 'social-words-only',
	/** @type {'pre'} */
	enforce: 'pre',
	/** @type {'build'} */
	apply: 'build',
	/** @param {string} code @param {string} id */
	transform(code, id) {
		const words = LEFT_OUT.find(({ file }) => file.test(id))?.words;
		if (!words) return;
		return {
			code: words.reduce(
				(text, [from, to]) => text.replace(from, /** @type {string} */ (to)),
				code,
			),
			map: null,
		};
	},
});

export default mergeConfig(config(), { plugins: [socialWordsOnly()] });
