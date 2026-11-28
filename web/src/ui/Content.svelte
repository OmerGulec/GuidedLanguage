<script lang="ts">
	import type { Snippet } from 'svelte';

	interface Props {
		children: Snippet;
		/** The screen's keys: after the content, and on a phone held at the bottom. */
		actions?: Snippet;
	}

	let { children, actions }: Props = $props();

	// Whether the content runs on below the screen, where held keys would hide that it does.
	let end = $state<HTMLElement>();
	let more = $state(false);
	$effect(() => {
		if (end === undefined) return;
		const watch = new IntersectionObserver(([seen]) => (more = seen?.isIntersecting === false));
		watch.observe(end);
		return () => watch.disconnect();
	});
</script>

<div class="content">{@render children()}<span class="end" bind:this={end}></span></div>
{#if actions !== undefined}
	<div class="actions" class:more>{@render actions()}</div>
{/if}

<style>
	.content {
		margin-top: var(--space-5);
	}

	.actions {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: var(--space-3) var(--space-5);
		margin-top: var(--space-5);
	}

	@media (max-width: 640px) {
		.content {
			flex: 1;
			margin-top: var(--space-4);
		}

		.end {
			display: block;
			height: 1px;
		}

		/* Content running on below fades into the keys, so the screen plainly scrolls. */
		.actions.more::before {
			content: '';
			position: absolute;
			right: 0;
			bottom: 100%;
			left: 0;
			height: var(--space-6);
			background: linear-gradient(to bottom, transparent, var(--paper));
			pointer-events: none;
		}

		.actions {
			position: sticky;
			bottom: 0;
			gap: var(--space-2) var(--space-3);
			margin: var(--space-4) calc(-1 * var(--gutter)) 0;
			padding: var(--space-3) var(--gutter);
			background: var(--paper);
		}
	}
</style>
