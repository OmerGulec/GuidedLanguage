<script lang="ts">
	import { page } from '$app/state';
	import type { Snippet } from 'svelte';

	import type { Item } from '../../../api/client';
	import ItemPage from '../../../features/dictionary/ItemPage.svelte';
	import Examples from '../../../features/study/Examples.svelte';
	import Lesson from '../../../features/study/Lesson.svelte';
	import WordEntry from '../../../features/study/WordEntry.svelte';
</script>

{#snippet entry(found: Item, stands: Snippet)}
	{#if found.kind === 'word'}
		<WordEntry word={found.item} spelling={found.row.written} passage={null} marks={[]}>
			{@render stands()}
		</WordEntry>
	{:else}
		<Lesson item={found.item}>{@render stands()}</Lesson>
	{/if}
	<Examples examples={found.examples} />
{/snippet}

<ItemPage id={page.params.id ?? ''} page={entry} />
