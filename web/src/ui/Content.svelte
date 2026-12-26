<script lang="ts">
	import type { Snippet } from 'svelte';

	interface Props {
		children: Snippet;
		/** Details of the work: beside it on a wide screen, where its place is kept while empty,
		 * and on a phone a sheet over the keys while it shows anything. */
		aside?: Snippet | undefined;
		/** The screen's keys: after the content, and on a phone held at the bottom. */
		actions?: Snippet;
		/** Said first, with the keys beside it on a wide screen, where long content would otherwise
		 * push them out of sight. */
		heading?: Snippet | undefined;
	}

	let { children, aside, actions, heading }: Props = $props();

	// Rendered in one place only, so that its keyboard shortcuts are not bound twice.
	const PHONE = '(max-width: 640px)';
	let phone = $state(false);
	$effect(() => {
		const query = matchMedia(PHONE);
		const measure = (): void => {
			phone = query.matches;
		};
		measure();
		query.addEventListener('change', measure);
		return () => query.removeEventListener('change', measure);
	});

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

{#snippet held()}
	{#if actions !== undefined || (aside !== undefined && phone)}
		<div class="actions" class:more bind:this={keys}>
			{#if aside !== undefined && phone}<aside class="sheet">{@render aside()}</aside>{/if}
			{@render actions?.()}
		</div>
	{/if}
{/snippet}

{#if heading !== undefined}
	<div class="heading">
		<div>{@render heading()}</div>
		{@render held()}
	</div>
{/if}
<div class="content" class:beside={aside !== undefined && !phone}>
	<div>{@render children()}</div>
	{#if aside !== undefined && !phone}<aside>{@render aside()}</aside>{/if}
</div>
{#if heading === undefined}{@render held()}{/if}

<style>
	.content {
		margin-top: var(--space-5);
	}

	.heading {
		display: flex;
		align-items: center;
		justify-content: space-between;
		gap: var(--space-4);
		margin-top: var(--space-5);
	}

	.heading .actions {
		flex: none;
		margin-top: 0;
	}

	.beside {
		display: grid;
		grid-template-columns: minmax(0, 3fr) minmax(0, 2fr);
		gap: var(--space-6);
		align-items: start;
	}

	.beside aside {
		position: sticky;
		top: var(--space-4);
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

		/* What is said stays above the content, and the keys go to the bottom as on any screen. */
		.heading {
			display: contents;
		}

		.heading > :first-child {
			margin-top: var(--space-4);
		}

		.heading .actions {
			order: 1;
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

		/* It lies over the content, so a rule keeps the two apart. */
		.sheet {
			flex-basis: 100%;
			max-height: var(--sheet-height);
			overflow-y: auto;
			padding: var(--space-3) 0;
			border-top: var(--rule-light) solid var(--ink);
		}

		.sheet:not(:has(*)) {
			display: none;
		}
	}
</style>
