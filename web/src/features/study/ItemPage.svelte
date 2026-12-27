<script lang="ts">
	import type { Step } from '../../api/client';
	import Label from '../../ui/Label.svelte';
	import Text from '../../ui/Text.svelte';
	import Examples from './Examples.svelte';
	import Lesson from './Lesson.svelte';
	import WordEntry from './WordEntry.svelte';
	import { PAGE_NOTES, pageLabel } from './wording';

	let { page }: { page: Extract<Step, { kind: 'page' }> } = $props();

	const item = $derived(page.item);
	const note = $derived(PAGE_NOTES[page.reason]);
</script>

<Label>{pageLabel(page)}</Label>
{#if note !== null}<Text>{note}</Text>{/if}
{#if item.kind === 'grammar'}
	<Lesson {item} />
{:else}
	<WordEntry
		word={item}
		spelling={item.spellings[0] ?? item.readings[0] ?? ''}
		passage={null}
		marks={[]}
	/>
{/if}
<Examples examples={page.examples} />
