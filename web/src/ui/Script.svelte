<script lang="ts">
	import type { Snippet } from 'svelte';

	import { scrollDownTo } from './scrolling';

	/** The rows in full ink, the last included. */
	interface Focus {
		first: number;
		last: number;
	}

	interface Props {
		/** Who says each line, in the margin. */
		speakers: string[];
		/** Rows outside it fade out, to nothing `fade` rows away. */
		focus?: Focus | undefined;
		fade?: number;
		/** Whether the page opens at its top, where something is said, and not on the focus. */
		fromTop?: boolean;
		/** A click in a line's margin. */
		onmargin?: (row: number) => void;
		line: Snippet<[number]>;
	}

	let { speakers, focus, fade = 1, fromTop = false, onmargin, line }: Props = $props();

	/** How far a row's top and bottom edges are from the focus, in rows; null inside it. */
	function away(row: number): { top: number; bottom: number } | null {
		if (focus === undefined || (row >= focus.first && row <= focus.last)) return null;
		return row < focus.first
			? { top: focus.first - row, bottom: focus.first - row - 1 }
			: { top: row - focus.last - 1, bottom: row - focus.last };
	}

	const shown = (distance: number): number => Math.max(0, 1 - distance / fade);

	/** The page opens on the focus, not on the context above it: once the fonts are in, since
	 * they change the height of every line above. */
	function intoView(row: HTMLElement): void {
		void document.fonts.ready.then(() => {
			if (fromTop) scrollDownTo(0);
			else row.scrollIntoView({ block: 'start' });
		});
	}
</script>

<div class="script">
	{#each speakers as speaker, row (row)}
		{@const edges = away(row)}
		<div
			class="row"
			class:first={focus !== undefined && edges === null && row === focus.first}
			class:last={focus !== undefined && edges === null && row === focus.last}
			class:faded={edges !== null}
			style:--top={edges === null ? null : shown(edges.top)}
			style:--bottom={edges === null ? null : shown(edges.bottom)}
			{@attach focus !== undefined && row === focus.first && intoView}
		>
			<button type="button" class="speaker" tabindex="-1" onclick={() => onmargin?.(row)}
				>{speaker}</button
			>
			<div class="line">{@render line(row)}</div>
		</div>
	{/each}
</div>

<style>
	.script {
		display: grid;
		grid-template-columns: max-content minmax(0, 1fr);
	}

	.row {
		grid-column: 1 / -1;
		display: grid;
		grid-template-columns: subgrid;
		border-bottom: var(--rule-hair) solid var(--ink-faint);
	}

	/* The focus between rules in ink. The top one is drawn over the faint rule of the row above,
	   which its mask paints late unless this row is positioned too. */
	.first {
		position: relative;
		box-shadow: 0 calc(-1 * var(--rule-hair)) 0 var(--ink);
		/* Opened on, it leaves the nearest line above showing, so the context reads as going on. */
		scroll-margin-top: var(--space-6);
	}

	.last {
		border-bottom-color: var(--ink);
	}

	/* Lines beside the focus show less the further out they are, to nothing. */
	.faded {
		mask-image: linear-gradient(
			rgb(0 0 0 / calc(var(--top) * var(--context))),
			rgb(0 0 0 / calc(var(--bottom) * var(--context)))
		);
	}

	/* A speaker stands level with the first line of what they say. */
	.speaker,
	.line {
		align-self: first baseline;
		padding: var(--space-2) 0;
	}

	.speaker {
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
</style>
