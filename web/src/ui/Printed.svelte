<script lang="ts">
	import { cut, type Span } from './spans';

	interface Ruby extends Span {
		kana: string;
	}

	interface Props {
		text: string;
		/** Readings printed over kanji, at spans of the text. */
		ruby?: Ruby[];
	}

	let { text, ruby = [] }: Props = $props();

	const pieces = $derived(cut(text, ruby));
</script>

{#each pieces as piece, n (n)}{#if piece.span === null}{piece.text}{:else}<ruby>{piece.text}<rt>{piece.span.kana}</rt></ruby>{/if}{/each}

<style>
	ruby {
		/* A reading wider than its kanji leaves them together rather than spreading them apart. */
		ruby-align: center;
	}

	rt {
		font-size: var(--type-ruby);
	}
</style>
