<script lang="ts">
	import type { Snippet } from 'svelte';

	interface Props {
		/** As tall as the screen, where what is coming is longer, so that nothing already shown below
		 * it jumps away. */
		tall?: boolean;
		/** Among a screen's keys: on a phone it lies above them, so that they keep their place. */
		overKeys?: boolean;
		children: Snippet;
	}

	let { tall = false, overKeys = false, children }: Props = $props();
</script>

<p class:tall class:overKeys aria-live="polite">{@render children()}</p>

<style>
	/* Most waits are over before anybody would read it. */
	p {
		margin: 0;
		animation: said 0s linear var(--wait-noticed) both;
	}

	.tall {
		min-height: 100dvh;
	}

	@media (max-width: 640px) {
		.overKeys {
			position: absolute;
			right: 0;
			bottom: 100%;
			left: 0;
			padding: var(--space-2) var(--gutter);
			background: var(--paper);
		}
	}

	@keyframes said {
		from {
			visibility: hidden;
		}
	}
</style>
