<script lang="ts">
	import type { Snippet } from 'svelte';

	import Link from './Link.svelte';

	interface Props {
		/** What the other page is chosen from. */
		left: Snippet;
		right: Snippet;
		/** The page a phone shows, which has room for one. */
		phone: 'left' | 'right';
		/** The left page by name, and the way to it from the right one on a phone. */
		back: { name: string; href: string };
	}

	let { left, right, phone, back }: Props = $props();
</script>

<div class="facing {phone}">
	<div>{@render left()}</div>
	<div>
		<div class="back"><Link href={back.href}>{back.name}</Link></div>
		{@render right()}
	</div>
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

	.back {
		display: none;
	}

	@media (max-width: 640px) {
		.facing {
			display: block;
		}

		.facing > :first-child {
			position: static;
		}

		.back {
			display: block;
			margin-bottom: calc(-1 * var(--space-4));
		}

		.left > :last-child,
		.right > :first-child {
			display: none;
		}
	}
</style>
