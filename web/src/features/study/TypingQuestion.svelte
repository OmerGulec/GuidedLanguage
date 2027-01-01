<script lang="ts">
	import type { Step } from '../../api/client';
	import { asTyped } from '../../langs/ja/kana';
	import Answer from '../../ui/Answer.svelte';
	import Bilingual from '../../ui/Bilingual.svelte';
	import Stack from '../../ui/Stack.svelte';
	import Text from '../../ui/Text.svelte';
	import GapSentence from './GapSentence.svelte';
	import type { Typing } from './typing.svelte';
	import { question, tryAgain, TYPE_AS_IT_SOUNDS, YOUR_ANSWER } from './wording';

	interface Props {
		card: Extract<Step, { kind: 'card' }>;
		typing: Typing;
		oncheck: () => void;
	}

	let { card, typing, oncheck }: Props = $props();
</script>

<Text>{question(card)}</Text>
<GapSentence {card} />
<Stack gap="tight" wide>
	<Answer
		label={YOUR_ANSWER}
		hint={typing.judged === null ? TYPE_AS_IT_SOUNDS : null}
		convert={asTyped}
		bind:value={typing.text}
		onenter={oncheck}
	/>
	<div role="status">
		{#if typing.judged?.kind === 'another'}
			<Text><Bilingual text={tryAgain(typing.tries.at(-1) ?? '', typing.judged)} /></Text>
		{/if}
	</div>
</Stack>
