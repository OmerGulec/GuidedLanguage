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

	const unmet = $derived(found.row.status === 'to come');
</script>

{#snippet stands()}
	<Text>{#if !unmet}<Mark standing={found.row.status} />{/if}{standing(found)}</Text>
{/snippet}

{#snippet related(label: string, rows: GrammarRow[])}
	{#if rows.length > 0}
		<Stack gap="tight">
			<Label>{label}</Label>
			<Entries set="forms" entries={rows.map((row) => entry(row))} />
		</Stack>
	{/if}
{/snippet}

<Band title={found.kind === 'word' ? 'Word' : 'Grammar'} />
<Content>
	<Stack gap="loose">
		{@render page(stands)}
		{#if found.kind === 'grammar'}
			{@render related('It builds on', found.after)}
			{@render related('Other uses of this form', found.same)}
			{@render related('It leads to', found.before)}
		{/if}
	</Stack>
	{#snippet actions()}
		<Key shortcut="Escape" onpress={onback}>Back</Key>
		{#if unmet}
			{#if found.kind === 'word'}<Link onpress={onlearn}>Learn this</Link>{/if}
			<Link onpress={onknow}>I know this</Link>
		{:else}
			<Link onpress={onforgot}>I forgot this</Link>
		{/if}
	{/snippet}
</Content>
