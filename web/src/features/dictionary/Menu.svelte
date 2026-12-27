<script lang="ts">
	import Band from '../../ui/Band.svelte';
	import Content from '../../ui/Content.svelte';
	import Link from '../../ui/Link.svelte';
	import { MARK_NAMES, type Standing } from '../../ui/Mark.svelte';
	import Search from '../../ui/Search.svelte';
	import Stack from '../../ui/Stack.svelte';
	import Tally from '../../ui/Tally.svelte';
	import Found from './Found.svelte';
	import type { ItemRow, Overview } from './answers';
	import { learned, listHref } from './wording';

	interface Props {
		overview: Overview;
		typed: string;
		/** What was found for what is typed; null while nothing is. */
		found: { rows: ItemRow[]; parts: boolean } | null;
		/** The list open beside the menu. */
		current?: string | undefined;
	}

	let { overview, typed = $bindable(), found, current }: Props = $props();

	const MET: Standing[] = ['held', 'fading', 'missed'];

	const counts = (standing: Standing) => [
		{ amount: overview.words[standing], href: listHref('words', standing) },
		{ amount: overview.grammar[standing], href: listHref('grammar', standing) }
	];
	const sums = $derived([
		{ amount: learned(overview.words), href: listHref('words', 'learned') },
		{ amount: learned(overview.grammar), href: listHref('grammar', 'learned') }
	]);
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
				columns={[
					{ name: 'Words', href: listHref('words', 'all') },
					{ name: 'Grammar', href: listHref('grammar', 'all') }
				]}
				groups={[
					[
						{ name: 'Learned', counts: sums },
						...MET.map((standing) => ({
							name: MARK_NAMES[standing],
							standing,
							counts: counts(standing)
						}))
					],
					[{ name: 'To come', counts: counts('to come') }]
				]}
				{current}
			/>
			{#if overview.often > 0}
				<Link href="/dictionary/often-missed">The {overview.often} you miss most</Link>
			{/if}
		{/if}
	</Stack>
</Content>
