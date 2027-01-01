<script lang="ts">
	import { bilingual } from './bilingual';

	/** English with Japanese words in it, each set as Japanese. */
	let { text }: { text: string } = $props();
</script>

{#each bilingual(text) as part, n (n)}{#if part.japanese}<span lang="ja">{part.text}</span>{:else}{part.text}{/if}{/each}

<style>
	span {
		font-family: var(--mincho);
	}
</style>
