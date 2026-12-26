<script lang="ts">
	import type { Snippet } from 'svelte';

	/** ○ for a right answer and × for a wrong one, with what is said of it. What was picked
	 * wrongly is struck out. */
	let { right, children }: { right: boolean; children: Snippet } = $props();
</script>

<div role="status">
	<span class:wrong={!right}>{right ? '○' : '×'}</span>
	<p>{@render children()}</p>
</div>

<style>
	div {
		display: flex;
		align-items: baseline;
		gap: var(--space-3);
	}

	span {
		font-size: var(--type-title);
		line-height: 1;
	}

	p {
		margin: 0;
		max-width: 38em;
	}

	.wrong,
	p :global(s) {
		color: var(--spot);
	}
</style>
