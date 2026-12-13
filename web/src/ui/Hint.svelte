<script lang="ts">
	import type { Snippet } from 'svelte';

	let { children }: { children: Snippet } = $props();

	// Nothing at all where no keyboard is in use, so a place kept for it stays empty.
	const KEYBOARD = '(hover: hover)';
	let keyboard = $state(false);
	$effect(() => {
		const query = matchMedia(KEYBOARD);
		const measure = (): void => {
			keyboard = query.matches;
		};
		measure();
		query.addEventListener('change', measure);
		return () => query.removeEventListener('change', measure);
	});
</script>

{#if keyboard}<p>{@render children()}</p>{/if}

<style>
	p {
		margin: 0;
		max-width: 24em;
		font-size: var(--type-small);
		line-height: 1.9;
	}

	/* A box sized by its own line, not by the font's tall ascent, so it stays within its line. */
	p :global(kbd) {
		display: inline-block;
		padding: 0 0.4em;
		line-height: 1.3;
		border: 1px solid currentColor;
		font-family: var(--serif);
		font-variant-caps: all-small-caps;
		letter-spacing: var(--tracking-label);
	}
</style>
