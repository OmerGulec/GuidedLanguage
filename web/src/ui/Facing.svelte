<script lang="ts">
	import type { Snippet } from 'svelte';

	import { phone } from './narrow';

	interface Props {
		/** What the other page is chosen from. */
		left: Snippet;
		right: Snippet;
		/** The page a phone shows, which has room for one. */
		first: 'left' | 'right';
	}

	let { left, right, first }: Props = $props();
</script>

{#if phone.current}
	{@render (first === 'left' ? left : right)()}
{:else}
	<div class="facing">
		<div class="left">{@render left()}</div>
		<div>{@render right()}</div>
	</div>
{/if}

<style>
	.facing {
		display: grid;
		grid-template-columns: minmax(0, 23rem) minmax(0, 1fr);
		gap: var(--space-6);
		align-items: start;
		/* As long as the page is held to, or the left would go up with a right that got shorter. */
		min-height: inherit;
	}

	/* What the list was chosen from stays in sight however far down the list goes, and scrolls
	 * where it is longer than the screen. */
	.left {
		position: sticky;
		top: 0;
		box-sizing: border-box;
		max-height: 100dvh;
		margin: 0 calc(-1 * var(--space-1));
		padding: 0 var(--space-1) var(--space-2);
		overflow-y: auto;
	}
</style>
