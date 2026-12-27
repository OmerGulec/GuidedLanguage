<script lang="ts">
	import type { Step } from '../../api/client';
	import Japanese from '../../ui/Japanese.svelte';
	import Label from '../../ui/Label.svelte';
	import Passage from '../../ui/Passage.svelte';
	import Printed from '../../ui/Printed.svelte';
	import Stack from '../../ui/Stack.svelte';
	import Text from '../../ui/Text.svelte';
	import { marks, readings } from './marks';
	import { passWhen, question } from './wording';

	interface Props {
		/** A card the learner marks themselves. */
		card: Extract<Step, { kind: 'card' }>;
		shown: boolean;
	}

	let { card, shown }: Props = $props();

	const item = $derived(card.item);
	const passage = $derived(card.passage);
</script>

<Stack gap="tight">
	<Text>{question(card)}</Text>
	{#if shown}<Text size="small">{passWhen(card)}</Text>{/if}
</Stack>
{#if item.kind === 'word'}
	<Japanese size="word">{card.spelling}</Japanese>
	{#if shown}
		<Stack gap="tight">
			{#if readings(item, card.spelling) !== ''}
				<Japanese size="title">{readings(item, card.spelling)}</Japanese>
			{/if}
			<Text size="lead">{item.meaning.join('; ')}</Text>
		</Stack>
		{#if passage !== null}
			<Stack gap="tight">
				<Passage text={passage.text} ruby={passage.ruby} marks={marks(passage, item.id)} />
				{#if passage.translation !== null}<Text italic>{passage.translation}</Text>{/if}
			</Stack>
		{/if}
		{#if item.senses.length > 0}
			<Stack gap="tight">
				<Label>Other meanings</Label>
				{#each item.senses as sense, n (n)}
					<Text size="small">{sense.join('; ')}</Text>
				{/each}
			</Stack>
		{/if}
	{/if}
{:else}
	{#if passage !== null}
		<Passage
			text={passage.text}
			ruby={passage.ruby}
			marks={card.marked || shown ? marks(passage, item.id) : []}
		/>
	{:else}
		<Japanese size="word"><Printed {...item.written ?? item.name} /></Japanese>
	{/if}
	{#if shown}
		<Stack gap="tight">
			{#if passage?.translation}<Text italic size="lead">{passage.translation}</Text>{/if}
			{#if item.written !== null}
				<Japanese size="title"><Printed {...item.written} /></Japanese>
			{/if}
			<Text bold><Printed {...item.name} /></Text>
			{#if item.key !== null}<Text><Printed {...item.key} /></Text>{/if}
		</Stack>
	{/if}
{/if}
