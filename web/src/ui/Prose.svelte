<script lang="ts">
	import Printed from './Printed.svelte';
	import type { Span } from './spans';

	interface Ruby extends Span {
		kana: string;
	}

	interface Run {
		text: string;
		bold: boolean;
		ruby: Ruby[];
	}

	type Block =
		| { kind: 'heading'; text: string; ruby: Ruby[] }
		| { kind: 'paragraph'; runs: Run[] }
		| { kind: 'list'; numbered: boolean; items: Run[][] };

	let { blocks }: { blocks: Block[] } = $props();
</script>

{#snippet line(runs: Run[])}
	{#each runs as run, n (n)}{#if run.bold}<b><Printed {...run} /></b>{:else}<Printed {...run} />{/if}{/each}
{/snippet}

<div>
	{#each blocks as block, n (n)}
		{#if block.kind === 'heading'}
			<h2><Printed {...block} /></h2>
		{:else if block.kind === 'paragraph'}
			<p>{@render line(block.runs)}</p>
		{:else if block.numbered}
			<ol>
				{#each block.items as item, i (i)}<li>{@render line(item)}</li>{/each}
			</ol>
		{:else}
			<ul>
				{#each block.items as item, i (i)}<li>{@render line(item)}</li>{/each}
			</ul>
		{/if}
	{/each}
</div>

<style>
	div {
		max-width: 38em;
	}

	h2 {
		margin: var(--space-5) 0 var(--space-2);
		font-size: var(--type-label);
		font-weight: 400;
		font-variant-caps: all-small-caps;
		letter-spacing: var(--tracking-label);
	}

	p,
	ul,
	ol {
		margin: 0 0 var(--space-3);
	}

	ul,
	ol {
		padding-left: var(--space-4);
	}

	li + li {
		margin-top: var(--space-2);
	}

	div > :first-child {
		margin-top: 0;
	}
</style>
