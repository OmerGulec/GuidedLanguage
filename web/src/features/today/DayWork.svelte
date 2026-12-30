<script lang="ts">
	import { goto } from '$app/navigation';

	import type { Today } from '../../api/client';
	import Band from '../../ui/Band.svelte';
	import Cards from '../../ui/Cards.svelte';
	import Content from '../../ui/Content.svelte';
	import Key from '../../ui/Key.svelte';
	import Label from '../../ui/Label.svelte';
	import Link from '../../ui/Link.svelte';
	import { MARK_NAMES } from '../../ui/Mark.svelte';
	import { phone } from '../../ui/narrow';
	import Pieces from '../../ui/Pieces.svelte';
	import Stack from '../../ui/Stack.svelte';
	import Steps from '../../ui/Steps.svelte';
	import Tally from '../../ui/Tally.svelte';
	import Text from '../../ui/Text.svelte';
	import { addedSoFar, dated, drawn, listHref, size, stepsOf, TITLES, tomorrow } from './wording';

	interface Props {
		day: Today;
		/** The first line of the next reading, once Reading is next and it is known. */
		starts: string | null;
		/** The list open beside the day, where there is one. */
		open: string | undefined;
	}

	let { day, starts, open }: Props = $props();

	// A phone has room for the first few of the list a laptop shows beside the day.
	const SHOWN_UNDER = 3;

	const steps = $derived(stepsOf(day, starts));
	// The first step with something left; none once the day is done.
	const current = $derived(steps.findIndex((step) => step.href !== null));
	const next = $derived(steps[current]?.href ?? null);
	const brings = $derived(day.tomorrow === null ? null : tomorrow(day.tomorrow));

	const under = $derived(phone.current ? day.beside : null);
	const first = $derived(
		under === null ? [] : under.groups.flatMap((group) => group.cards).slice(0, SHOWN_UNDER)
	);

	const row = (
		name: string,
		show: 'held' | 'back' | 'learned' | 'fading',
		counts: { words: number; grammar: number }
	) => ({
		name,
		counts: [
			{ amount: counts.words, href: listHref(show, 'words') },
			{ amount: counts.grammar, href: listHref(show, 'grammar') }
		]
	});

	const { held, back, learned, fading } = $derived(day.stands);
	const stands = $derived([
		{ ...row(MARK_NAMES.held, 'held', held), standing: 'held' as const },
		...(back === null ? [] : [{ ...row('back today', 'back', back), part: true }]),
		...(learned === null ? [] : [{ ...row('new today', 'learned', learned), part: true }]),
		{ ...row(MARK_NAMES.fading, 'fading', fading), standing: 'fading' as const }
	]);
</script>

{#snippet keys()}
	{#if next === null}
		<Key onpress={() => goto('/library')}>Read more</Key>
	{:else}
		<Key shortcut="Enter" onpress={() => goto(next)}>Continue</Key>
	{/if}
{/snippet}

<Band title="Today" note={dated(day.day)} />
<!-- A phone holds the key at the bottom; beside a list it stands under the steps it goes on with. -->
<Content actions={phone.current ? keys : undefined}>
	<Stack gap="loose">
		<Steps label="The day's work" {steps} current={next === null ? null : current} {open} />
		{#if next === null}
			<Stack gap="tight">
				<Text size="lead" bold>Done for today.</Text>
				{#if brings !== null}<Text>{brings}</Text>{/if}
			</Stack>
		{/if}
		{#if !phone.current}{@render keys()}{/if}
		<Tally
			label="How much you know, and how much is fading"
			columns={[{ name: 'Words' }, { name: 'Grammar' }]}
			groups={[stands]}
			current={open}
		/>
		<Stack gap="tight">
			<Text><Pieces pieces={addedSoFar(day)} current={open} /></Text>
			<Link href="/dictionary">Add a word</Link>
		</Stack>
		{#if under !== null && first.length > 0}
			<Stack gap="tight" wide>
				<Label>{TITLES[under.show]}</Label>
				<Cards cards={first.map(drawn)} />
				{#if size(under) > first.length}
					<Link href={listHref(under.show)}>All {size(under)}</Link>
				{/if}
			</Stack>
		{/if}
	</Stack>
</Content>
