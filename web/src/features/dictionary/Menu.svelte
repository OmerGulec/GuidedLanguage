<script lang="ts">
	import type { Found as FoundRows, Overview, Standing } from '../../api/client';
	import Band from '../../ui/Band.svelte';
	import Content from '../../ui/Content.svelte';
	import Link from '../../ui/Link.svelte';
	import { MARK_NAMES } from '../../ui/Mark.svelte';
	import Search from '../../ui/Search.svelte';
	import Stack from '../../ui/Stack.svelte';
	import Tally from '../../ui/Tally.svelte';
	import Text from '../../ui/Text.svelte';
	import Found from './Found.svelte';
	import { cameAlong, learned, listHref, tooLong } from './wording';

	interface Props {
		overview: Overview;
		typed: string;
		/** The last that was found, and what was typed for it; null while nothing is typed. */
		found: { typed: string; rows: FoundRows } | null;
		/** The list open beside the menu. */
		current?: string | undefined;
	}

	let { overview, typed = $bindable(), found, current }: Props = $props();

	const long = $derived(tooLong(typed));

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
			label="Find a word or grammar, or paste a sentence"
			hint="Type it as you saw it, how it is read, or what it means; or a whole sentence, to learn a word from it."
			bind:value={typed}
		/>
		{#if long !== null}
			<Text>{long}</Text>
		{:else if found !== null}
			<Found typed={found.typed} found={found.rows} />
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
							part: true,
							counts: counts(standing)
						}))
					],
					[{ name: MARK_NAMES.coming, counts: counts('coming') }]
				]}
				{current}
			/>
			{#if overview.came_along > 0}<Text>{cameAlong(overview.came_along)}</Text>{/if}
			{#if overview.often > 0}
				<Link href="/dictionary/often-missed">
					The {overview.often === 1 ? 'one' : overview.often} you miss most
				</Link>
			{/if}
		{/if}
	</Stack>
</Content>
