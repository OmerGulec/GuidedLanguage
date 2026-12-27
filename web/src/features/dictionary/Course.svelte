<script lang="ts">
	import type { GrammarRow, GrammarSection, Show } from '../../api/client';
	import Band from '../../ui/Band.svelte';
	import Content from '../../ui/Content.svelte';
	import Entries from '../../ui/Entries.svelte';
	import Fold from '../../ui/Fold.svelte';
	import Key from '../../ui/Key.svelte';
	import MarkKey from '../../ui/MarkKey.svelte';
	import Stack from '../../ui/Stack.svelte';
	import Text from '../../ui/Text.svelte';
	import { CAME_ALONG, entry, TITLES } from './wording';

	interface Props {
		show: Show;
		/** The sections with their rows that the list shows. */
		sections: GrammarSection[];
		/** The lessons that come up next. */
		next: string[];
		open: (section: GrammarSection) => boolean;
		onturn: (section: GrammarSection, open: boolean) => void;
		/** Undefined where the list is only shown beside the front. */
		onback?: (() => void) | undefined;
	}

	let { show, sections, next, open, onturn, onback }: Props = $props();

	const every = $derived(sections.flatMap((section) => section.rows));

	/** Whether lessons wait for grammar learned before the app taught it. */
	const cameAlong = $derived(
		every.some((row) => next.includes(row.id) && row.standing !== null && row.standing !== 'coming')
	);

	/** How many were learned of those that are ever asked; in any other list, how many there are. */
	function counted(rows: GrammarRow[]): string {
		const asked = rows.filter((row) => row.standing !== null);
		if (show !== 'all') return String(asked.length);
		return `${asked.filter((row) => row.standing !== 'coming').length} of ${asked.length}`;
	}

	function note(row: GrammarRow): string | undefined {
		if (row.standing === null) return 'just to read';
		return next.includes(row.id) ? 'lesson next' : undefined;
	}
</script>

<Band
	title={show === 'all' ? 'Grammar' : TITLES[show]}
	note={show === 'all' ? `${counted(every)} learned` : `${counted(every)} grammar points`}
/>
<Content>
	<Stack>
		{#if show === 'all' && cameAlong}<Text>{CAME_ALONG}</Text>{/if}
		{#if show === 'all' || show === 'learned'}<MarkKey unmet={show === 'all'} />{/if}
		<Stack gap="tight">
			{#each sections as section (section.title)}
				<Fold
					title={section.title}
					note={counted(section.rows)}
					open={open(section)}
					onturn={(turned) => onturn(section, turned)}
				>
					<Entries set="forms" pairs entries={section.rows.map((row) => entry(row, note(row)))} />
				</Fold>
			{/each}
		</Stack>
	</Stack>
	{#snippet actions()}
		{#if onback !== undefined}<Key shortcut="Escape" onpress={onback}>Back</Key>{/if}
	{/snippet}
</Content>
