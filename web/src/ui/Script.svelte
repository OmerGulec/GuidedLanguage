<script lang="ts">
	import type { Snippet } from 'svelte';

	interface Measure {
		/** The rows it spans, the last included. */
		first: number;
		last: number;
		label: string;
	}

	interface Props {
		/** Who says each line, in the margin. */
		speakers: string[];
		/** Drawn as a dimension line in the margin beside the rows it spans. */
		measure?: Measure | undefined;
		/** A click in a line's margin. */
		onmargin?: (row: number) => void;
		line: Snippet<[number]>;
	}

	let { speakers, measure, onmargin, line }: Props = $props();
</script>

<div class="script">
	{#each speakers as speaker, row (row)}
		<div class="rule" style:grid-row={row + 1}></div>
		<button
			type="button"
			class="speaker"
			style:grid-row={row + 1}
			tabindex="-1"
			onclick={() => onmargin?.(row)}>{speaker}</button
		>
		<div class="line" style:grid-row={row + 1}>{@render line(row)}</div>
	{/each}
	{#if measure !== undefined}
		<div class="measure" style:grid-row="{measure.first + 1} / {measure.last + 2}" aria-hidden="true">
			<span>{measure.label}</span>
		</div>
	{/if}
</div>

<style>
	.script {
		display: grid;
		grid-template-columns: calc(var(--space-5) + var(--space-3)) max-content minmax(0, 1fr);
	}

	/* Each row's rule runs under its speaker and its line alike. */
	.rule {
		grid-column: 2 / 4;
		border-bottom: var(--rule-hair) solid var(--ink-faint);
		pointer-events: none;
	}

	/* A speaker stands level with the first line of what they say. */
	.speaker,
	.line {
		align-self: first baseline;
		padding: var(--space-2) 0;
	}

	.speaker {
		grid-column: 2;
		margin: 0;
		padding-right: var(--space-3);
		border: 0;
		background: none;
		color: var(--ink);
		font-family: var(--serif);
		font-size: var(--type-label);
		font-variant-caps: all-small-caps;
		letter-spacing: var(--tracking-label);
		text-align: left;
		cursor: pointer;
	}

	.line {
		grid-column: 3;
	}

	/* A draughtsman's dimension: a line between two ticks, its length written across it. */
	.measure {
		grid-column: 1;
		position: relative;
		margin: var(--space-2) var(--space-3) var(--space-2) 0;
		border-top: var(--rule-hair) solid var(--ink);
		border-bottom: var(--rule-hair) solid var(--ink);
	}

	.measure::before {
		content: '';
		position: absolute;
		top: 0;
		bottom: 0;
		left: 50%;
		border-left: var(--rule-hair) solid var(--ink);
	}

	.measure span {
		position: absolute;
		top: 50%;
		left: 50%;
		padding: var(--space-2) 0;
		background: var(--paper);
		font-size: var(--type-small);
		font-variant-caps: all-small-caps;
		letter-spacing: var(--tracking-label);
		white-space: nowrap;
		writing-mode: vertical-rl;
		transform: translate(-50%, -50%) rotate(180deg);
	}
</style>
