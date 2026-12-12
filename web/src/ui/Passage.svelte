<script lang="ts" module>
	import type { Span } from './spans';

	export interface Tap extends Span {
		/** Drawn under it in the spot colour: solid when unknown, dotted when only partly held. */
		status: 'known' | 'new' | 'fading' | 'partly' | 'unknown';
		/** Its ink: what the word does, or grammar. */
		role: 'thing' | 'action' | 'describing' | 'other' | 'grammar';
	}
</script>

<script lang="ts" generics="T extends Tap">
	import Printed from './Printed.svelte';
	import { cut, within } from './spans';

	interface Ruby extends Span {
		kana: string;
	}

	interface Props {
		text: string;
		/** Readings printed over kanji. */
		ruby?: Ruby[];
		/** Where the item being studied stands in the text. */
		marks?: Span[];
		/** Parts of the text that can be tapped, and the one tapped last. */
		taps?: T[];
		picked?: Span | null;
		onpick?: (tap: T) => void;
		/** A sentence alone, or a line among many of a text. */
		size?: 'sentence' | 'line';
		/** A fine rule under each tap and a little space after it, where one word ends. */
		boundaries?: boolean;
	}

	let {
		text,
		ruby = [],
		marks = [],
		taps = [],
		picked = null,
		onpick,
		size = 'sentence',
		boundaries = false
	}: Props = $props();

	const pieces = $derived(cut(text, taps));

	function runs(start: number, end: number) {
		return cut(text.slice(start, end), within(marks, start, end)).map((run) => ({
			...run,
			ruby: within(ruby, start + run.start, start + run.end)
		}));
	}

	/** Picks a tap and keeps it in sight, above whatever its entry covers. */
	function choose(tap: T, element: HTMLElement): void {
		onpick?.(tap);
		element.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
	}

	/** Whether a key pressed on a tap picks it. Such a key goes no further, or the screen's own
	 * Enter key would act too. */
	function picks(event: KeyboardEvent): boolean {
		if (event.key !== 'Enter' && event.key !== ' ') return false;
		event.preventDefault();
		event.stopPropagation();
		return true;
	}

	const isPicked = (tap: Tap): boolean => picked?.start === tap.start && picked.end === tap.end;
</script>

{#snippet marked(start: number, end: number)}{#each runs(start, end) as run, n (n)}{#if run.span !== null}<mark><Printed text={run.text} ruby={run.ruby} /></mark>{:else}<Printed text={run.text} ruby={run.ruby} />{/if}{/each}{/snippet}

<p lang="ja" class={size} class:boundaries>
	{#each pieces as piece, n (n)}{#if piece.span !== null && onpick !== undefined}{@const tap = piece.span}<span
				class="tap {tap.status} {tap.role}"
				role="button"
				tabindex="0"
				aria-pressed={isPicked(tap)}
				onclick={(event) => choose(tap, event.currentTarget)}
				onkeydown={(event) => {
					if (picks(event)) choose(tap, event.currentTarget);
				}}>{@render marked(piece.start, piece.end)}</span
			>{:else}{@render marked(piece.start, piece.end)}{/if}{/each}
</p>

<style>
	p {
		margin: 0;
		font-family: var(--mincho);
		line-height: 1.5;
	}

	.sentence {
		font-size: var(--type-sentence);
	}

	.line {
		font-size: var(--type-line);
	}

	mark {
		background: none;
		color: inherit;
		border-bottom: var(--rule-heavy) solid var(--ink);
	}

	.tap {
		cursor: pointer;
	}

	.tap:hover {
		background: var(--paper-hover);
	}

	.action {
		color: var(--ink-action);
	}

	.describing {
		color: var(--ink-describing);
	}

	.grammar {
		color: var(--ink-grammar);
	}

	.boundaries .tap {
		margin-inline-end: var(--word-space);
		text-decoration-line: underline;
		text-decoration-color: var(--ink-boundary);
		text-decoration-thickness: var(--rule-hair);
		text-underline-offset: 0.25em;
	}

	/* What the learner knows takes the place of the boundary's rule. */
	.tap.unknown,
	.tap.new,
	.tap.fading,
	.tap.partly {
		text-decoration-line: underline;
		text-decoration-color: var(--spot);
		text-decoration-thickness: var(--rule-light);
		text-underline-offset: 0.25em;
	}

	.tap.new,
	.tap.fading,
	.tap.partly {
		text-decoration-style: dotted;
	}

	.tap[aria-pressed='true'] {
		background: var(--ink);
		color: var(--paper);
	}

	.tap:focus-visible {
		outline: 2px solid var(--ink);
		outline-offset: 2px;
	}

	/* On a phone the entry is a sheet over the keys and the places, which a tapped word must
	 * stay above. */
	@media (max-width: 640px) {
		.tap {
			scroll-margin-bottom: calc(
				var(--sheet-height) + var(--key-height) + var(--bar-height) + var(--space-5)
			);
		}
	}
</style>
