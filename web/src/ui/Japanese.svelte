<script lang="ts">
	import type { Snippet } from 'svelte';

	interface Props {
		size?: 'body' | 'lead' | 'title' | 'forms' | 'word';
		/** How many letters have to stay on one line, which are set smaller where there is no room. */
		letters?: number | undefined;
		children: Snippet;
	}

	let { size = 'body', letters, children }: Props = $props();
</script>

<span lang="ja" class={size} style:--letters={letters}>{@render children()}</span>

<style>
	span {
		font-family: var(--mincho);
	}

	.lead {
		font-size: var(--type-lead);
	}

	.title {
		font-size: var(--type-title);
	}

	.forms {
		display: block;
		font-size: min(var(--type-kanji), var(--word-room) / var(--letters, 1));
		line-height: 1.3;
	}

	.word {
		display: block;
		font-size: min(var(--type-word), var(--word-room) / var(--letters, 1));
		line-height: 1.1;
		white-space: nowrap;
	}
</style>
