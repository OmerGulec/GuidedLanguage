<script lang="ts">
	import type { Snippet } from 'svelte';

	import { keyName, shortcut as onKey } from './shortcut';

	interface Props {
		href?: string;
		/** Opens the link in a new tab, so the learner keeps their place. */
		external?: boolean;
		/** Saves what the link leads to as a file. */
		download?: boolean;
		onpress?: () => void;
		shortcut?: string;
		/** What pressing it does, where the screen would not show it. */
		note?: string;
		children: Snippet;
	}

	let { href, external = false, download = false, onpress, shortcut, note, children }: Props = $props();
</script>

<svelte:window
	onkeydown={shortcut === undefined || onpress === undefined ? undefined : onKey(shortcut, onpress)}
/>

{#if href !== undefined}
	<a
		{href}
		target={external ? '_blank' : undefined}
		rel={external ? 'noreferrer' : undefined}
		{download}
		class:noted={note !== undefined}
		onclick={onpress}
	>
		<span>{@render children()}</span>
		{#if note !== undefined}<small>{note}</small>{/if}
	</a>
{:else}
	<button type="button" class:noted={note !== undefined} onclick={onpress}>
		<span>{@render children()}</span>
		{#if shortcut !== undefined}<kbd>{keyName(shortcut)}</kbd>{/if}
		{#if note !== undefined}<small>{note}</small>{/if}
	</button>
{/if}

<style>
	a,
	button {
		display: inline-flex;
		align-items: center;
		gap: var(--space-2);
		min-height: var(--tap-height);
		padding: 0;
		border: 0;
		background: none;
		color: var(--ink);
		font-family: var(--serif);
		font-size: var(--type-label);
		font-variant-caps: all-small-caps;
		letter-spacing: var(--tracking-label);
		cursor: pointer;
	}

	a {
		text-decoration: none;
	}

	span,
	kbd {
		text-decoration: underline;
		text-underline-offset: 4px;
	}

	a:hover,
	button:hover {
		color: var(--ink-hover);
	}

	/* The note goes under the name, and pressing it presses the button. */
	.noted {
		display: inline-grid;
		grid-template-columns: auto 1fr;
		align-content: center;
		gap: 0 var(--space-2);
		text-align: left;
	}

	small {
		grid-column: 1 / -1;
		font-size: var(--type-small);
		font-variant-caps: normal;
		letter-spacing: normal;
	}

	kbd {
		padding: 0 0.4em 0.1em;
		border: 1px solid currentColor;
		font-family: var(--serif);
		font-size: var(--type-small);
	}

	@media (hover: none) {
		kbd {
			display: none;
		}
	}
</style>
