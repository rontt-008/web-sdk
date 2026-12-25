<script lang="ts">
	import { getContextSpine } from 'pixi-svelte';

	// Which shape the smoke's skeleton shows (SmokeCloud): the attachment on its slot `cloud`.
	type Props = { kind: string };
	const props: Props = $props();

	const spine = getContextSpine();
	$effect.pre(() => spine.skeleton.setAttachment('cloud', props.kind));
</script>
