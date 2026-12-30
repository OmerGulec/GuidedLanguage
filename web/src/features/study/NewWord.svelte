<script lang="ts">
	import type { Step } from '../../api/client';
	import Label from '../../ui/Label.svelte';
	import OwnSentence from '../../ui/OwnSentence.svelte';
	import Passage from '../../ui/Passage.svelte';
	import Stack from '../../ui/Stack.svelte';
	import Text from '../../ui/Text.svelte';
	import { marks } from './marks';
	import WordEntry from './WordEntry.svelte';

	let { meeting }: { meeting: Extract<Step, { kind: 'meeting' }> } = $props();

	const item = $derived(meeting.item);
</script>

<Label>New word</Label>
<WordEntry
	word={item}
	spelling={meeting.spelling}
	passage={meeting.passage}
	marks={meeting.passage === null ? [] : marks(meeting.passage, item.id)}
>
	{#if meeting.form !== null}
		<Text size="small">Here it is written {meeting.form}, a form of {meeting.spelling}.</Text>
	{/if}
	{#if meeting.chosen_in !== null}
		<Stack gap="tight">
			<Text size="small">Where you chose to learn it:</Text>
			<Passage
				size="line"
				text={meeting.chosen_in.text}
				ruby={meeting.chosen_in.ruby}
				marks={marks(meeting.chosen_in, item.id)}
			/>
			{#if meeting.chosen_in.translation !== null}
				<Text italic>{meeting.chosen_in.translation}</Text>
			{/if}
		</Stack>
	{/if}
	{#if meeting.met !== null}
		<Stack gap="tight">
			<Text size="small">Where you met it:</Text>
			<OwnSentence {...meeting.met} />
		</Stack>
	{/if}
</WordEntry>
