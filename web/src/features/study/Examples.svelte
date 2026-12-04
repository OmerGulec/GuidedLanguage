<script lang="ts">
	import type { Example } from '../../api/client';
	import Label from '../../ui/Label.svelte';
	import Passage from '../../ui/Passage.svelte';
	import Stack from '../../ui/Stack.svelte';
	import Text from '../../ui/Text.svelte';

	let { examples }: { examples: Example[] } = $props();
</script>

{#if examples.length > 0}
	<Stack gap="normal">
		<Label>In real sentences</Label>
		{#each examples as example (example.passage.id)}
			<Stack gap="tight">
				<Passage
					text={example.passage.text}
					ruby={example.passage.ruby}
					marks={example.marks}
				/>
				{#if example.passage.translation !== null}
					<Text italic>{example.passage.translation}</Text>
				{/if}
			</Stack>
		{/each}
	</Stack>
{/if}
