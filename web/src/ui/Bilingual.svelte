<script lang="ts">
	/** English with Japanese words in it, each set as Japanese. */
	let { text }: { text: string } = $props();

	const JAPANESE = /([\u3005\u3041-\u30ff\u3400-\u4dbf\u4e00-\u9fff]+)/;

	// Split at a captured pattern, every other piece is what it matched.
	const pieces = $derived(text.split(JAPANESE));
</script>

{#each pieces as piece, n (n)}{#if n % 2 === 1}<span lang="ja">{piece}</span>{:else}{piece}{/if}{/each}

<style>
	span {
		font-family: var(--mincho);
	}
</style>
