<script lang="ts">
	import type { Step } from '../../api/client';
	import Forms from '../../ui/Forms.svelte';
	import Japanese from '../../ui/Japanese.svelte';
	import OwnSentence from '../../ui/OwnSentence.svelte';
	import Passage from '../../ui/Passage.svelte';
	import Printed from '../../ui/Printed.svelte';
	import Stack from '../../ui/Stack.svelte';
	import Text from '../../ui/Text.svelte';
	import { marks, readings } from './marks';
	import Meanings from './Meanings.svelte';
	import Question from './Question.svelte';
	import { passWhen } from './wording';

	interface Props {
		/** A card the learner marks themselves. */
		card: Extract<Step, { kind: 'card' }>;
		shown: boolean;
	}

	let { card, shown }: Props = $props();

	const item = $derived(card.item);
	const passage = $derived(card.passage);
</script>

{#snippet pass()}<Text size="small">{passWhen(card)}</Text>{/snippet}

<Question {card} />
{#if item.kind === 'word'}
	<Japanese size="word" letters={card.spelling?.length}>{card.spelling}</Japanese>
	{#if shown}
		{@render pass()}
		<Stack gap="tight">
			{#if readings(item, card.spelling) !== ''}
				<Japanese size="title">{readings(item, card.spelling)}</Japanese>
			{/if}
			<Meanings word={item} />
		</Stack>
		{#if card.met !== null}<OwnSentence {...card.met} />{/if}
		{#if passage !== null}
			<Stack gap="tight">
				<Passage text={passage.text} ruby={passage.ruby} marks={marks(passage, item.id)} />
				{#if passage.translation !== null}<Text italic>{passage.translation}</Text>{/if}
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
		<Forms {...item.written ?? item.name} />
	{/if}
	{#if shown}
		{@render pass()}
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
