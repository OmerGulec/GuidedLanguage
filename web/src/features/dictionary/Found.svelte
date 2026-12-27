<script lang="ts">
	import Entries from '../../ui/Entries.svelte';
	import Japanese from '../../ui/Japanese.svelte';
	import Label from '../../ui/Label.svelte';
	import MarkKey from '../../ui/MarkKey.svelte';
	import Stack from '../../ui/Stack.svelte';
	import Text from '../../ui/Text.svelte';
	import type { ItemRow } from './answers';
	import { entry } from './wording';

	interface Props {
		typed: string;
		rows: ItemRow[];
		/** Whether the rows are what one inflected word is made of, in the order they stand in it. */
		parts: boolean;
	}

	let { typed, rows, parts }: Props = $props();

	const words = $derived(rows.filter((row) => row.kind === 'word'));
	const grammar = $derived(rows.filter((row) => row.kind === 'grammar'));
</script>

{#if rows.length === 0}
	<Text>Nothing found for <Japanese>{typed}</Japanese>.</Text>
{:else}
	<MarkKey unmet={rows.some((row) => row.status === 'to come')} />
	{#if parts}
		<Stack gap="tight">
			<Text><Japanese size="lead">{typed}</Japanese> is made of:</Text>
			<Entries set="words" entries={rows.map((row) => entry(row))} />
		</Stack>
	{:else if words.length > 0}
		<Stack gap="tight">
			<Label>Words</Label>
			<Entries set="words" entries={words.map((row) => entry(row))} />
		</Stack>
	{/if}
	{#if !parts && grammar.length > 0}
		<Stack gap="tight">
			<Label>Grammar</Label>
			<Entries set="words" entries={grammar.map((row) => entry(row))} />
		</Stack>
	{/if}
{/if}
