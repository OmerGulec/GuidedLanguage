<script lang="ts">
	import type { Found, ItemRow } from '../../api/client';
	import Entries from '../../ui/Entries.svelte';
	import Japanese from '../../ui/Japanese.svelte';
	import Label from '../../ui/Label.svelte';
	import MarkKey from '../../ui/MarkKey.svelte';
	import Stack from '../../ui/Stack.svelte';
	import Text from '../../ui/Text.svelte';
	import { entry } from './wording';

	let { typed, found }: { typed: string; found: Found } = $props();

	// What comes apart into other words is told from the words it is part of; without that, all that
	// was found is one list.
	const comesApart = $derived(found.made_of.length > 0);
	const listed = $derived(comesApart ? found.whole : [...found.whole, ...found.within]);
	const within = $derived(comesApart ? found.within : []);
	const every = $derived([...listed, ...found.made_of, ...within]);
	const of = $derived(found.made_of.some((row) => row.kind === 'grammar') ? 'made of' : 'a form of');
</script>

{#snippet rows(label: string, items: ItemRow[])}
	{#if items.length > 0}
		<Stack gap="tight">
			<Label>{label}</Label>
			<Entries set="words" entries={items.map((row) => entry(row))} />
		</Stack>
	{/if}
{/snippet}

{#snippet related(how: string, items: ItemRow[])}
	{#if items.length > 0}
		<Stack gap="tight">
			<Text><Japanese size="lead">{typed}</Japanese> is {how}:</Text>
			<Entries set="words" entries={items.map((row) => entry(row))} />
		</Stack>
	{/if}
{/snippet}

{#if every.length === 0}
	<Text>Nothing found for <Japanese>{typed}</Japanese>.</Text>
{:else}
	<MarkKey unmet={every.some((row) => row.standing === 'coming')} />
	{@render rows('Words', listed.filter((row) => row.kind === 'word'))}
	{@render rows('Grammar', listed.filter((row) => row.kind === 'grammar'))}
	{@render related(of, found.made_of)}
	{@render related('part of', within)}
	{#if found.more > 0}
		<Text>{found.more.toLocaleString('en')} more. Type more of it to find them.</Text>
	{/if}
{/if}
