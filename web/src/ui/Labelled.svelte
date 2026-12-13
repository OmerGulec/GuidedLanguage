<script lang="ts">
	import type { Snippet } from 'svelte';

	interface Props {
		label: string;
		note?: string | undefined;
		/** The input the label names, set before it. */
		control: Snippet;
	}

	let { label, note, control }: Props = $props();
</script>

<label>
	{@render control()}
	<span>
		{label}
		{#if note !== undefined}<small>{note}</small>{/if}
	</span>
</label>

<style>
	label {
		display: flex;
		gap: var(--space-3);
		align-items: flex-start;
		min-height: var(--tap-height);
		cursor: pointer;
	}

	label :global(input:is([type='radio'], [type='checkbox'])) {
		flex: none;
		width: 1.1rem;
		height: 1.1rem;
		margin: 0.15rem 0 0;
		accent-color: var(--ink);
		cursor: pointer;
	}

	/* A box to type in stands taller than the line of its label. */
	label:has(:global(input[type='number'])) span {
		padding-top: 0.6rem;
	}

	small {
		display: block;
		max-width: 34em;
		font-size: var(--type-small);
	}
</style>
