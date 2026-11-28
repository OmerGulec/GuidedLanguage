<script lang="ts">
	import type { Step } from '../../api/client';
	import Japanese from '../../ui/Japanese.svelte';
	import Label from '../../ui/Label.svelte';
	import Stack from '../../ui/Stack.svelte';
	import Text from '../../ui/Text.svelte';
	import Examples from './Examples.svelte';
	import { pageLabel, RETEACH_NOTE } from './wording';

	let { page }: { page: Extract<Step, { kind: 'page' }> } = $props();

	const item = $derived(page.item);
</script>

<Label>{pageLabel(page)}</Label>
{#if page.reason === 'reteach'}<Text>{RETEACH_NOTE}</Text>{/if}
{#if item.kind === 'grammar'}
	<Stack gap="tight">
		{#if item.written !== null}<Japanese size="word">{item.written}</Japanese>{/if}
		<Text size="title" bold>{item.name}</Text>
		{#if item.key !== null}<Text size="lead">{item.key}</Text>{/if}
	</Stack>
	{#if item.lesson.trim() !== ''}
		<Text verbatim>{item.lesson}</Text>
	{:else if item.form !== null && item.form.body.trim() !== ''}
		<Text verbatim>{item.form.body}</Text>
	{/if}
{:else}
	<Stack gap="tight">
		<Japanese size="word">{item.spellings[0] ?? item.readings[0]}</Japanese>
		<Japanese size="title">{item.readings.join('、')}</Japanese>
		<Text size="lead">{item.meaning.join('; ')}</Text>
	</Stack>
{/if}
<Examples examples={page.examples} />
