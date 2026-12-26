<script lang="ts">
	import Japanese from './Japanese.svelte';
	import { high } from './accent';

	interface Props {
		reading: string;
		/** The last mora said high, 0 where the voice never drops; null where it is not known. */
		accent: number | null;
	}

	let { reading, accent }: Props = $props();

	const said = $derived(high(reading, accent));
</script>

<Japanese size="title">{said.before}{#if said.high !== ''}<span class:drops={said.drops}>{said.high}</span>{/if}{said.after}</Japanese>

<style>
	/* A line over what is said high, turning down where the voice drops. */
	span {
		border-top: var(--rule-light) solid var(--ink);
	}

	.drops {
		border-right: var(--rule-light) solid var(--ink);
	}
</style>
