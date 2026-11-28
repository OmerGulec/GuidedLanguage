<script lang="ts">
	import type { Snippet } from 'svelte';

	interface Props {
		children: Snippet;
		/** The screen's keys: after the content, and on a phone held at the bottom. */
		actions?: Snippet;
	}

	let { children, actions }: Props = $props();

	// Whether the screen runs on below where it is scrolled to, which held keys would hide.
	let keys = $state<HTMLElement>();
	let more = $state(false);
	$effect(() => {
		const screen = keys === undefined ? null : scrolling(keys);
		if (screen === null) return;
		const measure = (): void => {
			more = screen.scrollTop + screen.clientHeight < screen.scrollHeight - 1;
		};
		const resized = new ResizeObserver(measure);
		resized.observe(screen);
		for (const child of screen.children) resized.observe(child);
		screen.addEventListener('scroll', measure, { passive: true });
		measure();
		return () => {
			resized.disconnect();
			screen.removeEventListener('scroll', measure);
		};
	});

	function scrolling(element: HTMLElement): HTMLElement | null {
		for (let parent = element.parentElement; parent !== null; parent = parent.parentElement) {
			if (['auto', 'scroll'].includes(getComputedStyle(parent).overflowY)) return parent;
		}
		return null;
	}
</script>

<div class="content">{@render children()}</div>
{#if actions !== undefined}
	<div class="actions" class:more bind:this={keys}>{@render actions()}</div>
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
