<script lang="ts" generics="T">
	import type { Snippet } from 'svelte';

	interface Props {
		terms: T[];
		/** The characters a row is about, set large. */
		written: (term: T) => string;
		row: Snippet<[T]>;
	}

	let { terms, written, row }: Props = $props();
</script>

<div class="terms">
	{#each terms as term, n (n)}
		<span lang="ja">{written(term)}</span>
		<div>{@render row(term)}</div>
	{/each}
</div>

<style>
	.terms {
		display: grid;
		grid-template-columns: max-content minmax(0, 1fr);
		gap: var(--space-3) var(--space-4);
		align-items: center;
	}

	span {
		font-family: var(--mincho);
		font-size: var(--type-kanji);
		line-height: 1.1;
	}
</style>
