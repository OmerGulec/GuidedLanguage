<script lang="ts">
	import type { Step } from '../../api/client';
	import Japanese from '../../ui/Japanese.svelte';
	import Picker from '../../ui/Picker.svelte';
	import Row from '../../ui/Row.svelte';
	import Text from '../../ui/Text.svelte';
	import GapSentence from './GapSentence.svelte';
	import type { Asked } from './picking';
	import Question from './Question.svelte';
	import { FIRST_IN_YOUR_HEAD, PICKS } from './wording';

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

<Question {card} />
{#if card.gap !== null}
	<GapSentence {card} />
{:else}
	<Japanese size="word" letters={card.spelling?.length}>{card.spelling}</Japanese>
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
