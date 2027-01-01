<script lang="ts">
	import type { Progress } from '../../api/client';
	import Beside from '../../ui/Beside.svelte';
	import Growth from '../../ui/Growth.svelte';
	import Label from '../../ui/Label.svelte';
	import Section from '../../ui/Section.svelte';
	import Stack from '../../ui/Stack.svelte';
	import Tally from '../../ui/Tally.svelte';
	import Text from '../../ui/Text.svelte';
	import { counted, KINDS, lastWeek, OF_REAL_JAPANESE, said } from './wording';

	let { progress, broughtAlong }: { progress: Progress; broughtAlong: boolean } = $props();

	const days = $derived(
		progress.days.map((day) => ({
			day: day.day,
			whole: day.known,
			nearly: day.one_missing,
			done: day.reviews,
			missed: day.missed
		}))
	);
	const kinds = $derived(
		progress.kinds.map(({ kind, known, one_missing }) => ({
			name: KINDS[kind],
			counts: [{ amount: Math.round(known) }, { amount: Math.round(one_missing) }]
		}))
	);
</script>

<Section title={OF_REAL_JAPANESE}>
	<Beside>
		{#if days.length === 0}
			<Text>How many of them you know is drawn here from the day you first study.</Text>
		{:else}
			<Growth
				{days}
				whole="where you know everything"
				nearly="more where one thing is missing"
				work="Reviews a day"
			>
				{#if progress.remark !== null}<Text>{said(progress.remark)}</Text>{/if}
			</Growth>
		{/if}
		{#snippet beside()}
			<Stack gap="loose" wide>
				<Stack gap="tight" wide>
					<Label>By kind of text</Label>
					<Tally
						label="By kind of text"
						columns={[{ name: 'Everything' }, { name: 'One missing' }]}
						groups={[kinds]}
					/>
				</Stack>
				{#if days.length > 0}
					<Stack gap="tight">
						<Label>The last 7 days</Label>
						<Text>{lastWeek(progress.days)}</Text>
					</Stack>
				{/if}
				<Stack gap="tight">
					<Label>How this is counted</Label>
					<Text size="small">{counted(broughtAlong)}</Text>
				</Stack>
			</Stack>
		{/snippet}
	</Beside>
</Section>
