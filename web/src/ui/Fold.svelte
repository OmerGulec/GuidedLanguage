<script lang="ts">
	import type { Snippet } from 'svelte';

	import { holdPlace } from './scrolling';

	interface Props {
		title: string;
		/** How much is inside. */
		note: string;
		open: boolean;
		onturn: (open: boolean) => void;
		children: Snippet;
	}

	let { title, note, open, onturn, children }: Props = $props();

	function turn(): void {
		if (open) holdPlace();
		onturn(!open);
	}
</script>

<section>
	<h2>
		<button type="button" aria-expanded={open} onclick={turn}>
			<span class="arrow" class:open></span>
			<span class="title">{title}</span>
			<span class="note">{note}</span>
		</button>
	</h2>
	{#if open}{@render children()}{/if}
</section>

<style>
	section {
		width: 100%;
	}

	h2 {
		margin: 0;
	}

	button {
		display: flex;
		align-items: baseline;
		gap: var(--space-3);
		box-sizing: border-box;
		width: 100%;
		min-height: var(--tap-height);
		padding: var(--space-2) 0;
		border: 0;
		background: none;
		color: var(--ink);
		font-family: var(--serif);
		font-size: var(--type-label);
		font-weight: 700;
		text-align: left;
		cursor: pointer;
	}

	button:hover {
		color: var(--ink-hover);
	}

	button:focus-visible {
		outline: 2px solid var(--ink);
		outline-offset: 2px;
	}

	.arrow {
		flex: none;
		align-self: center;
		width: 0;
		height: 0;
		border: 0.32em solid transparent;
		border-left-color: currentColor;
		border-right-width: 0;
		margin-right: 0.32em;
	}

	.arrow.open {
		border: 0.32em solid transparent;
		border-top-color: currentColor;
		border-bottom-width: 0;
		margin-right: 0;
	}

	.title {
		flex: 1;
	}

	.note {
		flex: none;
		font-weight: 400;
		font-variant-caps: all-small-caps;
		letter-spacing: var(--tracking-label);
	}
</style>
