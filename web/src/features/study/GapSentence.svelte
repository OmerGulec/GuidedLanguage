<script lang="ts">
	import type { Step } from '../../api/client';
	import Passage from '../../ui/Passage.svelte';
	import Stack from '../../ui/Stack.svelte';
	import Text from '../../ui/Text.svelte';

	/** The sentence a word is left out of, with its English. */
	let { card }: { card: Extract<Step, { kind: 'card' }> } = $props();
</script>

{#if card.gap !== null && card.passage !== null}
	<Stack gap="tight">
		<Passage text={card.passage.text} ruby={card.passage.ruby} marks={[card.gap]} blank />
		{#if card.passage.translation !== null}
			<Text italic size="lead">{card.passage.translation}</Text>
		{/if}
	</Stack>
{/if}
