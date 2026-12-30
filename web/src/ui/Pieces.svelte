<script lang="ts">
	import Bilingual from './Bilingual.svelte';
	import CountLink, { type Count } from './Count.svelte';

	interface Props {
		/** What is said, a number in it opening its list. */
		pieces: (string | Count)[];
		/** The list open beside it, where there is one. */
		current?: string | undefined;
	}

	let { pieces, current }: Props = $props();
</script>

{#each pieces as piece, n (n)}{#if typeof piece === 'string'}<Bilingual text={piece} />{:else}<CountLink
			{...piece}
			{current}
		/>{/if}{/each}
