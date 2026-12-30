<script lang="ts">
	import type { Snippet } from 'svelte';

	import type { Added, GrammarRow, Item } from '../../api/client';
	import Band from '../../ui/Band.svelte';
	import Content from '../../ui/Content.svelte';
	import Entries from '../../ui/Entries.svelte';
	import Key from '../../ui/Key.svelte';
	import Label from '../../ui/Label.svelte';
	import Link from '../../ui/Link.svelte';
	import Mark from '../../ui/Mark.svelte';
	import Notice from '../../ui/Notice.svelte';
	import Stack from '../../ui/Stack.svelte';
	import Text from '../../ui/Text.svelte';
	import UnmetWord from '../../ui/UnmetWord.svelte';
	import AddedWord from './AddedWord.svelte';
	import { entry, standing } from './wording';

	interface Props {
		found: Item;
		/** The word's entry or the lesson, as the study steps show it, with what is said here of
		 * how the item stands. */
		page: Snippet<[Item, Snippet]>;
		/** What came of what the learner just said of it. */
		noted: string | null;
		/** Whether it was not kept, this device's clock being ahead of the server's. */
		clockAhead: boolean;
		onback: () => void;
		onforgot: () => void;
		onlearn: () => void;
		onleave: () => void;
		onknow: () => void;
		/** What the learner says of a word they chose. */
		ontell: (told: Partial<Pick<Added, 'meaning' | 'source'>>) => void;
	}

	let {
		found,
		page,
		noted,
		clockAhead,
		onback,
		onforgot,
		onlearn,
		onleave,
		onknow,
		ontell
	}: Props = $props();

	const said = $derived(standing(found));
	const added = $derived(found.kind === 'word' ? found.added : null);
	const unmet = $derived(found.kind === 'word' && added === null ? found.unmet : null);
</script>

{#snippet stands()}
	{#if clockAhead}
		<Notice>This device's clock is ahead of the server's, so that was not kept.</Notice>
	{/if}
	{#if noted !== null}<Text>{noted}</Text>{/if}
	{#if said !== null}
		<Text>
			{#if found.row.standing !== 'coming'}<Mark standing={found.row.standing} />{/if}{said}
		</Text>
	{/if}
	{#if unmet !== null && unmet !== 'grammar'}
		<Stack><UnmetWord offered={unmet} {onlearn} {onleave} {onknow} /></Stack>
	{/if}
	{#if found.kind === 'word' && added !== null}
		<AddedWord {added} meanings={found.meanings} {ontell} {onleave} />
	{/if}
	{#if found.stands.forgotten_by.length > 0}
		<Link note="It counts as a miss and comes back in today's reviews." onpress={onforgot}>
			I forgot this
		</Link>
	{/if}
{/snippet}

{#snippet related(label: string, rows: GrammarRow[], more = 0)}
	{#if rows.length + more > 0}
		<Stack gap="tight">
			<Label>{label}</Label>
			<Entries set="forms" entries={rows.map((row) => entry(row))} />
			{#if more > 0}<Text>{rows.length > 0 ? `${more} more to come.` : `${more} to come.`}</Text>{/if}
		</Stack>
	{/if}
{/snippet}

<Band title={found.kind === 'word' ? 'Word' : 'Grammar'} />
<Content>
	<Stack gap="loose">
		{@render page(found, stands)}
		{#if found.kind === 'grammar'}
			{@render related('It builds on', found.builds_on)}
			{@render related('Other uses of this form', found.other_uses, found.other_uses_coming)}
			{@render related('It leads to', found.leads_to)}
		{/if}
	</Stack>
	{#snippet actions()}
		<Key shortcut="Escape" onpress={onback}>Back</Key>
	{/snippet}
</Content>
