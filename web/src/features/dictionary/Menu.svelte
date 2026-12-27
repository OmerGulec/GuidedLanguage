<script lang="ts">
	import Band from '../../ui/Band.svelte';
	import Content from '../../ui/Content.svelte';
	import Link from '../../ui/Link.svelte';
	import Mark from '../../ui/Mark.svelte';
	import Search from '../../ui/Search.svelte';
	import Stack from '../../ui/Stack.svelte';
	import Tally from '../../ui/Tally.svelte';
	import Found from './Found.svelte';
	import type { ItemRow, Overview } from './answers';
	import { listHref, NAMES, STANDINGS } from './wording';

	interface Props {
		overview: Overview;
		typed: string;
		/** What was found for what is typed; null while nothing is. */
		found: { rows: ItemRow[]; parts: boolean } | null;
		/** The list open beside the menu. */
		current?: string | undefined;
	}

	let { overview, typed = $bindable(), found, current }: Props = $props();

	const row = (show: 'all' | (typeof STANDINGS)[number]) => ({
		name: NAMES[show],
		counts: [
			{ amount: overview.words[show], href: listHref('words', show) },
			{ amount: overview.grammar[show], href: listHref('grammar', show) }
		]
	});
</script>

<Band title="Dictionary" />
<Content>
	<Stack gap="loose">
		<Search
			label="Find a word or grammar"
			hint="Type it as you saw it, how it is read, or what it means."
			bind:value={typed}
		/>
		{#if found !== null}
			<Found {typed} rows={found.rows} parts={found.parts} />
		{:else}
			<Tally
				label="What you have learned and what is to come"
				columns={['Words', 'Grammar']}
				rows={STANDINGS.map(row)}
				total={row('all')}
				{current}
			>
				{#snippet mark(n)}<Mark standing={STANDINGS[n] ?? 'to come'} />{/snippet}
			</Tally>
			{#if overview.often > 0}
				<Link href="/dictionary/often-missed">The {overview.often} you miss most</Link>
			{/if}
		{/if}
	</Stack>
</Content>
