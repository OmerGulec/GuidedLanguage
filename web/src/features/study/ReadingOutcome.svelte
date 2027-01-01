<script lang="ts">
	import type { Step } from '../../api/client';
	import Bilingual from '../../ui/Bilingual.svelte';
	import Verdict from '../../ui/Verdict.svelte';
	import type { Reading } from './reading.svelte';
	import { COMES_BACK, READ_RIGHT, readAsUsual } from './wording';

	interface Props {
		card: Extract<Step, { kind: 'card' }>;
		reading: Reading;
	}

	let { card, reading }: Props = $props();

	const last = $derived(reading.tries.at(-1));
	const asked = $derived('readings' in card.item ? card.item.readings[0] : undefined);
</script>

<Verdict right={reading.right}>
	{#if reading.judged === 'usual' && last !== undefined && asked !== undefined}
		<Bilingual text={readAsUsual(card.spelling ?? '', last, asked)} />
	{:else if reading.right}
		{READ_RIGHT}
	{:else}
		{#if last !== undefined}You typed <s><Bilingual text={last} /></s>.{' '}{/if}{COMES_BACK}
	{/if}
</Verdict>
