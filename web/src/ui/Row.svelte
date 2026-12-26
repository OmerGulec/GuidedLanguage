<script lang="ts">
	import type { Snippet } from 'svelte';

	/** Things of one kind side by side, one under another where there is no room. */
	let { children }: { children: Snippet } = $props();
</script>

<div>{@render children()}</div>

<style>
	div {
		display: flex;
		flex-wrap: wrap;
		gap: var(--space-4) var(--space-5);
		width: 100%;
	}
</style>
