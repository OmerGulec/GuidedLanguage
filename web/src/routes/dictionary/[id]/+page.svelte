<script lang="ts">
	import { page } from '$app/state';
	import type { Snippet } from 'svelte';

	import type { Item } from '../../../api/client';
	import ItemPage from '../../../features/dictionary/ItemPage.svelte';
	import Examples from '../../../features/study/Examples.svelte';
	import Lesson from '../../../features/study/Lesson.svelte';
	import WordEntry from '../../../features/study/WordEntry.svelte';
	import { metIn } from '../../../ui/address';
</script>

{#snippet entry(found: Item, stands: Snippet)}
	{#if found.kind === 'word'}
		{@const asked = found.added !== null && found.meanings.length > 0}
		<WordEntry word={found.item} spelling={found.row.written} passage={null} marks={[]} {asked}>
			{@render stands()}
		</WordEntry>
	{:else}
		<Lesson item={found.item}>{@render stands()}</Lesson>
	{/if}
	<Examples examples={found.examples} />
{/snippet}

<ItemPage id={page.params.id ?? ''} page={entry} met={metIn(page.url.searchParams)} />
