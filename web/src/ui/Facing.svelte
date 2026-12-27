<script lang="ts">
	import type { Snippet } from 'svelte';

	interface Props {
		/** What the other page is chosen from. */
		left: Snippet;
		right: Snippet;
		/** The page a phone shows, which has room for one; the right one has its own way back. */
		phone: 'left' | 'right';
	}

	let { left, right, phone }: Props = $props();
</script>

<div class="facing {phone}">
	<div>{@render left()}</div>
	<div>{@render right()}</div>
</div>

<style>
	.facing {
		display: grid;
		grid-template-columns: minmax(0, 21rem) minmax(0, 1fr);
		gap: var(--space-6);
		align-items: start;
	}

	/* What the list was chosen from stays in sight however far down the list goes. */
	.facing > :first-child {
		position: sticky;
		top: 0;
	}

	@media (max-width: 640px) {
		.facing {
			display: block;
		}

		.facing > :first-child {
			position: static;
		}

		.left > :last-child,
		.right > :first-child {
			display: none;
		}
	}
</style>
