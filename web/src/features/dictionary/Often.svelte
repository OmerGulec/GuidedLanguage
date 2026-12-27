<script lang="ts">
	import Band from '../../ui/Band.svelte';
	import Content from '../../ui/Content.svelte';
	import Entries from '../../ui/Entries.svelte';
	import MarkKey from '../../ui/MarkKey.svelte';
	import Stack from '../../ui/Stack.svelte';
	import type { OftenMissed } from './answers';
	import { entry } from './wording';

	let { rows }: { rows: OftenMissed[] } = $props();
</script>

<Band title="Missed most" note="of the last 10" />
<Content>
	<Stack>
		<MarkKey />
		<Entries set="words" pairs entries={rows.map((row) => entry(row, String(row.missed)))} />
	</Stack>
</Content>
