<script lang="ts">
	import type { Step } from '../../api/client';
	import Japanese from '../../ui/Japanese.svelte';
	import Passage from '../../ui/Passage.svelte';
	import Picker from '../../ui/Picker.svelte';
	import Row from '../../ui/Row.svelte';
	import Stack from '../../ui/Stack.svelte';
	import Text from '../../ui/Text.svelte';
	import type { Asked } from './picking';
	import { FIRST_IN_YOUR_HEAD, LISTED, PICKS, question } from './wording';

	interface Props {
		card: Extract<Step, { kind: 'card' }>;
		asked: Asked[];
		/** What was picked so far, a choice for each question in turn. */
		picked: string[];
		/** Whether the choices are shown yet. */
		open: boolean;
		onpick: (choice: string) => void;
	}

	let { card, asked, picked, open, onpick }: Props = $props();
</script>

<Stack gap="tight">
	<Text>{question(card)}</Text>
	{#if card.gap?.listed}<Text size="small">{LISTED}</Text>{/if}
</Stack>
{#if card.gap !== null && card.passage !== null}
	<Stack gap="tight">
		<Passage text={card.passage.text} ruby={card.passage.ruby} marks={[card.gap.at]} blank />
		{#if card.passage.translation !== null}
			<Text italic size="lead">{card.passage.translation}</Text>
		{/if}
	</Stack>
{:else}
	<Japanese size="word">{card.spelling}</Japanese>
{/if}
{#if open}
	<Row>
		{#each asked as pick, n (pick.asks)}
			<Picker
				label={PICKS[pick.asks]}
				choices={pick.choices}
				japanese={pick.asks !== 'meaning'}
				picked={picked[n]}
				open={n === picked.length}
				{onpick}
			/>
		{/each}
	</Row>
{:else}
	<Text>{FIRST_IN_YOUR_HEAD}</Text>
{/if}
