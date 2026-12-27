<script lang="ts">
	import type { Snippet } from 'svelte';

	import Band from '../../ui/Band.svelte';
	import Content from '../../ui/Content.svelte';
	import Entries from '../../ui/Entries.svelte';
	import Key from '../../ui/Key.svelte';
	import Label from '../../ui/Label.svelte';
	import Link from '../../ui/Link.svelte';
	import Mark from '../../ui/Mark.svelte';
	import Stack from '../../ui/Stack.svelte';
	import Text from '../../ui/Text.svelte';
	import type { GrammarItem, GrammarRow, WordItem } from './answers';
	import { entry, standing } from './wording';

	interface Props {
		found: WordItem | GrammarItem;
		/** The word's entry or the lesson, as the study steps show it, with what is said here of
		 * how the item stands. */
		page: Snippet<[Snippet]>;
		onback: () => void;
		onforgot: () => void;
		onlearn: () => void;
		onknow: () => void;
	}

	let { found, page, onback, onforgot, onlearn, onknow }: Props = $props();

	const said = $derived(standing(found));
	const unmet = $derived(found.kind === 'word' ? found.unmet : null);
</script>

{#snippet stands()}
	{#if said !== null}
		<Text>
			{#if found.row.status !== 'to come'}<Mark standing={found.row.status} />{/if}{said}
		</Text>
	{/if}
	{#if unmet === 'chosen'}
		<Text>You chose to learn this. It will come with your new words.</Text>
	{:else if unmet === 'full'}
		<Text>Twenty words you chose are waiting to be learned.</Text>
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
		{@render page(stands)}
		{#if found.kind === 'grammar'}
			{@render related('It builds on', found.after)}
			{@render related('Other uses of this form', found.same, found.same_to_come)}
			{@render related('It leads to', found.before)}
		{/if}
	</Stack>
	{#snippet actions()}
		<Key shortcut="Escape" onpress={onback}>Back</Key>
		{#if unmet === 'learnable'}<Link onpress={onlearn}>Learn this</Link>{/if}
		{#if unmet !== null}<Link onpress={onknow}>I know this</Link>{/if}
		{#if found.row.status === 'held' && found.next.when === 'days'}
			<Link onpress={onforgot}>I forgot this</Link>
		{/if}
	{/snippet}
</Content>
