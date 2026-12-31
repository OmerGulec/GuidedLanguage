<script lang="ts">
	import type { Step } from '../../api/client';
	import Label from '../../ui/Label.svelte';
	import Stack from '../../ui/Stack.svelte';
	import Text from '../../ui/Text.svelte';
	import { FROM_YOUR_LIST, question } from './wording';

	/** What a card asks, and of a word the learner said they knew, that it comes from their list. */
	let { card }: { card: Extract<Step, { kind: 'card' }> } = $props();
</script>

<Stack gap="tight">
	{#if card.from_list}<Label>{FROM_YOUR_LIST}</Label>{/if}
	<Text>{question(card)}</Text>
</Stack>
