<script lang="ts">
	import Printed from './Printed.svelte';
	import { cut, within, type Span } from './spans';

	interface Ruby extends Span {
		kana: string;
	}

	interface Props {
		text: string;
		/** Readings printed over kanji. */
		ruby?: Ruby[];
		/** Where the item being studied stands in the text. */
		marks?: Span[];
	}

	let { text, ruby = [], marks = [] }: Props = $props();

	const runs = $derived(cut(text, marks));
</script>

<p lang="ja">
	{#each runs as run, n (n)}{#if run.span !== null}<mark><Printed text={run.text} ruby={within(ruby, run.start, run.end)} /></mark>{:else}<Printed text={run.text} ruby={within(ruby, run.start, run.end)} />{/if}{/each}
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
</style>
