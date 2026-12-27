<script lang="ts">
	import Band from '../../ui/Band.svelte';
	import Content from '../../ui/Content.svelte';
	import Entries from '../../ui/Entries.svelte';
	import Fold from '../../ui/Fold.svelte';
	import type { Standing } from '../../ui/Mark.svelte';
	import Stack from '../../ui/Stack.svelte';
	import Text from '../../ui/Text.svelte';
	import type { Band as Common } from './answers';
	import { entry, NAMES, NOTES } from './wording';

	interface Props {
		show: Standing;
		bands: Common[];
		covered: boolean;
	}

	let { show, bands, covered }: Props = $props();

	const amount = $derived(bands.reduce((sum, band) => sum + band.rows.length, 0));

	function among(band: Common): string {
		if (band.from === 1) return `The ${band.to} most common`;
		return `${band.from.toLocaleString('en')} to ${band.to.toLocaleString('en')}`;
	}
</script>

<Band title={NAMES[show]} note="{amount.toLocaleString('en')} words" />
<Content>
	<Stack>
		<Text>{NOTES[show]}</Text>
		<Stack gap="tight">
			{#each bands as band, n (band.from)}
				<Fold title={among(band)} note={String(band.rows.length)} open={n === 0}>
					<Entries set="words" columns {covered} entries={band.rows.map((row) => entry(row, false))} />
				</Fold>
			{/each}
		</Stack>
	</Stack>
</Content>
