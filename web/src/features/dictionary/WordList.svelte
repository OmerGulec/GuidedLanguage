<script lang="ts">
	import { answered } from '../../api/answered';
	import { wordList, type Show, type WordList } from '../../api/client';
	import { back } from '../../ui/back';
	import Content from '../../ui/Content.svelte';
	import { KeptFolds, keptPlace } from '../../ui/kept.svelte';
	import Waiting from '../../ui/Waiting.svelte';
	import Words from './Words.svelte';

	let { show }: { show: Show } = $props();

	let found = $state<{ show: Show; list: WordList } | null>(null);

	$effect(() => {
		const asked = show;
		void answered(wordList(asked)).then((list) => {
			if (list !== undefined && asked === show) found = { show: asked, list };
		});
	});

	const folds = new KeptFolds('words');
	keptPlace('words', () => found?.show === show);
</script>

{#if found !== null}
	{@const { parts, next } = found.list}
	<Words
		show={found.show}
		{parts}
		{next}
		open={(part, title) => folds.open(title, part === parts[0])}
		onturn={(title, open) => folds.turn(title, open)}
		onback={() => back('/dictionary')}
	/>
{:else}
	<Content><Waiting>One moment…</Waiting></Content>
{/if}
