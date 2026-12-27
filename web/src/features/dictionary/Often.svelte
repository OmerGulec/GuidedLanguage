<script lang="ts">
	import Band from '../../ui/Band.svelte';
	import Content from '../../ui/Content.svelte';
	import Entries from '../../ui/Entries.svelte';
	import type { OftenMissed } from './answers';
	import { entry } from './wording';

	let { rows }: { rows: OftenMissed[] } = $props();
</script>

<Band title="Missed most" note="times missed" />
<Content>
	<Entries
		set="words"
		columns
		entries={rows.map((row) => entry(row, true, String(row.missed)))}
	/>
</Content>
