<script lang="ts" module>
	import type { Count } from './Count.svelte';

	export interface Step {
		name: string;
		/** Where the step is done, opened by its name; none once nothing of it is left. */
		href: string | null;
		/** How much is left, or was done once nothing is; null for a step with nothing today. */
		count: Count | null;
		/** What is counted, or what is said where nothing is. */
		unit: string;
		/** What is said under it, a number in it opening its list. */
		note?: (string | Count)[] | undefined;
	}
</script>

<script lang="ts">
	import Bilingual from './Bilingual.svelte';
	import CountLink from './Count.svelte';

	interface Props {
		label: string;
		steps: Step[];
		/** The step the learner is on, counted from zero; null once all are done. */
		current: number | null;
		/** The list open beside the steps, where there is one. */
		open?: string | undefined;
	}

	let { label, steps, current, open }: Props = $props();
</script>

<ol aria-label={label}>
	{#each steps as step, n (step.name)}
		<li aria-current={n === current ? 'step' : undefined}>
			<span class="number">{n + 1}</span>
			{#if step.href === null}
				<span class="name">{step.name}</span>
			{:else}
				<a class="name" href={step.href}>{step.name}</a>
			{/if}
			<span>
				{#if step.count !== null}
					<b><CountLink {...step.count} of={step.unit} current={open} /></b>
				{/if}
				<span class="unit">{step.unit}</span>
			</span>
			{#if step.note !== undefined}
				<small>
					{#each step.note as piece, i (i)}{#if typeof piece === 'string'}<Bilingual
								text={piece}
							/>{:else}<CountLink {...piece} current={open} />{/if}{/each}
				</small>
			{/if}
		</li>
	{/each}
</ol>

<style>
	ol {
		box-sizing: border-box;
		width: 100%;
		max-width: 34rem;
		margin: 0;
		padding: var(--space-2) 0;
		border-top: var(--rule) solid var(--ink);
		border-bottom: var(--rule) solid var(--ink);
		list-style: none;
	}

	li {
		display: grid;
		grid-template-columns: 1.6rem 1fr auto;
		align-items: baseline;
		column-gap: var(--space-3);
		padding: 0 var(--space-2);
	}

	.number {
		font-size: var(--type-label);
	}

	/* As wide as the row leaves, so that a thumb finds it. */
	.name {
		padding: var(--space-2) 0;
		font-size: var(--type-lead);
	}

	a {
		color: var(--ink);
		text-decoration: underline;
		text-decoration-thickness: 1px;
		text-underline-offset: 4px;
	}

	a:hover {
		color: var(--ink-hover);
	}

	a:focus-visible {
		outline: 2px solid var(--ink);
		outline-offset: 2px;
	}

	[aria-current='step'] .name {
		font-weight: 700;
	}

	b {
		font-size: var(--type-figure);
	}

	/* A figure is tall enough by itself to touch the rows around it. */
	b :global(a[aria-current]) {
		padding: 0 0.3em;
	}

	.unit {
		font-size: var(--type-label);
		font-variant-caps: all-small-caps;
		letter-spacing: var(--tracking-label);
	}

	small {
		grid-column: 2 / -1;
		padding-bottom: var(--space-2);
		font-size: var(--type-small);
	}
</style>
