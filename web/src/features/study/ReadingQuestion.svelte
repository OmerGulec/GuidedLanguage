<script lang="ts">
	import type { Step } from '../../api/client';
	import { asTyped } from '../../langs/ja/kana';
	import Answer from '../../ui/Answer.svelte';
	import Bilingual from '../../ui/Bilingual.svelte';
	import Japanese from '../../ui/Japanese.svelte';
	import Stack from '../../ui/Stack.svelte';
	import Text from '../../ui/Text.svelte';
	import Question from './Question.svelte';
	import type { Reading } from './reading.svelte';
	import { HOW_IT_IS_READ, onceMore, TYPE_AS_IT_SOUNDS } from './wording';

	interface Props {
		card: Extract<Step, { kind: 'card' }>;
		reading: Reading;
		oncheck: () => void;
	}

	let { card, reading, oncheck }: Props = $props();

	const again = $derived(reading.judged === null ? null : onceMore(reading.judged));
</script>

<Question {card} />
<Japanese size="word" letters={card.spelling?.length}>{card.spelling}</Japanese>
<Stack gap="tight" wide>
	<Answer
		label={HOW_IT_IS_READ}
		hint={again === null ? TYPE_AS_IT_SOUNDS : null}
		convert={asTyped}
		bind:value={reading.text}
		onenter={oncheck}
	/>
	<div role="status">
		{#if again !== null}
			<Text><Bilingual text={`You typed ${reading.tries.at(-1) ?? ''}. ${again}`} /></Text>
		{/if}
	</div>
</Stack>
