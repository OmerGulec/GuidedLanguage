<script lang="ts" module>
	import type { Span } from './spans';

	export interface Tap extends Span {
		/** Drawn under it in the spot colour: solid when unknown, dotted when only partly held. */
		status: 'known' | 'new' | 'fading' | 'partly' | 'unknown';
		/** Its ink: what the word does, grammar, or a name, inked as things and people are. */
		role: 'thing' | 'action' | 'describing' | 'other' | 'grammar' | 'name';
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
		/** Whether what is marked is left out, a gap in its place. */
		blank?: boolean;
		/** The words of the text, inked and underlined, tapped where `onpick` is given; and the
		 * one tapped last. */
		taps?: T[];
		picked?: Span | null;
		onpick?: (tap: T) => void;
		/** The tap the keyboard cursor is on, which holds the focus, so Enter picks it. */
		cursor?: Span | null;
		/** A sentence alone, or a line among many of a text. */
		size?: 'sentence' | 'line';
		/** A fine rule under each tap and a little space after it, where one word ends. */
		boundaries?: boolean;
		/** The ink of each tap: what it does, what the learner knows, or black alone. */
		colour?: 'role' | 'knowledge' | 'off';
	}

	let {
		text,
		ruby = [],
		marks = [],
		blank = false,
		taps = [],
		picked = null,
		onpick,
		cursor = null,
		size = 'sentence',
		boundaries = false,
		colour = 'role'
	}: Props = $props();

	const pieces = $derived(cut(text, taps));

	let paragraph = $state<HTMLElement>();

	// The cursor is the focus: it follows the cursor here and leaves when the cursor does.
	$effect(() => {
		if (paragraph === undefined) return;
		const focused = document.activeElement;
		if (cursor === null) {
			if (focused instanceof HTMLElement && paragraph.contains(focused)) focused.blur();
			return;
		}
		const tap = paragraph.querySelector<HTMLElement>(`[data-start="${cursor.start}"]`);
		tap?.focus({ preventScroll: true });
		tap?.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
	});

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

{#snippet marked(start: number, end: number)}{#each runs(start, end) as run, n (n)}{#if run.span !== null && blank}<span class="gap" role="img" aria-label="gap"></span>{:else if run.span !== null}<mark><Printed text={run.text} ruby={run.ruby} /></mark>{:else}<Printed text={run.text} ruby={run.ruby} />{/if}{/each}{/snippet}

<p lang="ja" class="{size} {colour}" class:boundaries class:tappable={taps.length > 0} bind:this={paragraph}>
	{#each pieces as piece, n (n)}{#if piece.span === null}{@render marked(piece.start, piece.end)}{:else if onpick === undefined}<span
				class="word {piece.span.status} {piece.span.role}"
				>{@render marked(piece.start, piece.end)}</span
			>{:else}{@const tap = piece.span}<span
				class="word tap {tap.status} {tap.role}"
				role="button"
				tabindex="-1"
				data-start={tap.start}
				aria-pressed={isPicked(tap)}
				onclick={(event) => choose(tap, event.currentTarget)}
				onkeydown={(event) => {
					if (picks(event)) choose(tap, event.currentTarget);
				}}>{@render marked(piece.start, piece.end)}</span
			>{/if}{/each}
</p>

<style>
	p {
		margin: 0;
		font-family: var(--mincho);
		line-height: 1.5;
	}

	/* Room for the readings of a row under the lines drawn below the words of the row above. */
	.tappable {
		line-height: 1.8;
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

	.gap {
		display: inline-block;
		min-width: 2.4em;
		border-bottom: var(--rule-heavy) solid var(--ink);
	}

	.tap {
		cursor: pointer;
	}

	.tap:hover {
		background: var(--paper-hover);
	}

	.role .action {
		color: var(--ink-action);
	}

	.role .describing {
		color: var(--ink-describing);
	}

	.role .grammar {
		color: var(--ink-grammar);
	}

	.knowledge .new,
	.knowledge .fading,
	.knowledge .partly {
		color: var(--spot-deep);
	}

	.knowledge .unknown {
		color: var(--spot);
	}

	.boundaries .word {
		margin-inline-end: var(--word-space);
		text-decoration-line: underline;
		text-decoration-color: var(--ink-boundary);
		text-decoration-thickness: var(--rule-hair);
		text-underline-offset: 0.25em;
	}

	/* What the learner knows takes the place of the boundary's rule. */
	.word.unknown,
	.word.new,
	.word.fading,
	.word.partly {
		text-decoration-line: underline;
		text-decoration-color: var(--spot);
		text-decoration-thickness: var(--rule-light);
		text-underline-offset: 0.25em;
	}

	.word.new,
	.word.fading,
	.word.partly {
		text-decoration-style: dotted;
	}

	.tap[aria-pressed='true'] {
		background: var(--ink);
		color: var(--paper);
	}

	/* The keyboard cursor, drawn close so it does not cover the words beside it. */
	.tap:focus-visible {
		outline: 2px solid var(--ink);
		outline-offset: 0;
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
