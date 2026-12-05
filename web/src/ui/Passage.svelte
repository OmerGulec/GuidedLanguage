<script lang="ts" module>
	import type { Span } from './spans';

	export interface Tap extends Span {
		/** Unknown in the spot colour, fading underlined in it, known plain. */
		status: 'known' | 'fading' | 'unknown';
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
	}

	let { text, ruby = [], marks = [], taps = [], picked = null, onpick }: Props = $props();

	const pieces = $derived(cut(text, taps));

	function runs(start: number, end: number) {
		return cut(text.slice(start, end), within(marks, start, end)).map((run) => ({
			...run,
			ruby: within(ruby, start + run.start, start + run.end)
		}));
	}

	function key(press: () => void): (event: KeyboardEvent) => void {
		return (event) => {
			if (event.key !== 'Enter' && event.key !== ' ') return;
			// The screen's own Enter key would act too.
			event.preventDefault();
			event.stopPropagation();
			press();
		};
	}

	const isPicked = (tap: Tap): boolean => picked?.start === tap.start && picked.end === tap.end;
</script>

{#snippet marked(start: number, end: number)}{#each runs(start, end) as run, n (n)}{#if run.span !== null}<mark><Printed text={run.text} ruby={run.ruby} /></mark>{:else}<Printed text={run.text} ruby={run.ruby} />{/if}{/each}{/snippet}

<p lang="ja">
	{#each pieces as piece, n (n)}{#if piece.span !== null && onpick !== undefined}{@const tap = piece.span}<span
				class="tap {tap.status}"
				role="button"
				tabindex="0"
				aria-pressed={isPicked(tap)}
				onclick={() => onpick(tap)}
				onkeydown={key(() => onpick(tap))}>{@render marked(piece.start, piece.end)}</span
			>{:else}{@render marked(piece.start, piece.end)}{/if}{/each}
</p>

<style>
	p {
		margin: 0;
		font-family: var(--mincho);
		font-size: var(--type-sentence);
		line-height: 1.5;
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
		color: var(--ink-hover);
	}

	.unknown,
	.unknown:hover {
		color: var(--spot);
	}

	.fading {
		text-decoration: underline dotted var(--spot);
		text-decoration-thickness: var(--rule-light);
		text-underline-offset: 0.2em;
	}

	.tap[aria-pressed='true'] {
		background: var(--ink);
		color: var(--paper);
	}

	.tap:focus-visible {
		outline: 2px solid var(--ink);
		outline-offset: 2px;
	}
</style>
