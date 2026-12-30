<script lang="ts">
	import type { Word } from '../../api/client';
	import Label from '../../ui/Label.svelte';
	import Stack from '../../ui/Stack.svelte';
	import Text from '../../ui/Text.svelte';

	let { word }: { word: Word } = $props();
</script>

<!-- What a word means that nothing was written for: its main meaning and the others, or all alike
     while the learner has not said which they met. -->
{#if word.undecided}
	<Stack gap="tight">
		<Label>One of these</Label>
		{#each [word.meaning, ...word.senses] as meaning, n (n)}
			<Text size="lead">{meaning.join('; ')}</Text>
		{/each}
	</Stack>
{:else}
	<Text size="title">{word.meaning.join('; ')}</Text>
	{#if word.senses.length > 0}
		<Stack gap="tight">
			<Label>Other meanings</Label>
			{#each word.senses as sense, n (n)}
				<Text size="small">{sense.join('; ')}</Text>
			{/each}
		</Stack>
	{/if}
{/if}
