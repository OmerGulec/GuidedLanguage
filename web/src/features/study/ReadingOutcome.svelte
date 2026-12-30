<script lang="ts">
	import Bilingual from '../../ui/Bilingual.svelte';
	import Verdict from '../../ui/Verdict.svelte';
	import type { Reading } from './reading.svelte';
	import { COMES_BACK, READ_RIGHT } from './wording';

	let { reading }: { reading: Reading } = $props();

	const last = $derived(reading.tries.at(-1));
</script>

<Verdict right={reading.right}>
	{#if reading.right}
		{READ_RIGHT}
	{:else}
		{#if last !== undefined}You typed <s><Bilingual text={last} /></s>.{' '}{/if}{COMES_BACK}
	{/if}
</Verdict>
