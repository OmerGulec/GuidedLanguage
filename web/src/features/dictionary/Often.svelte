<script lang="ts">
	import type { OftenMissed } from '../../api/client';
	import Band from '../../ui/Band.svelte';
	import Content from '../../ui/Content.svelte';
	import Entries from '../../ui/Entries.svelte';
	import Key from '../../ui/Key.svelte';
	import MarkKey from '../../ui/MarkKey.svelte';
	import Stack from '../../ui/Stack.svelte';
	import Text from '../../ui/Text.svelte';
	import { entry, LAST_ANSWERS } from './wording';

	let { rows, onback }: { rows: OftenMissed[]; onback: () => void } = $props();
</script>

<Band title="Missed most" />
<Content>
	<Stack>
		<Text>
			The number is how many times you missed it, of the last {LAST_ANSWERS} times it was asked.
		</Text>
		<MarkKey />
		<Entries set="words" pairs entries={rows.map(({ row, missed }) => entry(row, String(missed)))} />
	</Stack>
	{#snippet actions()}
		<Key shortcut="Escape" onpress={onback}>Back</Key>
	{/snippet}
</Content>
