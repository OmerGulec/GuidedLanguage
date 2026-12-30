<script lang="ts">
	import type { Show, WordPart } from '../../api/client';
	import Band from '../../ui/Band.svelte';
	import Content from '../../ui/Content.svelte';
	import Entries from '../../ui/Entries.svelte';
	import Fold from '../../ui/Fold.svelte';
	import Key from '../../ui/Key.svelte';
	import MarkKey from '../../ui/MarkKey.svelte';
	import Stack from '../../ui/Stack.svelte';
	import Text from '../../ui/Text.svelte';
	import { counted, entry, NOTES, TITLES } from './wording';

	interface Props {
		show: Show;
		parts: WordPart[];
		/** The words New brings on its next day. */
		next: string[];
		open: (part: WordPart, title: string) => boolean;
		onturn: (title: string, open: boolean) => void;
		onback: () => void;
	}

	let { show, parts, next, open, onturn, onback }: Props = $props();

	const amount = $derived(parts.reduce((sum, part) => sum + part.rows.length, 0));

	function among({ first, last }: WordPart): string {
		if (last === null) return `Past the ${(first - 1).toLocaleString('en')} most common`;
		const to = last.toLocaleString('en');
		return first === 1 ? `The ${to} most common` : `${first.toLocaleString('en')} to ${to}`;
	}
</script>

<Band
	title={show === 'all' ? 'Words' : TITLES[show]}
	note={counted(amount, 'word')}
/>
<Content>
	<Stack>
		{#if NOTES[show] !== null}<Text>{NOTES[show]}</Text>{/if}
		{#if show === 'all' || show === 'learned'}<MarkKey unmet={show === 'all'} />{/if}
		<Stack gap="tight" wide>
			{#each parts as part (part.first)}
				{@const title = among(part)}
				<Fold
					{title}
					note={part.rows.length.toLocaleString('en')}
					open={open(part, title)}
					onturn={(turned) => onturn(title, turned)}
				>
					<Entries
						set="words"
						pairs
						entries={part.rows.map((row) =>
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
