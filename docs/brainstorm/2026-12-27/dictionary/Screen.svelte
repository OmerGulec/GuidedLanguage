<script lang="ts">
	import Layout from '/src/routes/+layout.svelte';
	import Course from '/src/features/dictionary/Course.svelte';
	import Item from '/src/features/dictionary/Item.svelte';
	import Menu from '/src/features/dictionary/Menu.svelte';
	import Often from '/src/features/dictionary/Often.svelte';
	import Words from '/src/features/dictionary/Words.svelte';
	import Examples from '/src/features/study/Examples.svelte';
	import Lesson from '/src/features/study/Lesson.svelte';
	import WordEntry from '/src/features/study/WordEntry.svelte';
	import Facing from '/src/ui/Facing.svelte';

	let { part, phone, ...shown } = $props();

	const next = (section) => section.rows.some((row) => shown.next.includes(row.id));
</script>

{#snippet word(stands)}
	<WordEntry word={shown.item.item} spelling={shown.item.row.written} passage={null} marks={[]}>
		{@render stands()}
	</WordEntry>
	<Examples examples={shown.item.examples} />
{/snippet}

{#snippet lesson(stands)}
	<Lesson item={shown.item.item}>{@render stands()}</Lesson>
	<Examples examples={shown.item.examples} />
{/snippet}

<Layout>
	{#if part === 'item'}
		<Item found={shown.item} page={shown.item.kind === 'word' ? word : lesson} />
	{:else}
		<Facing phone={part === 'front' ? 'left' : 'right'}>
			{#snippet left()}
				<Menu overview={shown.overview} typed={shown.typed ?? ''} found={shown.found ?? null} current={shown.current} />
			{/snippet}
			{#snippet right()}
				{#if part === 'words'}
					<Words show={shown.show} bands={shown.bands} next={shown.next} onback={() => {}} />
				{:else if part === 'often'}
					<Often rows={shown.often} onback={() => {}} />
				{:else}
					<Course show={shown.show} sections={shown.course} next={shown.next} opened={phone ? next : () => true} onback={() => {}} />
				{/if}
			{/snippet}
		</Facing>
	{/if}
</Layout>
