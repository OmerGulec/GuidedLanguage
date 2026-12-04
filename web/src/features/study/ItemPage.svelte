<script lang="ts">
	import type { Step } from '../../api/client';
	import Japanese from '../../ui/Japanese.svelte';
	import Label from '../../ui/Label.svelte';
	import Printed from '../../ui/Printed.svelte';
	import Prose from '../../ui/Prose.svelte';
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
		{#if item.written !== null}<Japanese size="word"><Printed {...item.written} /></Japanese>{/if}
		<Text size="title" bold><Printed {...item.name} /></Text>
		{#if item.lesson.length === 0 && item.key !== null}
			<Text size="lead"><Printed {...item.key} /></Text>
		{/if}
	</Stack>
	{#if item.form !== null && item.form.body.length > 0}<Prose blocks={item.form.body} />{/if}
	{#if item.lesson.length > 0}<Prose blocks={item.lesson} />{/if}
{:else}
	<Stack gap="tight">
		<Japanese size="word">{item.spellings[0] ?? item.readings[0]}</Japanese>
		<Japanese size="title">{item.readings.join('、')}</Japanese>
		<Text size="lead">{item.meaning.join('; ')}</Text>
	</Stack>
{/if}
<Examples examples={page.examples} />
