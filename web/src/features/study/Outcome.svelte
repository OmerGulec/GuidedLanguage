<script lang="ts">
	import type { Step } from '../../api/client';
	import Bilingual from '../../ui/Bilingual.svelte';
	import Verdict from '../../ui/Verdict.svelte';
	import { type Asked, wronglyPicked } from './picking';
	import { backIn, COMES_BACK } from './wording';

	interface Props {
		card: Extract<Step, { kind: 'card' }>;
		asked: Asked[];
		picked: string[];
		right: boolean;
	}

	let { card, asked, picked, right }: Props = $props();

	const wrong = $derived(wronglyPicked(asked, picked));
</script>

<Verdict {right}>
	{#if right}
		Right. {backIn(card.back_in)}
	{:else}
		{#if wrong.length > 0}
			You picked {#each wrong as choice, n (n)}{#if n > 0}{' and '}{/if}<s><Bilingual text={choice.text} /></s>{/each}.
			{#each wrong as choice, n (n)}{#if choice.why !== null}<Bilingual text={`${choice.why} `} />{/if}{/each}
		{/if}
		{COMES_BACK}
	{/if}
</Verdict>
