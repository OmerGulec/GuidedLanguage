<script lang="ts">
	import type { Snippet } from 'svelte';

	interface Props {
		children: Snippet;
		/** What goes with it: beside it on a wide screen, below it on a phone. */
		beside: Snippet;
	}

	let { children, beside }: Props = $props();
</script>

<div class="both">
	<div>{@render children()}</div>
	<div>{@render beside()}</div>
</div>

<style>
	.both {
		display: grid;
		grid-template-columns: minmax(0, 3fr) minmax(0, 2fr);
		gap: var(--space-6);
		align-items: start;
		width: 100%;
	}

	@media (max-width: 640px) {
		.both {
			grid-template-columns: minmax(0, 1fr);
			gap: var(--space-5);
		}
	}
</style>
