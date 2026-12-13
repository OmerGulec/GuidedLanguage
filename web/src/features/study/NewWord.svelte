<script lang="ts">
	import type { Step } from '../../api/client';
	import Japanese from '../../ui/Japanese.svelte';
	import Label from '../../ui/Label.svelte';
	import Passage from '../../ui/Passage.svelte';
	import Stack from '../../ui/Stack.svelte';
	import Text from '../../ui/Text.svelte';
	import { marks, readings } from './marks';

	let { meeting }: { meeting: Extract<Step, { kind: 'meeting' }> } = $props();

	const item = $derived(meeting.item);
</script>

<Label>New word</Label>
<Stack gap="tight">
	<Japanese size="word">{meeting.spelling}</Japanese>
	{#if readings(item, meeting.spelling) !== ''}
		<Japanese size="title">{readings(item, meeting.spelling)}</Japanese>
	{/if}
	<Text size="lead">{item.meaning.join('; ')}</Text>
</Stack>
{#if meeting.passage !== null}
	<Stack gap="tight">
		<Passage
			text={meeting.passage.text}
			ruby={meeting.passage.ruby}
			marks={marks(meeting.passage, item.id)}
		/>
		{#if meeting.passage.translation !== null}
			<Text italic>{meeting.passage.translation}</Text>
		{/if}
		{#if meeting.form !== null}
			<Text size="small">Here it is written {meeting.form}, a form of {meeting.spelling}.</Text>
		{/if}
	</Stack>
{/if}
{#if meeting.chosen_in !== null}
	<Stack gap="tight">
		<Text size="small">Where you chose to learn it:</Text>
		<Passage
			text={meeting.chosen_in.text}
			ruby={meeting.chosen_in.ruby}
			marks={marks(meeting.chosen_in, item.id)}
		/>
		{#if meeting.chosen_in.translation !== null}
			<Text italic>{meeting.chosen_in.translation}</Text>
		{/if}
	</Stack>
{/if}
