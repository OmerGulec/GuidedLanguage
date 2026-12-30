<script lang="ts">
	import Passage from './Passage.svelte';
	import type { Span } from './spans';
	import Stack from './Stack.svelte';
	import Text from './Text.svelte';

	interface Props {
		/** Null where the learner said only where the word is from. */
		sentence: string | null;
		/** Where the word stands in it. */
		marks: Span[];
		source: string | null;
	}

	let { sentence, marks, source }: Props = $props();
</script>

<!-- Where a learner met a word they added. -->
<Stack gap="tight">
	{#if sentence !== null}<Passage size="line" text={sentence} {marks} />{/if}
	{#if source !== null}<Text size="small">{source}</Text>{/if}
</Stack>
