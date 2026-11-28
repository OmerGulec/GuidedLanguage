<script lang="ts">
	import type { Step } from '../../api/client';
	import Japanese from '../../ui/Japanese.svelte';
	import Label from '../../ui/Label.svelte';
	import Passage from '../../ui/Passage.svelte';
	import Stack from '../../ui/Stack.svelte';
	import Text from '../../ui/Text.svelte';
	import { marks } from './marks';

	let { meeting }: { meeting: Extract<Step, { kind: 'meeting' }> } = $props();

	const item = $derived(meeting.item);
</script>

<Label>New word</Label>
<Stack gap="tight">
	<Japanese size="word">{meeting.spelling}</Japanese>
	<Japanese size="title">{item.readings.join('、')}</Japanese>
	<Text size="lead">{item.meaning.join('; ')}</Text>
</Stack>
{#if meeting.passage !== null}
	<Stack gap="tight">
		<Passage text={meeting.passage.text} marks={marks(meeting.passage, item.id)} />
		{#if meeting.passage.translation !== null}
			<Text italic>{meeting.passage.translation}</Text>
		{/if}
	</Stack>
{/if}
