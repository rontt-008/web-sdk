<script lang="ts">
	// https://lingui.dev/installation#vite
	// https://lingui.dev/tutorials/javascript
	// https://lingui.dev/ref/vite-plugin

	import { stateI18nDerived } from 'state-shared';

	import { onMount, type Snippet } from 'svelte';

	import { stateUrlDerived, type Language } from 'state-shared';
	import type { MessagesMap } from 'utils-shared/i18n';

	type Props = {
		debug?: boolean;
		children: Snippet;
		messagesMap: MessagesMap;
	};

	const props: Props = $props();

	let loaded = $state(false);

	const loadMessages = (lang: Language) => {
		const messages = props.messagesMap[lang];
		if (props.debug) console.log({ messages });
		return messages;
	};

	onMount(() => {
		try {
			// an unknown language (e.g. lang=zz) falls back to English; own keys only, so a code like
			// lang=constructor isn't taken for a language. Social mode (social=true, Stake.US) is English
			// only (Engine's social mode checks: "English is the only supported language in social mode"),
			// whatever lang says
			const lang =
				!stateUrlDerived.social() &&
				Object.prototype.hasOwnProperty.call(props.messagesMap, stateUrlDerived.lang())
					? stateUrlDerived.lang()
					: 'en';
			const messages = loadMessages(lang);
			stateI18nDerived.init(lang, messages);
		} catch (error) {
			console.error("Loading fallback locale 'en' because of error", error);
			try {
				const messages = loadMessages('en');
				stateI18nDerived.init('en', messages);
			} catch (error) {
				console.error("Loading fallback locale 'en' without any messages because of error", error);
				stateI18nDerived.init('en', {});
			}
		}
		loaded = true;
	});
</script>

{#if loaded}
	{@render props.children()}
{/if}
