<script lang="ts">
	import type { Snippet } from 'svelte';

	import type { Grammar } from '../../api/client';
	import Japanese from '../../ui/Japanese.svelte';
	import Printed from '../../ui/Printed.svelte';
	import Prose from '../../ui/Prose.svelte';
	import Stack from '../../ui/Stack.svelte';
	import Text from '../../ui/Text.svelte';

	/** A grammar item's page. What is given is said under its name, before the lesson. */
	let { item, children }: { item: Grammar; children?: Snippet } = $props();
</script>

<Stack gap="tight">
	{#if item.written !== null}<Japanese size="word"><Printed {...item.written} /></Japanese>{/if}
	<Text size="title" bold><Printed {...item.name} /></Text>
	{#if item.lesson.length === 0 && item.key !== null}
		<Text size="lead"><Printed {...item.key} /></Text>
	{/if}
</Stack>
{@render children?.()}
{#if item.form !== null && item.form.body.length > 0}<Prose blocks={item.form.body} />{/if}
{#if item.lesson.length > 0}<Prose blocks={item.lesson} />{/if}
