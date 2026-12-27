<script lang="ts">
	import type { Step } from '../../api/client';
	import Bilingual from '../../ui/Bilingual.svelte';
	import Verdict from '../../ui/Verdict.svelte';
	import type { Typing } from './typing.svelte';
	import { hereItIs, readIn, typedAgain } from './wording';

	let { card, typing }: { card: Extract<Step, { kind: 'card' }>; typing: Typing } = $props();

	const asked = $derived(
		card.gap === null ? '' : (card.passage?.text.slice(card.gap.start, card.gap.end) ?? '')
	);
	const last = $derived(typing.tries.at(-1));
</script>

<Verdict right={typing.right}>
	{#if typing.judged?.kind === 'right'}
		Right. {#if !typing.judged.as_asked}<Bilingual text={hereItIs(asked)} />{' '}{/if}{readIn(
			card.back_in
		)}
	{:else}
		{#if last !== undefined}You typed <s><Bilingual text={last} /></s>.{' '}{/if}{typedAgain(
			card.back_in
		)}
	{/if}
</Verdict>
