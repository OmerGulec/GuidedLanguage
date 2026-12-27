<script lang="ts">
	import Band from '../../ui/Band.svelte';
	import Content from '../../ui/Content.svelte';
	import Entries from '../../ui/Entries.svelte';
	import Fold from '../../ui/Fold.svelte';
	import Key from '../../ui/Key.svelte';
	import MarkKey from '../../ui/MarkKey.svelte';
	import Stack from '../../ui/Stack.svelte';
	import Text from '../../ui/Text.svelte';
	import type { Band as Common } from './answers';
	import { entry, NOTES, TITLES, type Show } from './wording';

	interface Props {
		show: Show;
		bands: Common[];
		/** The words New brings on its next day. */
		next: string[];
		onback: () => void;
	}

	let { show, bands, next, onback }: Props = $props();

	const amount = $derived(bands.reduce((sum, band) => sum + band.rows.length, 0));

	function among({ from, to }: Common): string {
		const first = from.toLocaleString('en');
		if (to === null) return `Past the ${(from - 1).toLocaleString('en')} most common`;
		return from === 1 ? `The ${to} most common` : `${first} to ${to.toLocaleString('en')}`;
	}
</script>

<Band
	title={show === 'all' ? 'Words' : TITLES[show]}
	note="{amount.toLocaleString('en')} words"
/>
<Content>
	<Stack>
		{#if NOTES[show] !== null}<Text>{NOTES[show]}</Text>{/if}
		{#if show === 'all' || show === 'learned'}<MarkKey unmet={show === 'all'} />{/if}
		<Stack gap="tight">
			{#each bands as band, n (band.from)}
				<Fold title={among(band)} note={band.rows.length.toLocaleString('en')} open={n === 0}>
					<Entries
						set="words"
						pairs
						entries={band.rows.map((row) =>
							entry(row, next.includes(row.id) ? 'next' : undefined)
						)}
					/>
				</Fold>
			{/each}
		</Stack>
	</Stack>
	{#snippet actions()}
		<Key shortcut="Escape" onpress={onback}>Back</Key>
	{/snippet}
</Content>
