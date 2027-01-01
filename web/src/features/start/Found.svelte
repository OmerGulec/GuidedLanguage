<script lang="ts">
	import type { SvelteMap } from 'svelte/reactivity';

	import type { ListRead } from '../../api/client';
	import Band from '../../ui/Band.svelte';
	import Bilingual from '../../ui/Bilingual.svelte';
	import Content from '../../ui/Content.svelte';
	import Fold from '../../ui/Fold.svelte';
	import Japanese from '../../ui/Japanese.svelte';
	import Key from '../../ui/Key.svelte';
	import Link from '../../ui/Link.svelte';
	import Notice from '../../ui/Notice.svelte';
	import Stack from '../../ui/Stack.svelte';
	import Text from '../../ui/Text.svelte';
	import Ticks, { type TickRow } from '../../ui/Ticks.svelte';
	import {
		already,
		checked,
		DOUBTFUL,
		found,
		inKanji,
		LEFT_OUT,
		leftOver,
		named,
		YOURS
	} from './wording';

	interface Props {
		list: ListRead;
		/** The boxes the learner turned, by word: on or off. */
		turned: SvelteMap<string, boolean>;
		reviewsADay: number;
		/** Whether the words were not kept, this device's clock being ahead of the server's. */
		clockAhead: boolean;
		busy: boolean;
		/** What the key says that marks everything ticked as known. */
		done: string;
		onstart: (words: string[]) => void;
		onchange: () => void;
	}

	let { list, turned, reviewsADay, clockAhead, busy, done, onstart, onchange }: Props = $props();

	type Line = ListRead['lines'][number];

	// The word each line is taken for is ticked, until the learner says otherwise. A word stands
	// under one id wherever it is offered, so its boxes turn together.
	const taken = $derived(
		new Set(list.lines.flatMap(({ words: [word] }) => (word === undefined ? [] : [word.row.id])))
	);
	const ticked = $derived(
		new Set(
			list.lines
				.flatMap(({ words }) => words.filter((word) => !word.yours).map(({ row }) => row.id))
				.filter((id) => turned.get(id) ?? taken.has(id))
		)
	);

	const coming = $derived(list.lines.filter(({ words }) => words.some((word) => !word.yours)));
	const doubtful = $derived(coming.filter(({ words }) => words.length > 1));
	const sure = $derived(coming.filter(({ words }) => words.length === 1));
	const yours = $derived(
		new Set(
			list.lines.flatMap(({ words }) => words.filter((word) => word.yours).map(({ row }) => row.id))
		)
	);

	// What the learner opened or closed. What asks something of them is open at first.
	let open = $state({ doubtful: true, missing: true, sure: false, twice: false });

	const rows = (lines: Line[]): TickRow[] =>
		lines.map(({ typed, words }) => ({
			typed,
			words: words.map(({ row, yours: known }) => ({
				id: row.id,
				written: row.written,
				reading: row.reading,
				means: row.means,
				ticked: known || ticked.has(row.id),
				fixed: known ? YOURS : null
			}))
		}));

</script>

{#snippet part(name: keyof typeof open, title: string, lines: string[])}
	{#if lines.length > 0}
		<Fold
			{title}
			note={lines.length.toLocaleString('en')}
			open={open[name]}
			onturn={(now) => (open[name] = now)}
		>
			<Stack gap="tight">
				<Text><Japanese>{named(lines)}</Japanese></Text>
				{#if name === 'missing'}<Text size="small">{LEFT_OUT}</Text>{/if}
			</Stack>
		</Fold>
	{/if}
{/snippet}

{#snippet words(name: keyof typeof open, title: string, lines: Line[])}
	{#if lines.length > 0}
		<Fold
			{title}
			note={lines.length.toLocaleString('en')}
			open={open[name]}
			onturn={(now) => (open[name] = now)}
		>
			<Stack gap="tight" wide>
				{#if name === 'doubtful'}<Text size="small">{DOUBTFUL}</Text>{/if}
				<Ticks rows={rows(lines)} onturn={(id, on) => turned.set(id, on)} />
			</Stack>
		</Fold>
	{/if}
{/snippet}

<Band title="Words you know" />
<Content>
	<Stack wide>
		{#if clockAhead}
			<Notice>This device's clock is ahead of the server's, so nothing was kept.</Notice>
		{/if}
		<Stack gap="tight">
			<Text size="lead" bold>{found(ticked.size)}</Text>
			{#if ticked.size > 0}
				<Text><Bilingual text={checked(ticked.size, reviewsADay, inKanji(list, ticked))} /></Text>
			{/if}
			{#if yours.size > 0}<Text>{already(yours.size, ticked.size > 0)}</Text>{/if}
			{#if list.left_over > 0}<Text>{leftOver(list.left_over)}</Text>{/if}
		</Stack>
		<Stack gap="tight" wide>
			{@render words('doubtful', 'Could be another word', doubtful)}
			{@render part('missing', 'Not found', list.missing)}
			{@render words('sure', 'Found', sure)}
			{@render part('twice', 'In your list twice', list.twice)}
		</Stack>
	</Stack>
	{#snippet actions()}
		<Key shortcut="Enter" disabled={busy} onpress={() => onstart([...ticked])}>{done}</Key>
		<Link disabled={busy} onpress={onchange}>Change the list</Link>
	{/snippet}
</Content>
